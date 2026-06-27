from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select
from database import SessionLocal, Item, User
from helpers import get_or_create_user, get_user_items, format_item_card
from keyboards import main_menu_keyboard, item_status_keyboard


async def mycloset_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with SessionLocal() as session:
        user = await get_or_create_user(session, update.effective_user)
        items = await get_user_items(session, user.id)

    if not items:
        await update.message.reply_text(
            "👗 Your closet is empty!\n\nTap ➕ <b>Add Item</b> to add your first piece.",
            parse_mode="HTML",
            reply_markup=main_menu_keyboard()
        )
        return

    await update.message.reply_text(
        f"👗 <b>My Closet</b> — {len(items)} item(s)\n\nTap an item to manage it:",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard()
    )

    for item in items:
        caption = format_item_card(item)
        try:
            await update.message.reply_photo(
                photo=item.photo_file_id,
                caption=caption,
                parse_mode="HTML",
                reply_markup=item_status_keyboard(item.id)
            )
        except Exception:
            await update.message.reply_text(
                caption,
                parse_mode="HTML",
                reply_markup=item_status_keyboard(item.id)
            )


async def manage_item_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    item_id = int(query.data.split("_")[1])

    async with SessionLocal() as session:
        result = await session.execute(select(Item).where(Item.id == item_id))
        item = result.scalar_one_or_none()
        if not item:
            await query.edit_message_caption("Item not found.")
            return

    await query.edit_message_reply_markup(reply_markup=item_status_keyboard(item_id))


async def status_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    parts = query.data.split("_")
    status_key = parts[1]
    item_id = int(parts[2])

    status_map = {"sale": "for_sale", "exchange": "for_exchange", "closet": "closet"}
    new_status = status_map.get(status_key, "closet")
    status_label = {"for_sale": "💰 For Sale", "for_exchange": "🔄 For Exchange", "closet": "🏠 In Closet"}[new_status]

    async with SessionLocal() as session:
        result = await session.execute(select(Item).where(Item.id == item_id))
        item = result.scalar_one_or_none()
        if not item:
            await query.answer("Item not found.", show_alert=True)
            return

        if new_status == "for_sale" and not item.price:
            context.user_data["awaiting_price_for"] = item_id
            context.user_data["pending_status"] = new_status
            await query.edit_message_caption(
                caption=f"{query.message.caption}\n\n💵 Enter a price in ₴ (or type 0 to skip):",
                parse_mode="HTML"
            )
            return

        item.status = new_status
        await session.commit()

    await query.answer(f"Status updated: {status_label}", show_alert=True)
    await query.edit_message_reply_markup(reply_markup=item_status_keyboard(item_id))


async def delete_item_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    item_id = int(query.data.split("_")[1])

    async with SessionLocal() as session:
        result = await session.execute(select(Item).where(Item.id == item_id))
        item = result.scalar_one_or_none()
        if item:
            await session.delete(item)
            await session.commit()

    await query.edit_message_caption("🗑 Item deleted.", parse_mode="HTML")
