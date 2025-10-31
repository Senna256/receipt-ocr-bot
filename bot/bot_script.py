import os
import logging
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes

# ─── CONFIGURACIÓ ─────────────────────────────────────────────
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
BACKEND_API_URL = os.getenv("BACKEND_API_URL", "http://receipt-backend:8000/receipts")

# ─── LOGGING ──────────────────────────────────────────────────
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

logger = logging.getLogger(__name__)

# ─── COMANDES ─────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Hola! Envia’m una imatge d’un tiquet i l’analitzaré amb OCR.")

# ─── PROCESSAR IMATGES ────────────────────────────────────────
async def handle_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo = update.message.photo[-1]
    file = await photo.get_file()
    file_path = f"/app/receipts/{file.file_id}.jpg"
    await file.download_to_drive(file_path)
    await update.message.reply_text("🧾 Rebuda la imatge! Processant...")

    # Enviar al backend FastAPI
    try:
        with open(file_path, "rb") as f:
            files = {"file": f}
            response = requests.post(BACKEND_API_URL, files=files)
        
        if response.status_code == 200:
            data = response.json()
            await update.message.reply_text(f"✅ Processat!\n\n{data}")
        else:
            await update.message.reply_text(f"❌ Error del backend ({response.status_code})")
    except Exception as e:
        logger.error(f"Error enviant al backend: {e}")
        await update.message.reply_text("⚠️ No s’ha pogut enviar al backend.")

# ─── MAIN ─────────────────────────────────────────────────────
def main():
    if not BOT_TOKEN:
        raise ValueError("⚠️ No s’ha definit TELEGRAM_BOT_TOKEN al .env")

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, handle_image))

    logger.info("🤖 Bot en funcionament. Esperant missatges...")
    app.run_polling()

if __name__ == "__main__":
    main()
