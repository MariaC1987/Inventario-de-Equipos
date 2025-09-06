from flask import Flask
from flask_cors import CORS

# Importa el archivo con tus rutas para que se añadan a la app
import routers.API

app = Flask(__name__)

# Configura CORS para permitir peticiones desde cualquier dominio
CORS(app)

if __name__ == '__main__':
    # Ejecuta el servidor Flask en modo desarrollo, puerto 5000
    app.run(host='0.0.0.0', port=5000, debug=True)
