import os
from dotenv import load_dotenv
from mysql.connector import pooling, Error
from flask import g, current_app

# Cargar variables de entorno desde .env
load_dotenv()

# Cargar configuración desde variables de entorno o configuración Flask si está disponible
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'Guaymaral'),
    'port': int(os.getenv('DB_PORT', 3306))
}


# Crear el pool de conexiones, tamaño configurable
connection_pool = pooling.MySQLConnectionPool(
    pool_name="mypool",
    pool_size=10,
    **DB_CONFIG
)

def get_connection():
    """Obtiene una conexión desde el pool de conexiones.
    Se integra con Flask para mantener la conexión durante la vida de la petición."""
    if 'db_conn' not in g:
        try:
            g.db_conn = connection_pool.get_connection()
        except Error as e:
            current_app.logger.error(f"Error de conexión: {e}")
            g.db_conn = None
    return g.db_conn

def close_db(e=None):
    """Cierra la conexión abierta al finalizar la petición."""
    db = g.pop('db_conn', None)
    if db is not None:
        db.close()

def execute_procedure(proc_name, params):
    """Ejecuta procedimiento almacenado y retorna resultados si hay."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.callproc(proc_name, params)
            results = []
            for res in cursor.stored_results():
                results.extend(res.fetchall())
            conn.commit()
            cursor.close()
            return results
        except Error as e:
            current_app.logger.error(f"Error ejecutando procedimiento {proc_name}: {e}")
        finally:
            close_db()
    return None

def execute_query(query, params=None):
    """Ejecuta consulta SQL (INSERT, UPDATE, DELETE)."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            cursor.close()
            return True
        except Error as e:
            current_app.logger.error(f"Error ejecutando query: {e}")
        finally:
            close_db()
    return False
