import os
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import Error

# Cargar variables de entorno desde el archivo .env
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

DB_CONFIG = {
    'host': os.getenv('DB_HOST'),
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASSWORD'),
    'database': os.getenv('DB_NAME'),
    'port': int(os.getenv('DB_PORT', 3306))
}

def get_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Error de conexión: {e}")
    return None

def execute_procedure(proc_name, params):
    """Ejecuta un procedimiento almacenado y devuelve resultados si los hay"""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.callproc(proc_name, params)
            results = []
            # Extraer resultados del procedimiento almacenado
            for res in cursor.stored_results():
                results.extend(res.fetchall())
            conn.commit()
            cursor.close()
            return results
        except Error as e:
            print(f"Error ejecutando procedimiento: {e}")
        finally:
            conn.close()
    return None

def execute_query(query, params=None):
    """Ejecuta una consulta SQL (INSERT, UPDATE, DELETE)"""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error ejecutando query: {e}")
        finally:
            conn.close()
    return False
