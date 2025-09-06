from flask import Flask, request, jsonify
from services.equipos_service import (completar_registro, listar_equipos_activos, detalle_equipo_por_serie,
mover_equipo, registrar_baja_equipo)

# Asegura que los módulos necesarios estén en el path
import sys
import os

# Asegura que el directorio padre esté en sys.path para importar módulos desde services y db
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Importa la función real de tu servicio
from services.equipos_service import completar_registro

app = Flask(__name__)



# Clase simple para representar un equipo y facilitar manejo de datos
class Equipo:
    def __init__(self, serie, tipo_equipo, marca, modelo, ubicacion):
        self.serie = serie
        self.tipo_equipo = tipo_equipo
        self.marca = marca
        self.modelo = modelo
        self.ubicacion = ubicacion

    def to_dict(self):
        return {
            "serie": self.serie,
            "tipo_equipo": self.tipo_equipo,
            "marca": self.marca,
            "modelo": self.modelo,
            "ubicacion": self.ubicacion,
        }



# Ruta para registro rápido de equipo con datos básicos
"""Recibe JSON con datos básicos del equipo para registro rápido.
    Valida campos obligatorios y retorna resultado."""

@app.route('/api/registrar-rapido', methods=['POST'])
def registrar_rapido():
    """Endpoint para el registro rápido de un equipo.
       Recibe los datos básicos y llama a la función en gestor_BD."""
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No se recibieron datos JSON"}), 400

        # Crea una instancia de la clase Equipo con los datos recibidos
        equipo = Equipo(
            serie=data.get('serie'),
            tipo_equipo=data.get('tipo_equipo'),
            marca=data.get('marca'),
            modelo=data.get('modelo'),
            ubicacion=data.get('ubicacion')
        )

        # Validación básica (garantiza que los campos esenciales no estén vacíos)
        if not all([equipo.serie, equipo.tipo_equipo, equipo.marca, equipo.modelo]):
            return jsonify({"error": "Faltan datos obligatorios para el registro rápido"}), 400

        # Aquí deberías llamar a tu función real de registro rápido si la tienes
        # registro_rapido(equipo.serie, equipo.tipo_equipo, equipo.marca, equipo.modelo, equipo.ubicacion)

        return jsonify({"mensaje": "Registro rápido exitoso", "datos": equipo.to_dict()}), 201
    except Exception as e:
        print(f"Error en /api/registrar-rapido: {e}", file=sys.stderr)
        return jsonify({"error": "Error interno del servidor"}), 500



# Ruta para registro completo de equipo usando procedimiento almacenado
"""Recibe JSON con tipo de equipo y datos detallados para registro completo mediante SP.
   Endpoint para el registro completo de un equipo, Recibe 'Tipo_Equipo' y datos detallados, llama a completar_registro."""

@app.route('/api/registrar-completo', methods=['POST'])
def registrar_completo():

    try:
        data = request.json
        if not data:
            return jsonify({"error": "No se recibieron datos JSON"}), 400

        # El 'tipo_equipo' es crucial para el enrutamiento
        tipo_equipo = data.get('Tipo_Equipo')
        if not tipo_equipo:
            return jsonify({"error": "El campo 'Tipo_Equipo' es obligatorio"}), 400

        # Supongamos que el frontend envíara los datos detallados en una lista ordenada
        datos_detallados = data.get('datos_detallados')
        if not datos_detallados or not isinstance(datos_detallados, list):
            return jsonify({"error": "Los datos detallados no se recibieron correctamente"}), 400

        # Aquí llamas a tu función real que ejecuta el procedimiento almacenado
        resultado = completar_registro(tipo_equipo, datos_detallados)

        # Puedes retornar el resultado que te devuelva tu función
        return jsonify(resultado), 201
    except Exception as e:
        print(f"Error en /api/registrar-completo: {e}", file=sys.stderr)
        return jsonify({"error": "Error interno del servidor"}), 500




# Ruta para listar todos los equipos activos
"""Retorna la lista de equipos activos desde base de datos."""

@app.route('/api/equipos', methods=['GET'])
def get_equipos():
    try:
        equipos = listar_equipos_activos()
        return jsonify({"equipos": equipos}), 200
    except Exception as e:
        return jsonify({"error": "Error al listar equipos activos"}), 500



# Ruta para obtener un equipo según su serie
"""Retorna detalles de un equipo dado su número de serie."""

@app.route('/api/equipos/<serie>', methods=['GET'])
def get_equipo(serie):
    try:
        equipo = detalle_equipo_por_serie(serie)
        if equipo:
            return jsonify({"equipo": equipo}), 200
        else:
            return jsonify({"error": "Equipo no encontrado"}), 404
    except Exception as e:
        return jsonify({"error": "Error al obtener detalles del equipo"}), 500



# Ruta para actualizar datos de un equipo (en este caso se usa mover ubicación y responsable)
"""Actualiza ubicación y responsable de un equipo especificado por serie."""

@app.route('/api/equipos/<serie>', methods=['PUT'])
def put_equipo(serie):
    try:
        data = request.json
        nueva_ubicacion = data.get("nueva_ubicacion")
        responsable = data.get("responsable")

        if not nueva_ubicacion or not responsable:
            return jsonify({"error": "Faltan datos para actualizar equipo"}), 400

        resultado = mover_equipo(serie, nueva_ubicacion, responsable)

        if "error" in resultado:
            return jsonify(resultado), 500
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({"error": "Error al actualizar equipo"}), 500



# Ruta para registrar baja de un equipo (en vez de eliminar físicamente)
"""Marca un equipo como dado de baja con fecha y posible equipo de reemplazo."""

@app.route('/api/equipos/<serie>', methods=['DELETE'])
def delete_equipo(serie):
    try:
        data = request.json
        fecha_baja = data.get("fecha_baja")
        equipo_reemplazo = data.get("equipo_reemplazo")  # puede ser None o vacío si no hay reemplazo

        if not fecha_baja:
            return jsonify({"error": "Se requiere fecha de baja"}), 400

        resultado = registrar_baja_equipo(serie, fecha_baja, equipo_reemplazo)

        if "error" in resultado:
            return jsonify(resultado), 500
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({"error": "Error al registrar baja del equipo"}), 500


# Ejecutar la aplicación Flask
if __name__ == '__main__':
    app.run(debug=True)