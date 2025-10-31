# Backend - FastAPI + MongoDB
FROM python:3.11-slim

# Instal·la dependències del sistema
RUN apt-get update && apt-get install -y \
    libtesseract-dev tesseract-ocr tesseract-ocr-eng tesseract-ocr-spa \
    && rm -rf /var/lib/apt/lists/*

# Directori de treball
WORKDIR /app

# Copia els fitxers
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Exposa el port
EXPOSE 8000

# Executa l’aplicació
CMD ["python3", "main.py"]
