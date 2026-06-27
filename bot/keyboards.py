from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

CATEGORIES = ["👚 Верх", "👖 Низ", "👗 Платья", "🧥 Верхняя одежда", "👟 Обувь", "👜 Сумки", "💍 Аксессуары", "🩱 Купальники", "🧣 Другое"]
SIZES = ["XS", "S", "M", "L", "XL", "XXL", "36", "37", "38", "39", "40", "41", "42", "43", "44", "Один размер"]
CONDITIONS = ["🌟 Новое с бирками", "✨ Как новое", "👍 Хорошее", "👌 Удовлетворительное", "📦 На запчасти"]
COLORS = ["⚫ Чёрный", "⚪ Белый", "🔴 Красный", "🔵 Синий", "🟢 Зелёный", "🟡 Жёлтый", "🟠 Оранжевый", "🟣 Фиолетовый", "🩷 Розовый", "🤎 Коричневый", "🩶 Серый", "🌈 Разноцветный"]

CATEGORY_MAP = {
    "👚 Верх": "tops", "👖 Низ": "bottoms", "👗 Платья": "dresses",
    "🧥 Верхняя одежда": "outerwear", "👟 Обувь": "shoes", "👜 Сумки": "bags",
    "💍 Аксессуары": "accessories", "🩱 Купальники": "swimwear", "🧣 Другое": "other"
}

CATEGORY_RU = {
    "tops": "Верх", "bottoms": "Низ", "dresses": "Платья",
    "outerwear": "Верхняя одежда", "shoes": "Обувь", "bags": "Сумки",
    "accessories": "Аксессуары", "swimwear": "Купальники", "other": "Другое"
}

CATEGORY_EMOJI = {
    "tops": "👚", "bottoms": "👖", "dresses": "👗", "outerwear": "🧥",
    "shoes": "👟", "bags": "👜", "accessories": "💍", "swimwear": "🩱", "other": "🧣"
}


def main_menu_keyboard():
    keyboard = [
        [KeyboardButton("👗 Мой гардероб"), KeyboardButton("➕ Добавить вещь")],
        [KeyboardButton("🛍 Маркетплейс"), KeyboardButton("🔄 Обмены")],
        [KeyboardButton("ℹ️ Помощь")],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def category_keyboard():
    buttons = []
    row = []
    for cat in CATEGORIES:
        row.append(InlineKeyboardButton(cat, callback_data=f"cat_{CATEGORY_MAP[cat]}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("❌ Отмена", callback_data="cancel")])
    return InlineKeyboardMarkup(buttons)


def size_keyboard():
    buttons = []
    row = []
    for size in SIZES:
        row.append(InlineKeyboardButton(size, callback_data=f"size_{size}"))
        if len(row) == 4:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("⏭ Пропустить", callback_data="size_skip")])
    return InlineKeyboardMarkup(buttons)


def condition_keyboard():
    buttons = [[InlineKeyboardButton(c, callback_data=f"cond_{i}")] for i, c in enumerate(CONDITIONS)]
    return InlineKeyboardMarkup(buttons)


def color_keyboard():
    buttons = []
    row = []
    for color in COLORS:
        color_name = color.split(" ", 1)[1]
        row.append(InlineKeyboardButton(color, callback_data=f"color_{color_name}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("⏭ Пропустить", callback_data="color_skip")])
    return InlineKeyboardMarkup(buttons)


def item_status_keyboard(item_id: int):
    buttons = [
        [InlineKeyboardButton("💰 На продажу", callback_data=f"status_sale_{item_id}"),
         InlineKeyboardButton("🔄 На обмен", callback_data=f"status_exchange_{item_id}")],
        [InlineKeyboardButton("🏠 Оставить в гардеробе", callback_data=f"status_closet_{item_id}")],
        [InlineKeyboardButton("🗑 Удалить вещь", callback_data=f"delete_{item_id}")],
    ]
    return InlineKeyboardMarkup(buttons)


def item_actions_keyboard(item_id: int, owner_telegram_id: int, status: str, is_owner: bool):
    buttons = []
    if is_owner:
        buttons.append([InlineKeyboardButton("⚙️ Управление", callback_data=f"manage_{item_id}")])
    else:
        if status == "for_sale":
            buttons.append([InlineKeyboardButton("💬 Написать продавцу", url=f"tg://user?id={owner_telegram_id}")])
        if status == "for_exchange":
            buttons.append([InlineKeyboardButton("🔄 Предложить обмен", callback_data=f"propose_{item_id}")])
            buttons.append([InlineKeyboardButton("💬 Написать владельцу", url=f"tg://user?id={owner_telegram_id}")])
        if status == "for_sale":
            buttons.append([InlineKeyboardButton("💬 Написать продавцу", url=f"tg://user?id={owner_telegram_id}")])
    return InlineKeyboardMarkup(buttons)


def marketplace_filter_keyboard():
    buttons = [
        [InlineKeyboardButton("📂 По категории", callback_data="filter_category"),
         InlineKeyboardButton("📏 По размеру", callback_data="filter_size")],
        [InlineKeyboardButton("🏷 Продажа", callback_data="filter_sale"),
         InlineKeyboardButton("🔄 Обмен", callback_data="filter_exchange")],
        [InlineKeyboardButton("🔍 Все вещи", callback_data="filter_all")],
    ]
    return InlineKeyboardMarkup(buttons)


def filter_category_keyboard():
    buttons = []
    row = []
    for cat in CATEGORIES:
        row.append(InlineKeyboardButton(cat, callback_data=f"fcat_{CATEGORY_MAP[cat]}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("🔙 Назад", callback_data="back_market")])
    return InlineKeyboardMarkup(buttons)


def filter_size_keyboard():
    buttons = []
    row = []
    for size in SIZES:
        row.append(InlineKeyboardButton(size, callback_data=f"fsize_{size}"))
        if len(row) == 4:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("🔙 Назад", callback_data="back_market")])
    return InlineKeyboardMarkup(buttons)


def exchange_offer_keyboard(items):
    buttons = []
    for item in items:
        emoji = CATEGORY_EMOJI.get(item.category, "👕")
        label = f"{emoji} {item.name}"
        buttons.append([InlineKeyboardButton(label, callback_data=f"offer_{item.id}")])
    buttons.append([InlineKeyboardButton("❌ Отмена", callback_data="cancel_exchange")])
    return InlineKeyboardMarkup(buttons)


def confirm_exchange_keyboard(proposal_id: int):
    buttons = [
        [InlineKeyboardButton("✅ Принять", callback_data=f"accept_{proposal_id}"),
         InlineKeyboardButton("❌ Отклонить", callback_data=f"decline_{proposal_id}")]
    ]
    return InlineKeyboardMarkup(buttons)
