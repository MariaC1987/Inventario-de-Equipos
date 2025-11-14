from db.connection import get_connection, close_db
from flask import g, current_app
from mysql.connector import Error

class Usuario:
    def __init__(self, id, nombre_usuario, hashed_password, correo_recuperacion, rol):
        self.id = id
        self.nombre_usuario = nombre_usuario
        self.contrasena_hash = hashed_password  # Mapea 'hashed_password' a 'contrasena_hash'
        self.correo_recuperacion = correo_recuperacion
        self.rol = rol

    @staticmethod
    def get_by_username(username):
        conn = get_connection()
        if not conn:
            return None
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM usuarios WHERE nombre_usuario = %s", (username,))
            user_data = cursor.fetchone()
            if user_data:
                return Usuario(**user_data)
        except Error as e:
            if current_app:
                current_app.logger.error(f"Error al obtener usuario por nombre: {e}")
        finally:
            cursor.close()
            close_db()
        return None

    @staticmethod
    def get_by_email(email):
        conn = get_connection()
        if not conn:
            return None
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM usuarios WHERE correo_recuperacion = %s", (email,))
            user_data = cursor.fetchone()
            if user_data:
                return Usuario(**user_data)
        except Error as e:
            if current_app:
                current_app.logger.error(f"Error al obtener usuario por email: {e}")
        finally:
            cursor.close()
            close_db()
        return None

    @staticmethod
    def update_password(user_id, hashed_password):
        conn = get_connection()
        if not conn:
            return False
        cursor = conn.cursor()
        try:
            # Change 'contrasena_hash' to 'hashed_password' to match the database column.
            cursor.execute("UPDATE usuarios SET hashed_password = %s WHERE id = %s", (hashed_password, user_id))
            conn.commit()
            return cursor.rowcount > 0
        except Error as e:
            conn.rollback()
            if current_app:
                current_app.logger.error(f"Error al actualizar la contraseña: {e}")
            return False
        finally:
            cursor.close()
            close_db()

            