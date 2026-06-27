from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

CATEGORIES = ["👚 Tops", "👖 Bottoms", "👗 Dresses", "🧥 Outerwear", "👟 Shoes", "👜 Bags", "💍 Accessories", "🩱 Swimwear", "🧣 Other"]
SIZES = ["XS", "S", "M", "L", "XL", "XXL", "36", "37", "38", "39", "40", "41", "42", "43", "44", "One Size"]
CONDITIONS = ["🌟 New with tags", "✨ Like new", "👍 Good", "👌 Fair", "📦 For parts"]
COLORS = ["⚫ Black", "⚪ White", "🔴 Red", "🔵 Blue", "🟢 Green", "🟡 Yellow", "🟠 Orange", "🟣 Purple", "🩷 Pink", "🤎 Brown", "🩶 Grey", "🌈 Multicolor"]

CATEGORY_MAP = {
    "👚 Tops": "tops", "👖 Bottoms": "bottoms", "👗 Dresses": "dresses",
    "🧥 Outerwear": "outerwear", "👟 Shoes": "shoes", "👜 Bags": "bags",
    "💍 Accessories": "accessories", "🩱 Swimwear": "swimwear", "🧣 Other": "other"
}

CATEGORY_EMOJI = {v: k.split(" ")[0] for k, v in CATEGORY_MAP.items()}


def main_menu_keyboard():
    keyboard = [
        [KeyboardButton("👗 My Closet"), KeyboardButton("➕ Add Item")],
        [KeyboardButton("🛍 Marketplace"), KeyboardButton("🔄 Exchanges")],
        [KeyboardButton("ℹ️ Help")],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def category_keyboard():
    buttons = []
    row = []
    for i, cat in enumerate(CATEGORIES):
        row.append(InlineKeyboardButton(cat, callback_data=f"cat_{CATEGORY_MAP[cat]}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel")])
    return InlineKeyboardMarkup(buttons)


def size_keyboard():
    buttons = []
    row = []
    for i, size in enumerate(SIZES):
        row.append(InlineKeyboardButton(size, callback_data=f"size_{size}"))
        if len(row) == 4:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("⏭ Skip", callback_data="size_skip")])
    return InlineKeyboardMarkup(buttons)


def condition_keyboard():
    buttons = [[InlineKeyboardButton(c, callback_data=f"cond_{i}")] for i, c in enumerate(CONDITIONS)]
    return InlineKeyboardMarkup(buttons)


def color_keyboard():
    buttons = []
    row = []
    for i, color in enumerate(COLORS):
        row.append(InlineKeyboardButton(color, callback_data=f"color_{color.split(' ')[1]}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("⏭ Skip", callback_data="color_skip")])
    return InlineKeyboardMarkup(buttons)


def item_status_keyboard(item_id: int):
    buttons = [
        [InlineKeyboardButton("💰 For Sale", callback_data=f"status_sale_{item_id}"),
         InlineKeyboardButton("🔄 For Exchange", callback_data=f"status_exchange_{item_id}")],
        [InlineKeyboardButton("🏠 Keep in Closet", callback_data=f"status_closet_{item_id}")],
        [InlineKeyboardButton("🗑 Delete Item", callback_data=f"delete_{item_id}")],
    ]
    return InlineKeyboardMarkup(buttons)


def item_actions_keyboard(item_id: int, owner_telegram_id: int, status: str, is_owner: bool):
    buttons = []
    if is_owner:
        buttons.append([InlineKeyboardButton("⚙️ Manage", callback_data=f"manage_{item_id}")])
    else:
        if status == "for_sale":
            buttons.append([InlineKeyboardButton(f"💬 Contact Seller", url=f"tg://user?id={owner_telegram_id}")])
        if status == "for_exchange":
            buttons.append([InlineKeyboardButton("🔄 Propose Exchange", callback_data=f"propose_{item_id}")])
        buttons.append([InlineKeyboardButton("💬 Contact Owner", url=f"tg://user?id={owner_telegram_id}")])
    return InlineKeyboardMarkup(buttons)


def marketplace_filter_keyboard():
    buttons = [
        [InlineKeyboardButton("📂 By Category", callback_data="filter_category"),
         InlineKeyboardButton("📏 By Size", callback_data="filter_size")],
        [InlineKeyboardButton("🏷 For Sale", callback_data="filter_sale"),
         InlineKeyboardButton("🔄 For Exchange", callback_data="filter_exchange")],
        [InlineKeyboardButton("🔍 All Items", callback_data="filter_all")],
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
    buttons.append([InlineKeyboardButton("🔙 Back", callback_data="back_market")])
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
    buttons.append([InlineKeyboardButton("🔙 Back", callback_data="back_market")])
    return InlineKeyboardMarkup(buttons)


def exchange_offer_keyboard(items):
    buttons = []
    for item in items:
        emoji = CATEGORY_EMOJI.get(item.category, "👕")
        label = f"{emoji} {item.name}"
        buttons.append([InlineKeyboardButton(label, callback_data=f"offer_{item.id}")])
    buttons.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel")])
    return InlineKeyboardMarkup(buttons)


def confirm_exchange_keyboard(proposal_id: int):
    buttons = [
        [InlineKeyboardButton("✅ Accept", callback_data=f"accept_{proposal_id}"),
         InlineKeyboardButton("❌ Decline", callback_data=f"decline_{proposal_id}")]
    ]
    return InlineKeyboardMarkup(buttons)
