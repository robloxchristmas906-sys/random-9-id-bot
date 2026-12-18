```python
import os
import random
import asyncio
import threading
import logging

from flask import Flask
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

logger = logging.getLogger(__name__)

TOKEN = os.getenv("BOT_TOKEN")
MY_ID = os.getenv("MY_ID")

if not TOKEN or not MY_ID:
    raise ValueError("BOT_TOKEN или MY_ID не настроены!")

app = Flask(__name__)

@app.route("/")
def home():
    return "Random 9 ID Bot is running! 🤖"


keyboard = ReplyKeyboardMarkup(
    [["🔄 Другой ID"]],
    resize_keyboard=True
)

telegram_app = Application.builder().token(TOKEN).build()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["waiting_name"] = True

    await update.message.reply_text(
        "👋 Привет!\n\n"
        "Как тебя называть?\n"
        "Настоящее имя указывать необязательно!"
    )


async def send_id(update, context):
    user_id = random.randint(100000000, 999999999)

    name = context.user_data.get("name", "Неизвестно")

    username = update.effective_user.username
    username = f"@{username}" if username else "Нет username"

    await update.message.reply_text(
        f"🎲 Ваш ID: {user_id}",
        reply_markup=keyboard
    )

    try:
        await context.bot.send_message(
            chat_id=int(MY_ID),
            text=(
                "🔔 Выдан новый ID!\n\n"
                f"👤 Имя: {name}\n"
                f"📱 Username: {username}\n"
                f"🎲 ID: {user_id}"
            )
        )

        logger.info("Уведомление владельцу успешно отправлено!")

    except Exception:
        logger.exception("ОШИБКА ОТПРАВКИ УВЕДОМЛЕНИЯ ВЛАДЕЛЬЦУ!")


async def message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if context.user_data.get("waiting_name"):
        context.user_data["name"] = text
        context.user_data["waiting_name"] = False
        await send_id(update, context)

    elif text == "🔄 Другой ID":
        await send_id(update, context)

    else:
        await update.message.reply_text(
            "Нажми кнопку 🔄 Другой ID, чтобы получить новый номер."
        )


telegram_app.add_handler(CommandHandler("start", start))

telegram_app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, message)
)


async def run_bot():
    await telegram_app.initialize()
    await telegram_app.start()
    await telegram_app.updater.start_polling()

    logger.info("TELEGRAM BOT SUCCESSFULLY STARTED!")

    await asyncio.Event().wait()


def start_bot():
    asyncio.run(run_bot())


if __name__ == "__main__":
    threading.Thread(
        target=start_bot,
        daemon=True
    ).start()

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
```
