from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select
from database import SessionLocal, Item
from helpers import get_or_create_user, get_user_items, format_item_card
from keyboards import main_menu_keyboard, item_status_keyboard


async def mycloset_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with SessionLocal() as session:
        user = await get_or_create_user(session, update.effective_user)
        items = await get_user_items(session, user.id)

    if not items:
        await update.message.reply_text(
            "👗 Ваш гардероб пуст!\n\nНажмите ➕ <b>Добавить вещь</b>, чтобы добавить первую вещь.",
            parse_mode="HTML",
            reply_markup=main_menu_keyboard()
        )
        return

    await update.message.reply_text(
        f"👗 <b>Мой гардероб</b> — {len(items)} вещ(и)\n\nНажмите на вещь для управления:",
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
        user = await get_or_create_user(session, query.from_user)
        result = await session.execute(select(Item).where(Item.id == item_id))
        item = result.scalar_one_or_none()
        if not item:
            await query.answer("Вещь не найдена.", show_alert=True)
            return
        if item.owner_id != user.id:
            await query.answer("Нет доступа к этой вещи.", show_alert=True)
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
    status_label = {
        "for_sale": "💰 На продажу",
        "for_exchange": "🔄 На обмен",
        "closet": "🏠 В гардеробе"
    }[new_status]

    async with SessionLocal() as session:
        user = await get_or_create_user(session, query.from_user)
        result = await session.execute(select(Item).where(Item.id == item_id))
        item = result.scalar_one_or_none()
        if not item:
            await query.answer("Вещь не найдена.", show_alert=True)
            return
        if item.owner_id != user.id:
            await query.answer("Нет доступа к этой вещи.", show_alert=True)
            return

        if new_status == "for_sale" and not item.price:
            context.user_data["awaiting_price_for"] = item_id
            context.user_data["pending_status"] = new_status

        item.status = new_status
        await session.commit()

    await query.answer(f"Статус обновлён: {status_label}", show_alert=True)
    await query.edit_message_reply_markup(reply_markup=item_status_keyboard(item_id))


async def delete_item_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    item_id = int(query.data.split("_")[1])

    async with SessionLocal() as session:
        user = await get_or_create_user(session, query.from_user)
        result = await session.execute(select(Item).where(Item.id == item_id))
        item = result.scalar_one_or_none()
        if not item:
            await query.answer("Вещь не найдена.", show_alert=True)
            return
        if item.owner_id != user.id:
            await query.answer("Нет доступа к этой вещи.", show_alert=True)
            return

        await session.delete(item)
        await session.commit()

    await query.edit_message_caption("🗑 Вещь удалена.", parse_mode="HTML")
