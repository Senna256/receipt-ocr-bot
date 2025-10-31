from pymongo import MongoClient
import os

MONGO_URI = os.getenv("MONGO_URI", "mongodb://receipt-mongo:27017/")
MONGO_DB = os.getenv("MONGO_DB", "receipts_ocr")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "receipts")

client = MongoClient(MONGO_URI)
db = client[MONGO_DB]
receipts_collection = db[MONGO_COLLECTION]

