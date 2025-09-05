from flask import Flask, request, jsonify
from services.equipos_service import completar_registro

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


# Importa la función real de tu servicio
from services.equipos_service import completar_registro

app = Flask(__name__)

# A simple class to mirror our Equipo table for clean data handling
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

@app.route('/api/registrar-rapido', methods=['POST'])
def registrar_rapido():
    """
    Endpoint para el registro rápido de un equipo.
    Recibe los datos básicos y llama a la función en gestor_BD.
    """
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No se recibieron datos JSON"}), 400

        # Create an instance of the Equipo class with the received data
        equipo = Equipo(
            serie=data.get('serie'),
            tipo_equipo=data.get('tipo_equipo'),
            marca=data.get('marca'),
            modelo=data.get('modelo'),
            ubicacion=data.get('ubicacion')
        )

        # Basic validation (ensures essential fields are not empty)
        if not all([equipo.serie, equipo.tipo_equipo, equipo.marca, equipo.modelo]):
            return jsonify({"error": "Faltan datos obligatorios para el registro rápido"}), 400

        # Aquí deberías llamar a tu función real de registro rápido si la tienes
        # registro_rapido(equipo.serie, equipo.tipo_equipo, equipo.marca, equipo.modelo, equipo.ubicacion)

        return jsonify({"mensaje": "Registro rápido exitoso", "datos": equipo.to_dict()}), 201
    except Exception as e:
        print(f"Error en /api/registrar-rapido: {e}", file=sys.stderr)
        return jsonify({"error": "Error interno del servidor"}), 500

@app.route('/api/registrar-completo', methods=['POST'])
def registrar_completo():
    """
    Endpoint para el registro completo de un equipo en un solo paso.
    """
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No se recibieron datos JSON"}), 400

        # The 'tipo_equipo' is crucial for routing
        tipo_equipo = data.get('Tipo_Equipo')
        if not tipo_equipo:
            return jsonify({"error": "El campo 'Tipo_Equipo' es obligatorio"}), 400

        # We assume the frontend sends the detailed data in an ordered list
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

if __name__ == '__main__':
    app.run(debug=True)

