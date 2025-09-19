from flask_bcrypt import Bcrypt
from flask import Flask

# Crea una instancia de la aplicación Flask
app = Flask(__name__)
# Inicializa Bcrypt con tu aplicación Flask
bcrypt = Bcrypt(app)

def hash_password(password):
    """Hashea la contraseña para guardarla de forma segura."""
    return bcrypt.generate_password_hash(password).decode('utf-8')

def check_password(password_hash, password):
    """Verifica si una contraseña coincide con su hash."""
    return bcrypt.check_password_hash(password_hash, password)