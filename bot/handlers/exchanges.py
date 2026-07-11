from html import escape
from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select
from database import SessionLocal, ExchangeProposal, Item, User
from helpers import get_or_create_user
from keyboards import main_menu_keyboard, confirm_exchange_keyboard


async def exchanges_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with SessionLocal() as session:
        user = await get_or_create_user(session, update.effective_user)

        sent_result = await session.execute(
            select(ExchangeProposal)
            .where(ExchangeProposal.proposer_id == user.id)
            .order_by(ExchangeProposal.created_at.desc())
        )
        sent = sent_result.scalars().all()

        received_result = await session.execute(
            select(ExchangeProposal)
            .join(Item, ExchangeProposal.target_item_id == Item.id)
            .where(Item.owner_id == user.id)
            .order_by(ExchangeProposal.created_at.desc())
        )
        received = received_result.scalars().all()

        if not sent and not received:
            await update.message.reply_text(
                "🔄 <b>Мои обмены</b>\n\nУ вас пока нет предложений обмена.\n\n"
                "Найдите вещь на Маркетплейсе и предложите обмен!",
                parse_mode="HTML",
                reply_markup=main_menu_keyboard()
            )
            return

        await update.message.reply_text(
            f"🔄 <b>Мои обмены</b>\n\n📤 Отправлено: {len(sent)} | 📥 Получено: {len(received)}",
            parse_mode="HTML",
            reply_markup=main_menu_keyboard()
        )

        if received:
            await update.message.reply_text("📥 <b>Входящие предложения:</b>", parse_mode="HTML")
            for proposal in received[:5]:
                proposer_result = await session.execute(select(User).where(User.id == proposal.proposer_id))
                proposer = proposer_result.scalar_one_or_none()
                offered_result = await session.execute(select(Item).where(Item.id == proposal.offered_item_id))
                offered_item = offered_result.scalar_one_or_none()
                target_result = await session.execute(select(Item).where(Item.id == proposal.target_item_id))
                target_item = target_result.scalar_one_or_none()

                status_emoji = {"pending": "⏳", "accepted": "✅", "declined": "❌"}.get(proposal.status, "❓")
                proposer_name = escape(proposer.first_name) if proposer and proposer.first_name else "Неизвестно"
                status_ru = {"pending": "Ожидает", "accepted": "Принят", "declined": "Отклонён"}.get(proposal.status, proposal.status)

                text = (
                    f"{status_emoji} От <b>{proposer_name}</b>"
                    + (f" (@{escape(proposer.username)})" if proposer and proposer.username else "") + "\n"
                    f"Предлагает: <b>{escape(offered_item.name) if offered_item else '?'}</b>\n"
                    f"За вашу вещь: <b>{escape(target_item.name) if target_item else '?'}</b>\n"
                    f"Статус: {status_ru}"
                )

                if proposal.status == "pending":
                    await update.message.reply_text(
                        text, parse_mode="HTML",
                        reply_markup=confirm_exchange_keyboard(proposal.id)
                    )
                else:
                    await update.message.reply_text(text, parse_mode="HTML")

        if sent:
            await update.message.reply_text("📤 <b>Отправленные предложения:</b>", parse_mode="HTML")
            for proposal in sent[:5]:
                offered_result = await session.execute(select(Item).where(Item.id == proposal.offered_item_id))
                offered_item = offered_result.scalar_one_or_none()
                target_result = await session.execute(select(Item).where(Item.id == proposal.target_item_id))
                target_item = target_result.scalar_one_or_none()

                status_emoji = {"pending": "⏳", "accepted": "✅", "declined": "❌"}.get(proposal.status, "❓")
                status_ru = {"pending": "Ожидает", "accepted": "Принят", "declined": "Отклонён"}.get(proposal.status, proposal.status)
                text = (
                    f"{status_emoji} Вы предложили: <b>{escape(offered_item.name) if offered_item else '?'}</b>\n"
                    f"За: <b>{escape(target_item.name) if target_item else '?'}</b>\n"
                    f"Статус: {status_ru}"
                )
                await update.message.reply_text(text, parse_mode="HTML")
