from flask import Flask, jsonify, request, current_app
from flask_cors import CORS
from db.connection import close_db, init_db
from routers.API import api_blueprint
from routers.auth_routes import auth_bp
from flask_jwt_extended import JWTManager
from flask_mail import Mail
import os
from dotenv import load_dotenv

# Carga las variables de entorno del archivo .env
load_dotenv()

# Crea la instancia de Mail a nivel global
mail = Mail()

def handle_global_error(error):
    """Manejador global para errores no capturados en endpoints."""
    current_app.logger.error(f"Error global no manejado: {str(error)}")
    response = {
        "error": "Error interno del servidor",
        "detalle": str(error),
        "tipo": type(error).__name__
    }
    return jsonify(response), 500

def log_request_info():
    """Middleware que se ejecuta antes de cada solicitud."""
    current_app.logger.info(f"Petición: {request.method} {request.path} - IP: {request.remote_addr}")

def log_response_info(response):
    """Middleware que se ejecuta después de cada respuesta."""
    current_app.logger.info(f"Respuesta: {response.status}")
    return response

def create_app():
    """Factory para crear y configurar la app Flask."""
    app = Flask(__name__)

    # ✅ CONFIGURACIÓN CORS MEJORADA - ESTO ES LO MÁS IMPORTANTE
    CORS(app, 
         origins=["http://localhost:5173", "http://127.0.0.1:5173"],
         methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
         allow_headers=["Content-Type", "Authorization"],
         supports_credentials=True)

    # DEBUG: Verificar configuración
    print("=== CONFIGURACIÓN CARGADA ===")
    print(f"MAIL_SERVER: {os.environ.get('MAIL_SERVER')}")
    print(f"MAIL_USERNAME: {os.environ.get('MAIL_USERNAME')}")
    print("=============================")

    # Configuración de los tokens JWT
    app.config["JWT_SECRET_KEY"] = os.environ.get('JWT_SECRET_KEY', 'una_clave_jwt_muy_segura_por_defecto')
    
    # Configuración de Flask-Mail para el envío de correos
    app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'True').lower() in ['true', '1', 't']
    app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_USERNAME')

    # Inicializa las extensiones
    JWTManager(app)
    
    # Inicializa Mail con la aplicación (FORMA CORRECTA)
    mail.init_app(app)

    # Registro de los blueprints de rutas
    app.register_blueprint(api_blueprint, url_prefix='/api')
    app.register_blueprint(auth_bp, url_prefix='/api/auth')

    # Cierra conexión a BD tras cada petición
    app.teardown_appcontext(close_db)

    # Manejo global para errores no controlados
    app.register_error_handler(Exception, handle_global_error)

    # Middleware para logging de peticiones y respuestas
    app.before_request(log_request_info)
    app.after_request(log_response_info)

    # ✅ AGREGAR RUTAS DE PRUEBA PARA DIAGNÓSTICO
    @app.route('/health', methods=['GET'])
    def health_check():
        return jsonify({"status": "ok", "message": "Backend funcionando"})

    @app.route('/api/test', methods=['GET'])
    def test_api():
        return jsonify({"message": "API funcionando correctamente"})

    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        init_db()
    print("🚀 Backend iniciado en http://localhost:5000")
    print("🔗 Frontend debería conectarse desde http://localhost:5173")
    app.run(host='0.0.0.0', port=5000, debug=True)