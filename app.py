from flask import Flask, request, jsonify
from services.equipos_service import registro_rapido

app = Flask(__name__)

@app.route('/equipos/registro_rapido', methods=['POST'])
def api_registro_rapido():
    data = request.get_json()
    success = registro_rapido(data['serie'], data['tipo_equipo'], data['marca'], data['modelo'], data['ubicacion'])
    if success:
        return jsonify({"message": "Registro rápido exitoso"}), 201
    else:
        return jsonify({"error": "Error al insertar equipo"}), 400

if __name__ == '__main__':
    app.run(debug=True)
