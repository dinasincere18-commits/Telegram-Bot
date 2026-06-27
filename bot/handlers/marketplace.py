from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select
from database import SessionLocal, Item, User, ExchangeProposal
from helpers import get_or_create_user, get_marketplace_items, format_item_card
from keyboards import (
    main_menu_keyboard, marketplace_filter_keyboard, filter_category_keyboard,
    filter_size_keyboard, item_actions_keyboard, exchange_offer_keyboard,
    confirm_exchange_keyboard
)


async def marketplace_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🛍 <b>Marketplace</b>\n\nBrowse items from other users:",
        parse_mode="HTML",
        reply_markup=marketplace_filter_keyboard()
    )


async def filter_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "back_market":
        await query.edit_message_text(
            "🛍 <b>Marketplace</b>\n\nBrowse items from other users:",
            parse_mode="HTML",
            reply_markup=marketplace_filter_keyboard()
        )
        return

    if query.data == "filter_category":
        await query.edit_message_text("📂 Choose a category:", reply_markup=filter_category_keyboard())
        return

    if query.data == "filter_size":
        await query.edit_message_text("📏 Choose a size:", reply_markup=filter_size_keyboard())
        return

    filter_type = "all"
    filter_value = None

    if query.data == "filter_sale":
        filter_type = "sale"
    elif query.data == "filter_exchange":
        filter_type = "exchange"
    elif query.data.startswith("fcat_"):
        filter_type = "category"
        filter_value = query.data.replace("fcat_", "")
    elif query.data.startswith("fsize_"):
        filter_type = "size"
        filter_value = query.data.replace("fsize_", "")

    await query.edit_message_text("🔍 Loading items...")

    async with SessionLocal() as session:
        user = await get_or_create_user(session, query.from_user)
        items = await get_marketplace_items(session, user.id, filter_type, filter_value)

        if not items:
            await query.edit_message_text(
                "😔 No items found for this filter.\n\nTry a different one!",
                reply_markup=marketplace_filter_keyboard()
            )
            return

        await query.edit_message_text(
            f"🛍 Found <b>{len(items)}</b> item(s):",
            parse_mode="HTML"
        )

        for item in items:
            owner_result = await session.execute(select(User).where(User.id == item.owner_id))
            owner = owner_result.scalar_one_or_none()
            caption = format_item_card(item, owner)
            is_owner = (owner and owner.telegram_id == query.from_user.id)
            keyboard = item_actions_keyboard(item.id, owner.telegram_id if owner else 0, item.status, is_owner)

            try:
                await query.message.reply_photo(
                    photo=item.photo_file_id,
                    caption=caption,
                    parse_mode="HTML",
                    reply_markup=keyboard
                )
            except Exception:
                await query.message.reply_text(caption, parse_mode="HTML", reply_markup=keyboard)


async def propose_exchange_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    target_item_id = int(query.data.replace("propose_", ""))
    context.user_data["exchange_target_item_id"] = target_item_id

    async with SessionLocal() as session:
        user = await get_or_create_user(session, query.from_user)
        from helpers import get_user_items
        my_items = await get_user_items(session, user.id)
        eligible = [i for i in my_items if i.status in ("closet", "for_exchange")]

    if not eligible:
        await query.answer(
            "You have no items to offer. Add items to your closet first!",
            show_alert=True
        )
        return

    await query.message.reply_text(
        "🔄 <b>Propose Exchange</b>\n\nChoose which of your items to offer:",
        parse_mode="HTML",
        reply_markup=exchange_offer_keyboard(eligible)
    )


