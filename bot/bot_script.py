import os
import pandas as pd
from pymongo import MongoClient
import logging
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes

# ─── CONFIGURACIÓ ─────────────────────────────────────────────
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
BACKEND_API_URL = os.getenv("BACKEND_API_URL", "http://receipt-backend:8000/receipts")

MONGO_URI = os.getenv("MONGO_URI", "mongodb://receipt-mongo:27017/")
DB_NAME = os.getenv("MONGO_DB", "receipts_ocr")
COLLECTION_NAME = os.getenv("MONGO_COLLECTION", "receipts")
SAVE_PATH = os.getenv("SAVE_RECEIPTS_PATH", "/app/receipts")
OUTPUT_XLSX = os.path.join(SAVE_PATH, "resum_tiquets.xlsx")

# ─── LOGGING ──────────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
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

# ─── COMANDA /resum ───────────────────────────────────────────
async def resum_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        client = MongoClient(MONGO_URI)
        db = client[DB_NAME]
        collection = db[COLLECTION_NAME]

        docs = list(collection.find({}, {"_id": 0}))
        if not docs:
            await update.message.reply_text("⚠️ No hi ha cap tiquet guardat encara.")
            return

        df = pd.DataFrame(docs)
        df.to_excel(OUTPUT_XLSX, index=False)

        await update.message.reply_text("📊 Generant resum...")

        with open(OUTPUT_XLSX, "rb") as f:
            await update.message.reply_document(document=f, filename="resum_tiquets.xlsx", caption="Aquí tens el resum 🧾")

        await update.message.reply_text("✅ Fitxer enviat correctament!")
    except Exception as e:
        await update.message.reply_text(f"❌ Error en generar el resum: {e}")

# ─── MAIN ─────────────────────────────────────────────────────
def main():
    if not BOT_TOKEN:
        raise ValueError("⚠️ No s’ha definit TELEGRAM_BOT_TOKEN al .env")

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("resum", resum_command))
    app.add_handler(MessageHandler(filters.PHOTO, handle_image))

    logger.info("🤖 Bot en funcionament. Esperant missatges...")
    app.run_polling()

if __name__ == "__main__":
    main()
