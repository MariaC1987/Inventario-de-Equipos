from flask_bcrypt import Bcrypt
from flask import Flask

app = Flask(__name__)
bcrypt = Bcrypt(app)

password_plana = "SISTEMAS2025*+" # <-- ¡la contraseña para que se hashe!
hashed_password = bcrypt.generate_password_hash(password_plana).decode('utf-8')

print(f"El hash de tu contraseña es: {hashed_password}")