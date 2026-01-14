from flask import Flask, jsonify, request, current_app, send_from_directory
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

    # ✅ CONFIGURACIÓN CORS MEJORADA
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
    
    # ✅ CONFIGURACIÓN CRÍTICA: CARPETA DE SUBIDAS
    # Configurar la carpeta de uploads (IMPORTANTE: usa ruta absoluta)
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    
    # Crear carpeta si no existe
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    
    app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
    print(f"📁 Carpeta de uploads configurada: {UPLOAD_FOLDER}")

    # Inicializa las extensiones
    JWTManager(app)
    
    # Inicializa Mail con la aplicación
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

    # ✅ RUTAS DE SERVICIO DE ARCHIVOS ESTÁTICOS (SOLUCIÓN 4)
    # Esta es la parte más importante para que las imágenes se muestren
    
    # Ruta 1: Servir archivos de uploads desde /uploads/<filename>
    @app.route('/uploads/<path:filename>')
    def serve_uploaded_file(filename):
        """Sirve archivos subidos desde la carpeta static/uploads"""
        try:
            # Verificar que el archivo existe
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            if not os.path.exists(file_path):
                print(f"❌ Archivo no encontrado: {filename}")
                return jsonify({"error": "Archivo no encontrado"}), 404
            
            print(f"✅ Sirviendo archivo: {filename}")
            return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
        except Exception as e:
            print(f"❌ Error sirviendo archivo {filename}: {str(e)}")
            return jsonify({"error": f"Error al servir archivo: {str(e)}"}), 500
    
    # Ruta 2: Listar archivos en uploads (para diagnóstico)
    @app.route('/api/uploads/list', methods=['GET'])
    def list_uploaded_files():
        """Lista todos los archivos en la carpeta de uploads (diagnóstico)"""
        try:
            files = os.listdir(app.config['UPLOAD_FOLDER'])
            return jsonify({
                "success": True,
                "folder": app.config['UPLOAD_FOLDER'],
                "files": files,
                "count": len(files)
            })
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    # ✅ RUTAS DE PRUEBA PARA DIAGNÓSTICO
    @app.route('/health', methods=['GET'])
    def health_check():
        return jsonify({
            "status": "ok", 
            "message": "Backend funcionando",
            "uploads_folder": app.config['UPLOAD_FOLDER'],
            "uploads_exists": os.path.exists(app.config['UPLOAD_FOLDER'])
        })

    @app.route('/api/test', methods=['GET'])
    def test_api():
        return jsonify({"message": "API funcionando correctamente"})
    
    # ✅ RUTA ESPECIAL: Verificar configuración de imágenes
    @app.route('/api/debug/images', methods=['GET'])
    def debug_images():
        """Diagnóstico de configuración de imágenes"""
        return jsonify({
            "upload_folder": app.config['UPLOAD_FOLDER'],
            "folder_exists": os.path.exists(app.config['UPLOAD_FOLDER']),
            "folder_writable": os.access(app.config['UPLOAD_FOLDER'], os.W_OK),
            "example_url": "http://localhost:5000/uploads/nombre_archivo.jpg",
            "routes_configured": True
        })

    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        init_db()
    
    print("\n" + "="*60)
    print("🚀 Backend iniciado en http://localhost:5000")
    print("🔗 Frontend debería conectarse desde http://localhost:5173")
    print("📁 Carpeta de uploads:", app.config['UPLOAD_FOLDER'])
    print("📸 Ruta de imágenes: http://localhost:5000/uploads/<nombre_archivo>")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)