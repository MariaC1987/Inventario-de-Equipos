from flask import Blueprint, request, jsonify, current_app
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

    # ✅ DEBUG: Ver qué datos viene del usuario
    print(f"🔍 Usuario encontrado: {user}")
    if user:
        print(f"🔍 Rol del usuario: {user.rol}")
        print(f"🔍 Contraseña hash: {user.hashed_password}")

    if user and check_password(user.hashed_password, password):
        access_token = create_access_token(identity=user.id)
        
        # ✅ CORREGIDO: Incluir el rol en la respuesta
        return jsonify({
            'access_token': access_token,
            'user': {
                'id': user.id,
                'username': user.nombre_usuario,
                'email': user.correo_recuperacion,
                'rol': user.rol
            }
        }), 200
    else:
        return jsonify({'error': 'Nombre de usuario o contraseña incorrectos'}), 401

@auth_bp.route('/logout', methods=['POST'])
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
        
        msg = Message(
            "🔐 Recuperación de Contraseña - Club Guaymaral",
            recipients=[email],
            sender=current_app.config['MAIL_DEFAULT_SENDER']
        )
        
        # ✅ Email con HTML bonito en paleta verde
        msg.html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{
                    font-family: 'Arial', sans-serif;
                    line-height: 1.6;
                    color: #06090D;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                    background-color: #F8FAFC;
                }}
                .container {{
                    background: #FFFFFF;
                    border-radius: 12px;
                    overflow: hidden;
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                }}
                .header {{
                    background: linear-gradient(135deg, #0D4014, #728C14);
                    color: white;
                    padding: 40px 30px;
                    text-align: center;
                }}
                .header h1 {{
                    margin: 0;
                    font-size: 28px;
                    font-weight: bold;
                }}
                .header p {{
                    margin: 10px 0 0 0;
                    opacity: 0.9;
                    font-size: 16px;
                }}
                .content {{
                    padding: 40px 30px;
                }}
                .code-container {{
                    text-align: center;
                    margin: 30px 0;
                }}
                .code {{
                    background: #B4BF5E;
                    color: #06090D;
                    font-size: 36px;
                    font-weight: bold;
                    padding: 25px;
                    text-align: center;
                    border-radius: 10px;
                    margin: 20px auto;
                    letter-spacing: 10px;
                    display: inline-block;
                    min-width: 280px;
                    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
                }}
                .instructions {{
                    background: #CED9A7;
                    padding: 20px;
                    border-radius: 8px;
                    margin: 25px 0;
                    border-left: 4px solid #728C14;
                }}
                .warning {{
                    background: #fff3cd;
                    border: 1px solid #ffeaa7;
                    padding: 18px;
                    border-radius: 8px;
                    margin: 20px 0;
                    color: #856404;
                    text-align: center;
                    font-weight: bold;
                }}
                .footer {{
                    background: #E2E8F0;
                    padding: 25px;
                    text-align: center;
                    color: #4A5568;
                    font-size: 13px;
                    border-top: 1px solid #CED9A7;
                }}
                .logo {{
                    font-size: 24px;
                    font-weight: bold;
                    margin-bottom: 10px;
                }}
                .step {{
                    background: #F8FAFC;
                    padding: 15px;
                    margin: 15px 0;
                    border-radius: 6px;
                    border-left: 3px solid #B4BF5E;
                }}
                .step-number {{
                    background: #728C14;
                    color: white;
                    width: 25px;
                    height: 25px;
                    border-radius: 50%;
                    display: inline-flex;
                    align-items: center;
                    justify-content: center;
                    margin-right: 10px;
                    font-size: 14px;
                    font-weight: bold;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🏌️ Club Guaymaral</h1>
                    <p>Sistema de Gestión de Inventario</p>
                </div>
                
                <div class="content">
                    <h2 style="color: #0D4014; margin-top: 0;">Recuperación de Contraseña</h2>
                    
                    <p>Hola,</p>
                    
                    <p>Has solicitado restablecer tu contraseña en el sistema de gestión de inventario del <strong>Club Guaymaral</strong>.</p>
                    
                    <div class="instructions">
                        <p><strong>Para completar el proceso, sigue estos pasos:</strong></p>
                        
                        <div class="step">
                            <span class="step-number">1</span>
                            <strong>Copia tu código de verificación:</strong>
                        </div>
                        
                        <div class="code-container">
                            <div class="code">{code}</div>
                        </div>
                        
                        <div class="step">
                            <span class="step-number">2</span>
                            <strong>Regresa a la aplicación</strong>
                        </div>
                        
                        <div class="step">
                            <span class="step-number">3</span>
                            <strong>Ingresa el código en el campo correspondiente</strong>
                        </div>
                    </div>
                    
                    <div class="warning">
                        ⚠️ <strong>IMPORTANTE:</strong> Este código expirará en 5 minutos
                    </div>
                    
                    <p style="text-align: center; color: #4A5568;">
                        <em>Si no reconoces esta solicitud, puedes ignorar este mensaje de forma segura.</em>
                    </p>
                </div>
                
                <div class="footer">
                    <div class="logo" style="color: #0D4014;">CLUB GUAYMARAL</div>
                    <p>© 2025 Club Guaymaral. Todos los derechos reservados.</p>
                    <p style="font-size: 12px; opacity: 0.8;">
                        Este es un mensaje automático, por favor no respondas a este correo.<br>
                        Sistema de Gestión de Inventario - Versión 1.0
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Versión de texto plano
        msg.body = f"""
        Recuperación de Contraseña - Club Guaymaral
        
        Hola!,
        
        Has solicitado restablecer tu contraseña en el sistema de gestión de inventario del Club Guaymaral.
        
        Tu código de verificación es: {code}
        
        ⚠️ IMPORTANTE: Este código expirará en 5 minutos
        
        Pasos a seguir:
        1. Copia tu código de verificación: {code}
        2. Regresa a la aplicación
        3. Ingresa el código en el campo correspondiente
        
        Si no reconoces esta solicitud, puedes ignorar este mensaje de forma segura.
        
        --
        © 2025 Club Guaymaral
        Sistema de Gestión de Inventario - Versión 1.0
        """
        
        try:
            current_app.extensions['mail'].send(msg)
            current_app.logger.info(f"✅ Correo de recuperación enviado exitosamente a: {email}")
            print(f"✅ Correo HTML enviado a: {email} - Código: {code}")
        except Exception as e:
            current_app.logger.error(f"❌ Error al enviar correo: {e}")
            print(f"❌ Error enviando correo: {e}")
            return jsonify({'error': 'Error al enviar el correo. Intenta de nuevo.'}), 500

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
        print(f"✅ Código verificado para: {email}")
        return jsonify({'message': 'Código verificado correctamente.'}), 200
    else:
        print(f"❌ Código inválido para: {email}")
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
        print(f"✅ Contraseña restablecida para: {email}")
        return jsonify({'message': 'Contraseña restablecida exitosamente.'}), 200
    else:
        print(f"❌ Error al restablecer contraseña para: {email}")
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