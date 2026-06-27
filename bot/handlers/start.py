from telegram import Update
from telegram.ext import ContextTypes
from database import SessionLocal
from helpers import get_or_create_user
from keyboards import main_menu_keyboard


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    async with SessionLocal() as session:
        await get_or_create_user(session, update.effective_user)

    first_name = update.effective_user.first_name
    text = (
        f"👗 Добро пожаловать в <b>ClosetSwap</b>, {first_name}!\n\n"
        "Ваш цифровой гардероб и маркетплейс одежды.\n\n"
        "<b>Что вы можете делать:</b>\n"
        "• <b>Мой гардероб</b> — просмотр и управление вещами\n"
        "• <b>Добавить вещь</b> — загрузить одежду с фото\n"
        "• <b>Маркетплейс</b> — просматривать чужие вещи\n"
        "• <b>Обмены</b> — управление предложениями обмена\n\n"
        "Начнём! 🚀"
    )
    await update.message.reply_text(text, parse_mode="HTML", reply_markup=main_menu_keyboard())


async def help_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "ℹ️ <b>Помощь — ClosetSwap</b>\n\n"
        "<b>Команды:</b>\n"
        "/start — Главное меню\n"
        "/mycloset — Мой гардероб\n"
        "/add — Добавить вещь\n"
        "/market — Маркетплейс\n"
        "/exchanges — Мои обмены\n"
        "/cancel — Отменить текущее действие\n\n"
        "<b>Как добавить вещь:</b>\n"
        "1. Нажмите ➕ Добавить вещь\n"
        "2. Отправьте фото вещи\n"
        "3. Заполните название, категорию и детали\n"
        "4. Выберите: Продажа, Обмен или Гардероб\n\n"
        "<b>Как предложить обмен:</b>\n"
        "1. Найдите вещь в Маркетплейсе\n"
        "2. Нажмите 🔄 Предложить обмен\n"
        "3. Выберите вашу вещь для обмена\n"
        "4. Владелец получит уведомление\n\n"
        "По вопросам: обратитесь к @BotFather 😊"
    )
    await update.message.reply_text(text, parse_mode="HTML", reply_markup=main_menu_keyboard())
