# db/conexion.py
import mysql.connector
from mysql.connector import Error
import os
import hashlib, binascii

# Configura aquí tu conexión (ajusta host/user/password/database)
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "root"),
    "database": os.getenv("DB_NAME", "monitoreo_temperatura"),
    "port": int(os.getenv("DB_PORT", 3306))
}

def crear_conexion():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print("Error al conectar a MySQL:", e)
        return None

# ----- hashing simple con pbkdf2 -----
def hash_password(password: str, salt: bytes = None):
    if salt is None:
        salt = hashlib.sha256(os.urandom(60)).digest()
    dk = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100_000)
    return binascii.hexlify(salt).decode() + ":" + binascii.hexlify(dk).decode()

def verify_password(stored: str, provided_password: str) -> bool:
    """
    Verifica la contraseña. Soporta:
      - valores hasheados en formato 'salthex:dkhex' (PBKDF2)
      - valores en texto plano (comparación directa)
    """
    if not stored:
        return False

    # Si parece estar hasheado (contiene ':', y hex) -> comprobar PBKDF2
    if ':' in stored:
        try:
            salt_hex, dk_hex = stored.split(":")
            salt = binascii.unhexlify(salt_hex)
            dk_check = hashlib.pbkdf2_hmac('sha256', provided_password.encode(), salt, 100_000)
            return binascii.hexlify(dk_check).decode() == dk_hex
        except Exception:
            return False
    else:
        # Comparación directa para texto plano (NO seguro)
        return stored == provided_password
