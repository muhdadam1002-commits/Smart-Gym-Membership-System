import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",
    "password": "",          # kosong kalau XAMPP default
    "database": "gym_system"
}

def get_connection():
    """Return connection ke MySQL XAMPP."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        raise ConnectionError(f"Gagal connect database: {e}")
    