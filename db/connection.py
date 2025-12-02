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
    'port': int(os.getenv('DB_PORT', 3306)),
    'autocommit': True,  # ✅ AGREGAR AUTCOMMIT
    'pool_reset_session': True  # ✅ RESETEAR SESIÓN AL DEVOLVER AL POOL
}

# ✅ CREAR POOL MEJORADO
try:
    connection_pool = pooling.MySQLConnectionPool(
        pool_name="guaymaral_pool",
        pool_size=15,  # ✅ AUMENTAR POOL SIZE
        **DB_CONFIG
    )
    print("✅ Pool de conexiones creado exitosamente - Tamaño:", 15)
except Error as e:
    print(f"❌ Error creando pool de conexiones: {e}")
    connection_pool = None

def get_connection():
    """Obtiene una conexión desde el pool de conexiones."""
    try:
        if connection_pool is None:
            print("❌ Pool de conexiones no disponible")
            return None
            
        # ✅ OBTENER CONEXIÓN DIRECTAMENTE DEL POOL SIN USAR 'g'
        connection = connection_pool.get_connection()
        
        # ✅ DEBUG: Ver estado del pool (solo en desarrollo)
        if current_app and current_app.debug:
            print(f"🔌 Conexión obtenida - Pool disponible: {connection_pool._cnx_queue.qsize()}")
            
        return connection
        
    except Error as e:
        print(f"❌ Error obteniendo conexión: {e}")
        if current_app:
            current_app.logger.error(f"Error de conexión: {e}")
        return None

def close_db(e=None):
    """Cierra la conexión a la base de datos de forma segura."""
    # ✅ BUSCAR Y CERRAR CUALQUIER CONEXIÓN EN 'g'
    db_conn = g.pop('db_conn', None)
    
    if db_conn is not None:
        try:
            # Verificar si la conexión sigue activa antes de cerrar
            if hasattr(db_conn, 'is_connected') and db_conn.is_connected():
                db_conn.close()
                if current_app and current_app.debug:
                    print("🔌 Conexión cerrada desde contexto g")
        except Exception as ex:
            if current_app:
                current_app.logger.error(f"Error al cerrar conexión de BD: {str(ex)}")

def get_db():
    """Obtiene una conexión para su uso directo."""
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
            # ✅ CERRAR CONEXIÓN CORRECTAMENTE
            if 'cursor' in locals() and cursor:
                cursor.close()
            if conn.is_connected():
                conn.close()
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
            return results
        except Error as e:
            if current_app:
                current_app.logger.error(f"Error ejecutando procedimiento {proc_name}: {e}")
            conn.rollback()
            return None
        finally:
            # ✅ CERRAR RECURSOS EN FINALLY
            if 'cursor' in locals() and cursor:
                cursor.close()
            if conn.is_connected():
                conn.close()
    return None

def execute_query(query, params=None):
    """Ejecuta consulta SQL (INSERT, UPDATE, DELETE)."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return True
        except Error as e:
            if current_app:
                current_app.logger.error(f"Error ejecutando query: {e}")
            conn.rollback()
            return False
        finally:
            # ✅ CERRAR RECURSOS EN FINALLY
            if 'cursor' in locals() and cursor:
                cursor.close()
            if conn.is_connected():
                conn.close()
    return False

# ✅ NUEVA FUNCIÓN: VERIFICAR ESTADO DEL POOL
def check_pool_status():
    """Verifica el estado actual del pool de conexiones"""
    if connection_pool:
        try:
            return {
                'pool_size': connection_pool.pool_size,
                'available_connections': connection_pool._cnx_queue.qsize(),
                'pool_name': connection_pool.pool_name
            }
        except:
            return {'pool_size': connection_pool.pool_size, 'pool_name': connection_pool.pool_name}
    return {'error': 'Pool no disponible'}