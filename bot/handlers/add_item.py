from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from database import SessionLocal, Item
from helpers import get_or_create_user
from keyboards import (
    main_menu_keyboard, category_keyboard, size_keyboard,
    condition_keyboard, color_keyboard, item_status_keyboard
)

# Состояния диалога
PHOTO, NAME, CATEGORY, BRAND, COLOR, SIZE, CONDITION, DESCRIPTION, PRICE_OPT = range(9)


async def add_item_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "📸 <b>Добавление вещи</b>\n\nОтправьте фото вашей вещи:",
        parse_mode="HTML"
    )
    return PHOTO


async def photo_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.photo:
        await update.message.reply_text("Пожалуйста, отправьте фото.")
        return PHOTO

    photo = update.message.photo[-1]
    context.user_data["photo_file_id"] = photo.file_id

    await update.message.reply_text(
        "✏️ Введите название вещи (например: «Синие джинсы Levi's», «Кроссовки Nike Air Max»):"
    )
    return NAME


async def name_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["name"] = update.message.text.strip()
    await update.message.reply_text(
        "📂 Выберите категорию:",
        reply_markup=category_keyboard()
    )
    return CATEGORY


async def category_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "cancel":
        context.user_data.clear()
        await query.edit_message_text("❌ Добавление отменено.")
        return ConversationHandler.END

    category = query.data.replace("cat_", "")
    context.user_data["category"] = category

    await query.edit_message_text(
        "🏷 Введите бренд (например: Zara, Nike, H&M) или напишите <b>пропустить</b>:",
        parse_mode="HTML"
    )
    return BRAND


async def brand_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    context.user_data["brand"] = None if text.lower() in ("пропустить", "skip") else text

    await update.message.reply_text("🎨 Выберите цвет:", reply_markup=color_keyboard())
    return COLOR


async def color_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "color_skip":
        context.user_data["color"] = None
    else:
        context.user_data["color"] = query.data.replace("color_", "")

    await query.edit_message_text("📏 Выберите размер:", reply_markup=size_keyboard())
    return SIZE


async def size_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "size_skip":
        context.user_data["size"] = None
    else:
        context.user_data["size"] = query.data.replace("size_", "")

    await query.edit_message_text("🔧 Выберите состояние вещи:", reply_markup=condition_keyboard())
    return CONDITION


async def condition_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    context.user_data["condition"] = query.data.replace("cond_", "")

    await query.edit_message_text(
        "📝 Добавьте описание или напишите <b>пропустить</b>:\n\n"
        "Например: «Носила 2 раза, без дефектов, в комплекте с коробкой»",
        parse_mode="HTML"
    )
    return DESCRIPTION


async def description_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    context.user_data["description"] = None if text.lower() in ("пропустить", "skip") else text

    await update.message.reply_text(
        "💵 Укажите цену в ₴ или напишите <b>0</b> / <b>пропустить</b>:",
        parse_mode="HTML"
    )
    return PRICE_OPT


async def price_received(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if text.lower() in ("пропустить", "skip", "0"):
        price = None
    else:
        try:
            price = int(text)
        except ValueError:
            await update.message.reply_text("Пожалуйста, введите число или напишите «пропустить».")
            return PRICE_OPT

    photo_file_id = context.user_data["photo_file_id"]
    name = context.user_data["name"]
    category = context.user_data["category"]
    brand = context.user_data.get("brand")
    color = context.user_data.get("color")
    size = context.user_data.get("size")
    condition = context.user_data.get("condition")
    description = context.user_data.get("description")

    async with SessionLocal() as session:
        user = await get_or_create_user(session, update.effective_user)
        item = Item(
            owner_id=user.id,
            photo_file_id=photo_file_id,
            name=name,
            category=category,
            brand=brand,
            color=color,
            size=size,
            condition=condition,
            description=description,
            price=price,
            status="closet",
        )
        session.add(item)
        await session.commit()
        await session.refresh(item)
        item_id = item.id

    context.user_data.clear()

    await update.message.reply_photo(
        photo=photo_file_id,
        caption=(
            "✅ <b>Вещь добавлена в гардероб!</b>\n\n"
            "Выберите статус:\n"
            "• <b>💰 На продажу</b> — разместить на маркетплейсе\n"
            "• <b>🔄 На обмен</b> — предложить для обмена\n"
            "• <b>🏠 Оставить в гардеробе</b> — хранить приватно"
        ),
        parse_mode="HTML",
        reply_markup=item_status_keyboard(item_id)
    )

    return ConversationHandler.END


async def cancel_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("❌ Действие отменено.", reply_markup=main_menu_keyboard())
    return ConversationHandler.END