async def offer_item_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    offered_item_id = int(query.data.replace("offer_", ""))
    target_item_id = context.user_data.get("exchange_target_item_id")

    if not target_item_id:
        await query.edit_message_text("❌ Session expired. Please try again.")
        return

    async with SessionLocal() as session:
        proposer = await get_or_create_user(session, query.from_user)

        target_result = await session.execute(select(Item).where(Item.id == target_item_id))
        target_item = target_result.scalar_one_or_none()

        if not target_item:
            await query.edit_message_text("❌ Item not found.")
            return

        owner_result = await session.execute(select(User).where(User.id == target_item.owner_id))
        owner = owner_result.scalar_one_or_none()

        offered_result = await session.execute(select(Item).where(Item.id == offered_item_id))
        offered_item = offered_result.scalar_one_or_none()

        proposal = ExchangeProposal(
            proposer_id=proposer.id,
            target_item_id=target_item_id,
            offered_item_id=offered_item_id,
            status="pending"
        )
        session.add(proposal)
        await session.commit()
        await session.refresh(proposal)
        proposal_id = proposal.id

        proposer_name = proposer.first_name
        if proposer.last_name:
            proposer_name += f" {proposer.last_name}"
        proposer_tag = f"@{proposer.username}" if proposer.username else f"tg://user?id={proposer.telegram_id}"

        # Notify owner
        if owner:
            notif_text = (
                f"🔄 <b>New Exchange Proposal!</b>\n\n"
                f"👤 From: {proposer_name}"
                + (f" (@{proposer.username})" if proposer.username else "") + "\n"
                f"🎁 They offer: <b>{offered_item.name if offered_item else 'Unknown'}</b>\n"
                f"🎯 For your: <b>{target_item.name}</b>\n\n"
                f"Do you accept?"
            )
            try:
                await query.get_bot().send_message(
                    chat_id=owner.telegram_id,
                    text=notif_text,
                    parse_mode="HTML",
                    reply_markup=confirm_exchange_keyboard(proposal_id)
                )
            except Exception:
                pass

    context.user_data.pop("exchange_target_item_id", None)
    await query.edit_message_text(
        "✅ <b>Exchange proposal sent!</b>\n\nThe owner will be notified and can accept or decline.",
        parse_mode="HTML"
    )


async def accept_exchange_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    proposal_id = int(query.data.replace("accept_", ""))

    async with SessionLocal() as session:
        result = await session.execute(select(ExchangeProposal).where(ExchangeProposal.id == proposal_id))
        proposal = result.scalar_one_or_none()

        if not proposal or proposal.status != "pending":
            await query.edit_message_text("This proposal is no longer active.")
            return

        proposal.status = "accepted"
        await session.commit()

        proposer_result = await session.execute(select(User).where(User.id == proposal.proposer_id))
        proposer = proposer_result.scalar_one_or_none()

        target_result = await session.execute(select(Item).where(Item.id == proposal.target_item_id))
        target_item = target_result.scalar_one_or_none()

        offered_result = await session.execute(select(Item).where(Item.id == proposal.offered_item_id))
        offered_item = offered_result.scalar_one_or_none()

    await query.edit_message_text(
        "✅ <b>Exchange accepted!</b>\n\nContact each other to arrange the swap.",
        parse_mode="HTML"
    )

    if proposer:
        try:
            await query.get_bot().send_message(
                chat_id=proposer.telegram_id,
                text=(
                    f"🎉 <b>Your exchange was accepted!</b>\n\n"
                    f"Your <b>{offered_item.name if offered_item else 'item'}</b> for "
                    f"<b>{target_item.name if target_item else 'their item'}</b>.\n\n"
                    f"Contact the owner to arrange the swap!"
                ),
                parse_mode="HTML"
            )
        except Exception:
            pass


async def decline_exchange_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    proposal_id = int(query.data.replace("decline_", ""))

    async with SessionLocal() as session:
        result = await session.execute(select(ExchangeProposal).where(ExchangeProposal.id == proposal_id))
        proposal = result.scalar_one_or_none()

        if not proposal:
            await query.edit_message_text("Proposal not found.")
            return

        proposal.status = "declined"
        await session.commit()

        proposer_result = await session.execute(select(User).where(User.id == proposal.proposer_id))
        proposer = proposer_result.scalar_one_or_none()

    await query.edit_message_text("❌ <b>Exchange declined.</b>", parse_mode="HTML")

    if proposer:
        try:
            await query.get_bot().send_message(
                chat_id=proposer.telegram_id,
                text="😔 Your exchange proposal was declined. Don't give up — browse more items!",
                parse_mode="HTML"
            )
        except Exception:
            pass
