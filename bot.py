import os
import json
import logging
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("BOT_TOKEN topilmadi. Render Environment Variables ichiga BOT_TOKEN qo'shing.")

CONTACTS_FILE = "contacts.json"

def load_contacts():
    with open(CONTACTS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {k.lower().strip(): v for k, v in data.items()}

contacts = load_contacts()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Assalomu alaykum!\n\n"
        "Nomer qidirish uchun:\n"
        "/qidir Ism Familiya\n\n"
        "Masalan:\n"
        "/qidir Ali Valiyev"
    )

async def qidir(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Ism va familiya yozing. Masalan: /qidir Ali Valiyev")
        return

    name = " ".join(context.args).lower().strip()
    number = contacts.get(name)

    if number:
        await update.message.reply_text(f"✅ {' '.join(context.args)}\n📞 {number}")
    else:
        await update.message.reply_text("❌ Bu ism-familiya bo‘yicha nomer topilmadi.")

# Render/cron-job.org ping uchun kichik web server
web_app = Flask(__name__)

@web_app.route("/")
def home():
    return "Bot ishlayapti ✅"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    web_app.run(host="0.0.0.0", port=port)

def run_bot():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("qidir", qidir))
    app.run_polling()

if __name__ == "__main__":
    import threading
    threading.Thread(target=run_web, daemon=True).start()
    run_bot()