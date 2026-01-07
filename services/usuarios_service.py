from models.usuario import Usuario
from db.connection import get_connection
from mysql.connector import Error
from flask import current_app

def get_user_by_username(username):
    """
    Busca un usuario en la base de datos por su nombre de usuario.
    """
    conn = get_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM usuarios WHERE nombre_usuario = %s", (username,))
        user_data = cursor.fetchone()
        
        if user_data:
            user = Usuario(**user_data)
            print(f"✅ Usuario encontrado: {user.nombre_usuario}, Rol: {user.rol}")
            return user
        else:
            print(f"❌ Usuario no encontrado: {username}")
            return None
            
    except Error as e:
        print(f"❌ Error buscando usuario: {e}")
        return None
    finally:
        if 'cursor' in locals():
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def get_user_by_email(email):
    """
    Busca un usuario en la base de datos por su correo electrónico de recuperación.
    """
    conn = get_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM usuarios WHERE correo_recuperacion = %s", (email,))
        user_data = cursor.fetchone()
        
        if user_data:
            return Usuario(**user_data)
        return None
        
    except Error as e:
        print(f"❌ Error buscando usuario por email: {e}")
        return None
    finally:
        if 'cursor' in locals():
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def update_user_password(user_id, hashed_password):
    """
    Actualiza la contraseña de un usuario por su ID.
    """
    conn = get_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE usuarios SET hashed_password = %s WHERE id = %s", 
            (hashed_password, user_id)
        )
        conn.commit()
        return cursor.rowcount > 0
        
    except Error as e:
        print(f"❌ Error actualizando contraseña: {e}")
        conn.rollback()
        return False
    finally:
        if 'cursor' in locals():
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

#-------------------------------------------------------------------------------------------------

def get_user_by_id(user_id):
    """
    Busca un usuario en la base de datos por su ID.
    """
    conn = get_connection()
    if not conn:
        return None
        
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM usuarios WHERE id = %s", (user_id,))
        user_data = cursor.fetchone()
        
        if user_data:
            return Usuario(**user_data)
        return None
        
    except Error as e:
        print(f"❌ Error obteniendo usuario por ID: {e}")
        return None
    finally:
        if 'cursor' in locals():
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

#-------------------------------------------------------------------------------------------------

def authenticate_user(username, password):
    """
    Autentica un usuario verificando username y password.
    """
    from utils.auth_utils import check_password
    
    user = get_user_by_username(username)
    if user and check_password(user.hashed_password, password):
        return user
    return None