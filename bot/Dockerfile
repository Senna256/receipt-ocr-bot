# Bot de Telegram - OCR client
FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    libtesseract-dev tesseract-ocr tesseract-ocr-eng tesseract-ocr-spa \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python3", "bot_script.py"]
