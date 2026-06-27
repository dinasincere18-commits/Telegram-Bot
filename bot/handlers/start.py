from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy.ext.asyncio import AsyncSession
from database import SessionLocal
from helpers import get_or_create_user
from keyboards import main_menu_keyboard


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with SessionLocal() as session:
        user = await get_or_create_user(session, update.effective_user)

    first_name = update.effective_user.first_name
    text = (
        f"👗 Welcome to <b>ClosetSwap</b>, {first_name}!\n\n"
        "Your digital wardrobe and second-hand marketplace.\n\n"
        "What you can do:\n"
        "• <b>My Closet</b> — view and manage your items\n"
        "• <b>Add Item</b> — upload clothes with photo\n"
        "• <b>Marketplace</b> — browse items for sale or exchange\n"
        "• <b>Exchanges</b> — manage your exchange proposals\n\n"
        "Let's get started! 🚀"
    )
    await update.message.reply_text(text, parse_mode="HTML", reply_markup=main_menu_keyboard())


async def help_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "ℹ️ <b>ClosetSwap Help</b>\n\n"
        "<b>Commands:</b>\n"
        "/start — Main menu\n"
        "/mycloset — View your closet\n"
        "/add — Add a new item\n"
        "/market — Browse marketplace\n"
        "/exchanges — Your exchange proposals\n\n"
        "<b>How to add an item:</b>\n"
        "1. Tap ➕ Add Item\n"
        "2. Send a photo of your item\n"
        "3. Choose category and details\n"
        "4. Set it as For Sale, For Exchange, or keep in closet\n\n"
        "<b>How to exchange:</b>\n"
        "1. Find an item you like in the Marketplace\n"
        "2. Tap 🔄 Propose Exchange\n"
        "3. Choose one of your items to offer\n"
        "4. The owner will receive your proposal\n\n"
        "Questions? Contact @support"
    )
    await update.message.reply_text(text, parse_mode="HTML", reply_markup=main_menu_keyboard())
