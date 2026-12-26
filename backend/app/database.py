from pymongo import MongoClient
from app.config import MONGODB_URI, DATABASE_NAME
import certifi

client = MongoClient(
    MONGODB_URI,
    tls=True,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=20000,
    connectTimeoutMS=20000
)

db = client[DATABASE_NAME]

users_collection = db["users"]
transactions_collection = db["transactions"]
reports_collection = db["reports"]
alerts_collection = db["alerts"]
chat_collection = db["chat_history"]


def check_database_connection():
    client.admin.command("ping")
    return True