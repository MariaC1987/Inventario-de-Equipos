import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'Guaymaral_3',
    'port': 3306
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
