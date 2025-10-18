import os
from dotenv import load_dotenv
from mysql.connector import pooling, Error
from flask import g, current_app

# Cargar variables de entorno desde .env
load_dotenv()

# Cargar configuración desde variables de entorno
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'Guaymaral'),
    'port': int(os.getenv('DB_PORT', 3306))
}

# Crear el pool de conexiones
connection_pool = pooling.MySQLConnectionPool(
    pool_name="mypool",
    pool_size=10,
    **DB_CONFIG
)

def get_connection():
    """Obtiene una conexión desde el pool de conexiones."""
    if 'db_conn' not in g:
        try:
            g.db_conn = connection_pool.get_connection()
        except Error as e:
            if current_app:
                current_app.logger.error(f"Error de conexión: {e}")
            g.db_conn = None
    return g.db_conn



def close_db(e=None):
    """Cierra la conexión a la base de datos de forma segura."""
    db = g.pop('db', None)
    
    if db is not None:
        try:
            # Verificar si la conexión sigue activa antes de cerrar
            if hasattr(db, 'is_connected') and callable(getattr(db, 'is_connected')):
                if db.is_connected():
                    db.close()
            else:
                # Si no tiene el método is_connected, simplemente cerrar
                db.close()
        except Exception as ex:
            # Log del error pero no romper la aplicación
            current_app.logger.error(f"Error al cerrar conexión de BD: {str(ex)}")
            # Intentar cerrar de todas formas
            try:
                db.close()
            except:
                pass  # Ignorar cualquier error al cerrar



def get_db():
    """Obtiene una conexión para su uso directo, similar a get_connection pero sin la 'g'."""
    return get_connection()

def init_db():
    """
    Inicializa la base de datos, asegurando que la tabla 'usuarios' exista.
    """
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            # Usamos `CREATE TABLE IF NOT EXISTS` para evitar errores si la tabla ya existe
            query = """
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre_usuario VARCHAR(50) NOT NULL UNIQUE,
                     hashed_password VARCHAR(255) NOT NULL,
                    correo_recuperacion VARCHAR(255) UNIQUE,
                    rol VARCHAR(20) NOT NULL DEFAULT 'normal'
                );
            """
            cursor.execute(query)
            conn.commit()
            if current_app:
                current_app.logger.info("Tabla 'usuarios' verificada o creada exitosamente.")
        except Error as e:
            if current_app:
                current_app.logger.error(f"Error al inicializar la base de datos: {e}")
        finally:
            if 'cursor' in locals() and cursor:
                cursor.close()
            close_db()
    else:
        if current_app:
            current_app.logger.error("No se pudo obtener una conexión para inicializar la base de datos.")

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
            if current_app:
                current_app.logger.error(f"Error ejecutando procedimiento {proc_name}: {e}")
            conn.rollback() # Añadido para revertir cambios en caso de error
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
            if current_app:
                current_app.logger.error(f"Error ejecutando query: {e}")
            conn.rollback() # Añadido para revertir cambios
        finally:
            close_db()
    return False
