from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import pytesseract
from PIL import Image
import os
from datetime import datetime
from io import BytesIO

from app.database import receipts_collection
from app.utils import clean_text, find_total, find_date

router = APIRouter()

@router.post("/receipts")
async def process_receipt(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        image = Image.open(BytesIO(contents))

        # OCR (idiomes definits a .env OCR_LANGUAGES, per defecte "eng+spa")
        lang = os.getenv("OCR_LANGUAGES", "eng+spa")
        text = pytesseract.image_to_string(image, lang=lang)
        text = clean_text(text)

        # Heurístiques: total i data
        extracted_total = find_total(text)
        extracted_date = find_date(text)

        # Desa a Mongo
        receipt_data = {
            "filename": file.filename,
            "text": text,
            "extracted_date": extracted_date,
            "extracted_total": extracted_total,
            "processed_at": datetime.utcnow(),
        }
        result = receipts_collection.insert_one(receipt_data)

        # Desa còpia local del fitxer (escrivim directament)
        save_path = os.getenv("SAVE_RECEIPTS_PATH", "/app/receipts")
        os.makedirs(save_path, exist_ok=True)
        dest = os.path.join(save_path, file.filename)
        with open(dest, "wb") as f:
            f.write(contents)

        return JSONResponse(
            content={
                "message": "✅ Rebut i processat",
                "id": str(result.inserted_id),
                "extracted_total": extracted_total,
                "extracted_date": extracted_date
            }
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processant el tiquet: {e}")

