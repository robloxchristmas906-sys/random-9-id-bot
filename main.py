import os
import random
import requests
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.getenv("BOT_TOKEN")
MY_ID = os.getenv("MY_ID")

keyboard = ReplyKeyboardMarkup(
    [["🔄 Другой ID"]],
    resize_keyboard=True
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Привет! Как тебя называть?\n"
        "Настоящее имя указывать необязательно!"
    )
    context.user_data["waiting_name"] = True

async def message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.message.text

    if context.user_data.get("waiting_name"):
        context.user_data["name"] = name
        context.user_data["waiting_name"] = False
        await send_id(update, context)
    else:
        await send_id(update, context)

async def send_id(update, context):
    user_id = random.randint(100000000, 999999999)
    name = context.user_data.get("name", "Неизвестно")

    await update.message.reply_text(
        f"🎲 Ваш ID: {user_id}",
        reply_markup=keyboard
    )

    if MY_ID:
        await context.bot.send_message(
            chat_id=MY_ID,
            text=f"🔔 Новый ID!\n👤 Имя: {name}\n🎲 ID: {user_id}"
        )

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message))

app.run_polling()
