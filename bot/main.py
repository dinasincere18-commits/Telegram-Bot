import os
import sys
import logging
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ConversationHandler, filters
)
from database import init_db
from handlers.start import start_handler, help_handler
from handlers.closet import mycloset_handler, manage_item_callback, status_callback, delete_item_callback
from handlers.add_item import (
    add_item_start, photo_received, name_received, category_callback,
    brand_received, color_callback, size_callback, condition_callback,
    description_received, price_received, cancel_handler,
    PHOTO, NAME, CATEGORY, BRAND, COLOR, SIZE, CONDITION, DESCRIPTION, PRICE_OPT
)
from handlers.marketplace import (
    marketplace_handler, filter_callback, propose_exchange_callback,
    offer_item_callback, accept_exchange_callback, decline_exchange_callback
)
from handlers.exchanges import exchanges_handler

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    stream=sys.stdout
)
logger = logging.getLogger(__name__)


def build_application() -> Application:
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN environment variable not set!")

    app = Application.builder().token(token).build()

    add_item_conv = ConversationHandler(
        entry_points=[
            CommandHandler("add", add_item_start),
            MessageHandler(filters.Regex("^➕ Add Item$"), add_item_start),
        ],
        states={
            PHOTO: [MessageHandler(filters.PHOTO, photo_received)],
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, name_received)],
            CATEGORY: [CallbackQueryHandler(category_callback, pattern="^(cat_|cancel$)")],
            BRAND: [MessageHandler(filters.TEXT & ~filters.COMMAND, brand_received)],
            COLOR: [CallbackQueryHandler(color_callback, pattern="^color_")],
            SIZE: [CallbackQueryHandler(size_callback, pattern="^size_")],
            CONDITION: [CallbackQueryHandler(condition_callback, pattern="^cond_")],
            DESCRIPTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, description_received)],
            PRICE_OPT: [MessageHandler(filters.TEXT & ~filters.COMMAND, price_received)],
        },
        fallbacks=[
            CommandHandler("cancel", cancel_handler),
            MessageHandler(filters.Regex("^❌ Cancel$"), cancel_handler),
        ],
        allow_reentry=True,
    )

    app.add_handler(CommandHandler("start", start_handler))
    app.add_handler(CommandHandler("help", help_handler))
    app.add_handler(CommandHandler("mycloset", mycloset_handler))
    app.add_handler(CommandHandler("market", marketplace_handler))
    app.add_handler(CommandHandler("exchanges", exchanges_handler))

    app.add_handler(add_item_conv)

    app.add_handler(MessageHandler(filters.Regex("^👗 My Closet$"), mycloset_handler))
    app.add_handler(MessageHandler(filters.Regex("^🛍 Marketplace$"), marketplace_handler))
    app.add_handler(MessageHandler(filters.Regex("^🔄 Exchanges$"), exchanges_handler))
    app.add_handler(MessageHandler(filters.Regex("^ℹ️ Help$"), help_handler))

    app.add_handler(CallbackQueryHandler(manage_item_callback, pattern="^manage_"))
    app.add_handler(CallbackQueryHandler(status_callback, pattern="^status_"))
    app.add_handler(CallbackQueryHandler(delete_item_callback, pattern="^delete_"))
    app.add_handler(CallbackQueryHandler(filter_callback, pattern="^(filter_|back_market|fcat_|fsize_)"))
    app.add_handler(CallbackQueryHandler(propose_exchange_callback, pattern="^propose_"))
    app.add_handler(CallbackQueryHandler(offer_item_callback, pattern="^offer_"))
    app.add_handler(CallbackQueryHandler(accept_exchange_callback, pattern="^accept_"))
    app.add_handler(CallbackQueryHandler(decline_exchange_callback, pattern="^decline_"))

    return app


async def post_init(application: Application) -> None:
    await init_db()
    logger.info("Database initialized.")


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN environment variable not set!")

    logger.info("ClosetSwap bot starting...")
    app = (
        Application.builder()
        .token(token)
        .post_init(post_init)
        .build()
    )

    add_item_conv = ConversationHandler(
        entry_points=[
            CommandHandler("add", add_item_start),
            MessageHandler(filters.Regex("^➕ Add Item$"), add_item_start),
        ],
        states={
            PHOTO: [MessageHandler(filters.PHOTO, photo_received)],
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, name_received)],
            CATEGORY: [CallbackQueryHandler(category_callback, pattern="^(cat_|cancel$)")],
            BRAND: [MessageHandler(filters.TEXT & ~filters.COMMAND, brand_received)],
            COLOR: [CallbackQueryHandler(color_callback, pattern="^color_")],
            SIZE: [CallbackQueryHandler(size_callback, pattern="^size_")],
            CONDITION: [CallbackQueryHandler(condition_callback, pattern="^cond_")],
            DESCRIPTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, description_received)],
            PRICE_OPT: [MessageHandler(filters.TEXT & ~filters.COMMAND, price_received)],
        },
        fallbacks=[
            CommandHandler("cancel", cancel_handler),
            MessageHandler(filters.Regex("^❌ Cancel$"), cancel_handler),
        ],
        allow_reentry=True,
    )

    app.add_handler(CommandHandler("start", start_handler))
    app.add_handler(CommandHandler("help", help_handler))
    app.add_handler(CommandHandler("mycloset", mycloset_handler))
    app.add_handler(CommandHandler("market", marketplace_handler))
    app.add_handler(CommandHandler("exchanges", exchanges_handler))

    app.add_handler(add_item_conv)

    app.add_handler(MessageHandler(filters.Regex("^👗 My Closet$"), mycloset_handler))
    app.add_handler(MessageHandler(filters.Regex("^🛍 Marketplace$"), marketplace_handler))
    app.add_handler(MessageHandler(filters.Regex("^🔄 Exchanges$"), exchanges_handler))
    app.add_handler(MessageHandler(filters.Regex("^ℹ️ Help$"), help_handler))

    app.add_handler(CallbackQueryHandler(manage_item_callback, pattern="^manage_"))
    app.add_handler(CallbackQueryHandler(status_callback, pattern="^status_"))
    app.add_handler(CallbackQueryHandler(delete_item_callback, pattern="^delete_"))
    app.add_handler(CallbackQueryHandler(filter_callback, pattern="^(filter_|back_market|fcat_|fsize_)"))
    app.add_handler(CallbackQueryHandler(propose_exchange_callback, pattern="^propose_"))
    app.add_handler(CallbackQueryHandler(offer_item_callback, pattern="^offer_"))
    app.add_handler(CallbackQueryHandler(accept_exchange_callback, pattern="^accept_"))
    app.add_handler(CallbackQueryHandler(decline_exchange_callback, pattern="^decline_"))

    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
