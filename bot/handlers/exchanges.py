from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select, or_
from database import SessionLocal, ExchangeProposal, Item, User
from helpers import get_or_create_user
from keyboards import main_menu_keyboard, confirm_exchange_keyboard


async def exchanges_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with SessionLocal() as session:
        user = await get_or_create_user(session, update.effective_user)

        result = await session.execute(
            select(ExchangeProposal)
            .where(ExchangeProposal.proposer_id == user.id)
            .order_by(ExchangeProposal.created_at.desc())
        )
        sent = result.scalars().all()

        result2 = await session.execute(
            select(ExchangeProposal)
            .join(Item, ExchangeProposal.target_item_id == Item.id)
            .where(Item.owner_id == user.id)
            .order_by(ExchangeProposal.created_at.desc())
        )
        received = result2.scalars().all()

        if not sent and not received:
            await update.message.reply_text(
                "🔄 <b>My Exchanges</b>\n\nYou have no exchange proposals yet.\n\n"
                "Browse the marketplace and propose an exchange!",
                parse_mode="HTML",
                reply_markup=main_menu_keyboard()
            )
            return

        await update.message.reply_text(
            f"🔄 <b>My Exchanges</b>\n\n📤 Sent: {len(sent)} | 📥 Received: {len(received)}",
            parse_mode="HTML",
            reply_markup=main_menu_keyboard()
        )

        if received:
            await update.message.reply_text("📥 <b>Received proposals:</b>", parse_mode="HTML")
            for proposal in received[:5]:
                proposer_result = await session.execute(select(User).where(User.id == proposal.proposer_id))
                proposer = proposer_result.scalar_one_or_none()
                offered_result = await session.execute(select(Item).where(Item.id == proposal.offered_item_id))
                offered_item = offered_result.scalar_one_or_none()
                target_result = await session.execute(select(Item).where(Item.id == proposal.target_item_id))
                target_item = target_result.scalar_one_or_none()

                status_emoji = {"pending": "⏳", "accepted": "✅", "declined": "❌"}.get(proposal.status, "❓")
                proposer_name = proposer.first_name if proposer else "Unknown"

                text = (
                    f"{status_emoji} From <b>{proposer_name}</b>"
                    + (f" (@{proposer.username})" if proposer and proposer.username else "") + "\n"
                    f"Offers: <b>{offered_item.name if offered_item else '?'}</b>\n"
                    f"For your: <b>{target_item.name if target_item else '?'}</b>"
                )

                if proposal.status == "pending":
                    await update.message.reply_text(
                        text, parse_mode="HTML",
                        reply_markup=confirm_exchange_keyboard(proposal.id)
                    )
                else:
                    await update.message.reply_text(text, parse_mode="HTML")

        if sent:
            await update.message.reply_text("📤 <b>Sent proposals:</b>", parse_mode="HTML")
            for proposal in sent[:5]:
                offered_result = await session.execute(select(Item).where(Item.id == proposal.offered_item_id))
                offered_item = offered_result.scalar_one_or_none()
                target_result = await session.execute(select(Item).where(Item.id == proposal.target_item_id))
                target_item = target_result.scalar_one_or_none()

                status_emoji = {"pending": "⏳", "accepted": "✅", "declined": "❌"}.get(proposal.status, "❓")
                text = (
                    f"{status_emoji} You offered: <b>{offered_item.name if offered_item else '?'}</b>\n"
                    f"For: <b>{target_item.name if target_item else '?'}</b>\n"
                    f"Status: {proposal.status.capitalize()}"
                )
                await update.message.reply_text(text, parse_mode="HTML")
