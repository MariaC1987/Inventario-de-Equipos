from flask import Blueprint, request, jsonify, current_app, url_for
from services.usuarios_service import (
    get_user_by_username,
    get_user_by_email,
    update_user_password
)
from utils.auth_utils import check_password, hash_password
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from flask_mail import Message
import random
import string
import time

# Creamos un Blueprint para las rutas de autenticación
auth_bp = Blueprint('auth', __name__)

# Usamos un diccionario global para guardar los códigos de recuperación temporalmente.
# En producción, usarías una base de datos o un servicio de caché como Redis.
RESET_CODES = {}

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Endpoint para que los usuarios inicien sesión.
    """
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'Falta nombre de usuario o contraseña'}), 400

    user = get_user_by_username(username)

    if user and check_password(user.contrasena_hash, password):
        access_token = create_access_token(identity=user.id)
        return jsonify(access_token=access_token), 200
    else:
        return jsonify({'error': 'Nombre de usuario o contraseña incorrectos'}), 401

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """
    Endpoint para el cierre de sesión.
    """
    current_user_id = get_jwt_identity()
    return jsonify({
        'message': 'Cierre de sesión exitoso. El token expirará.',
        'user_id': current_user_id
    }), 200

@auth_bp.route('/recuperar-contrasena', methods=['POST'])
def recuperar_contrasena():
    data = request.json
    email = data.get('email')

    if not email:
        return jsonify({'error': 'Falta el correo electrónico'}), 400

    user = get_user_by_email(email)
    if user:
        code = ''.join(random.choices(string.digits, k=6))
        
        RESET_CODES[email] = {'code': code, 'exp': time.time() + 300}
        
        msg = Message("Código de Recuperación de Contraseña", recipients=[email])
        msg.body = f"📮  Tu código de verificación ✅ para restablecer la contraseña es: {code}  ✉ "
        
        try:
            # Aquí está la corrección: acceder a la extensión de Flask-Mail
            # a través del contexto de la aplicación.
            current_app.extensions['mail'].send(msg)
        except Exception as e:
            current_app.logger.error(f"Error al enviar correo: {e}")
            return jsonify({'error': 'Error al enviar el correo. Intenta de nuevo.'}), 500

    # Por motivos de seguridad, devuelve el mismo mensaje si el usuario existe o no.
    return jsonify({'message': 'Si el correo está registrado, recibirás un código de verificación.'}), 200

@auth_bp.route('/verificar-codigo', methods=['POST'])
def verificar_codigo():
    data = request.json
    email = data.get('email')
    code = data.get('code')

    if not email or not code:
        return jsonify({'error': 'Falta correo electrónico o código'}), 400

    stored_data = RESET_CODES.get(email)
    
    if stored_data and stored_data['code'] == code and time.time() < stored_data['exp']:
        # El código es válido.
        del RESET_CODES[email]
        return jsonify({'message': 'Código verificado correctamente.'}), 200
    else:
        return jsonify({'error': 'Código inválido o expirado.'}), 400

@auth_bp.route('/restablecer-contrasena', methods=['POST'])
def restablecer_contrasena():
    data = request.json
    email = data.get('email')
    new_password = data.get('new_password')

    if not email or not new_password:
        return jsonify({'error': 'Faltan datos para restablecer la contraseña'}), 400

    user = get_user_by_email(email)
    if not user:
        return jsonify({'error': 'Usuario no encontrado.'}), 404
    
    hashed_password = hash_password(new_password)
    
    success = update_user_password(user.id, hashed_password)

    if success:
        return jsonify({'message': 'Contraseña restablecida exitosamente.'}), 200
    else:
        return jsonify({'error': 'Error al actualizar la contraseña.'}), 500
    
@auth_bp.route('/usuario-por-email', methods=['GET'])
def get_usuario_por_email():
    """
    Endpoint para obtener información del usuario por email
    """
    email = request.args.get('email')
    if not email:
        return jsonify({'error': 'Email requerido'}), 400
    
    user = get_user_by_email(email)
    if user:
        return jsonify({
            'nombre_usuario': user.nombre_usuario,
            'email': user.correo_recuperacion,
            'id': user.id
        }), 200
    else:
        return jsonify({'error': 'Usuario no encontrado'}), 404