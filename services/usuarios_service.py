from models.usuario import Usuario

def get_user_by_username(username):
    """
    Busca un usuario en la base de datos por su nombre de usuario.
    """
    return Usuario.get_by_username(username)

def get_user_by_email(email):
    """
    Busca un usuario en la base de datos por su correo electrónico de recuperación.
    """
    return Usuario.get_by_email(email)

def update_user_password(user_id, hashed_password):
    """
    Actualiza la contraseña de un usuario por su ID.
    """
    return Usuario.update_password(user_id, hashed_password)