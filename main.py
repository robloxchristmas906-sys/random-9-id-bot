import os
import random
import threading
import requests
from flask import Flask
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("BOT_TOKEN")
MY_ID = os.getenv("MY_ID")

app = Flask(__name__)

@app.route("/")
def home():
    return "Random 9 ID Bot is running!"

telegram_app = Application.builder().token(TOKEN).build()

keyboard = ReplyKeyboardMarkup(
    [["🔄 Другой ID"]],
    resize_keyboard=True
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["waiting_name"] = True
    await update.message.reply_text(
        "👋 Привет! Как тебя называть?\n"
        "Настоящее имя указывать необязательно!"
    )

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

async def message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("waiting_name"):
        context.user_data["name"] = update.message.text
        context.user_data["waiting_name"] = False

    await send_id(update, context)

async def run_bot():
    await telegram_app.initialize()
    await telegram_app.start()
    await telegram_app.updater.start_polling()

def start_bot():
    import asyncio
    asyncio.run(run_bot())

telegram_app.add_handler(CommandHandler("start", start))
telegram_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message))

threading.Thread(target=start_bot, daemon=True).start()
