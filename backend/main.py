from fastapi import FastAPI
from app.routes import router as api_router
from pymongo import MongoClient
import os

# --- Configuració del backend ---
app = FastAPI(
    title="Receipt OCR Backend",
    description="API per gestionar els tiquets OCR i guardar-los a MongoDB",
    version="1.0.0",
)

# --- Connexió amb MongoDB ---
MONGO_URL = os.getenv("MONGO_URI", "mongodb://receipt-mongo:27017/")
client = MongoClient(MONGO_URL)
db = client[os.getenv("MONGO_DB", "receipts_ocr")]

# --- Rutes principals ---
app.include_router(api_router)

# --- Endpoint de test ---
@app.get("/")
async def root():
    return {"message": "✅ Backend OCR actiu i connectat a MongoDB"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=os.getenv("BACKEND_HOST","0.0.0.0"), port=int(os.getenv("BACKEND_PORT",8000)))
