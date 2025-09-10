# app.py

from flask import Flask
from flask_cors import CORS
from db.connection import close_db  # Función para cerrar la conexión a BD al terminar petición
from routers.API import api_blueprint  # Importar blueprint con todas las rutas del API


def create_app():
    """Función factory que crea y configura la aplicación Flask.
       Esto permite modularidad, múltiples instancias y mejor mantenimiento."""
    # Crear instancia principal de Flask
    app = Flask(__name__)

    # Configurar CORS para aceptar peticiones desde cualquier dominio
    CORS(app)

    # Registrar blueprint 'api' con prefijo '/api'
    # Todas las rutas definidas en el blueprint se prefijan con '/api'
    app.register_blueprint(api_blueprint, url_prefix='/api')

    # Registrar función para cerrar conexión a la base de datos al finalizar cada petición HTTP
    app.teardown_appcontext(close_db)

    # Aquí se pueden cargar configuraciones adicionales si fuera necesario
    # Por ejemplo: app.config.from_object('config.Configuracion')

    return app


if __name__ == '__main__':
    """Punto de entrada principal si se ejecuta este archivo directamente.
       Lanza el servidor Flask en modo debug, accesible en todas las interfaces de red,
       puerto 5000."""
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
