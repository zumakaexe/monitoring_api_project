# db.py
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os

load_dotenv()  # lee el .env

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "database": os.getenv("DB_NAME", "mon"),
    "user": os.getenv("DB_USER", "monuser"),
    "password": os.getenv("DB_PASSWORD", "monpassword"),
}


def get_connection():
    """Devuelve una conexión nueva a la base de datos."""
    return mysql.connector.connect(**DB_CONFIG)
