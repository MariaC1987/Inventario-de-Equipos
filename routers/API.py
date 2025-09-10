from flask import Blueprint, request, jsonify, send_file
from io import BytesIO

# Importar servicios para equipos e impresión
from services.impresion_service import generar_pdf_acta
from services.equipos_service import (
    completar_registro, listar_equipos_activos, detalle_equipo_por_serie,
    mover_equipo, registrar_baja_equipo
)

# Crear el blueprint 'api' para agrupar las rutas del API
api_blueprint = Blueprint('api', __name__)

# ----------------------
# Endpoint para generar PDF
# ----------------------
@api_blueprint.route('/imprimir-acta', methods=['POST'])
def imprimir_acta():
    try:
        datos = request.json  # Datos JSON con equipos y datos generales
        equipos = datos.get('equipos', [])
        datos_generales = datos.get('datos_generales', {})

        # Generar PDF (bytes)
        pdf_bytes = generar_pdf_acta(equipos, datos_generales)

        # Retornar archivo PDF para mostrar o descarga
        return send_file(
            BytesIO(pdf_bytes),
            mimetype='application/pdf',
            as_attachment=False,  # Cambiar a True para forzar descarga
            download_name='acta_entrega.pdf'
        )
    except Exception as e:
        return jsonify({"error": f"Error generando PDF: {str(e)}"}), 500


# ----------------------
# Clase para modelo Equipo
# ----------------------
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

# ----------------------
# Endpoints para manejo de equipos
# ----------------------

@api_blueprint.route('/registrar-rapido', methods=['POST'])
def registrar_rapido():
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No se recibieron datos JSON"}), 400

        equipo = Equipo(
            serie=data.get('serie'),
            tipo_equipo=data.get('tipo_equipo'),
            marca=data.get('marca'),
            modelo=data.get('modelo'),
            ubicacion=data.get('ubicacion')
        )

        if not all([equipo.serie, equipo.tipo_equipo, equipo.marca, equipo.modelo]):
            return jsonify({"error": "Faltan datos obligatorios para el registro rápido"}), 400

        # Aquí iría llamada a servicio para guardar equipo en base de datos
        return jsonify({"mensaje": "Registro rápido exitoso", "datos": equipo.to_dict()}), 201
    except Exception as e:
        print(f"Error en /api/registrar-rapido: {e}")
        return jsonify({"error": "Error interno del servidor"}), 500


@api_blueprint.route('/registrar-completo', methods=['POST'])
def registrar_completo():
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No se recibieron datos JSON"}), 400

        tipo_equipo = data.get('Tipo_Equipo')
        if not tipo_equipo:
            return jsonify({"error": "El campo 'Tipo_Equipo' es obligatorio"}), 400

        datos_detallados = data.get('datos_detallados')
        if not datos_detallados or not isinstance(datos_detallados, list):
            return jsonify({"error": "Los datos detallados no se recibieron correctamente"}), 400

        resultado = completar_registro(tipo_equipo, datos_detallados)
        return jsonify(resultado), 201
    except Exception as e:
        print(f"Error en /api/registrar-completo: {e}")
        return jsonify({"error": "Error interno del servidor"}), 500


@api_blueprint.route('/equipos', methods=['GET'])
def get_equipos():
    try:
        equipos = listar_equipos_activos()
        return jsonify({"equipos": equipos}), 200
    except Exception as e:
        print(f"Error en /api/equipos: {e}")
        return jsonify({"error": "Error al listar equipos activos"}), 500


@api_blueprint.route('/equipos/<serie>', methods=['GET'])
def get_equipo(serie):
    try:
        equipo = detalle_equipo_por_serie(serie)
        if equipo:
            return jsonify({"equipo": equipo}), 200
        else:
            return jsonify({"error": "Equipo no encontrado"}), 404
    except Exception as e:
        print(f"Error en /api/equipos/<serie>: {e}")
        return jsonify({"error": "Error al obtener detalles del equipo"}), 500


@api_blueprint.route('/equipos/<serie>', methods=['PUT'])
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
        print(f"Error en /api/equipos PUT: {e}")
        return jsonify({"error": "Error al actualizar equipo"}), 500


@api_blueprint.route('/equipos/<serie>', methods=['DELETE'])
def delete_equipo(serie):
    try:
        data = request.json
        fecha_baja = data.get("fecha_baja")
        equipo_reemplazo = data.get("equipo_reemplazo")

        if not fecha_baja:
            return jsonify({"error": "Se requiere fecha de baja"}), 400

        resultado = registrar_baja_equipo(serie, fecha_baja, equipo_reemplazo)

        if "error" in resultado:
            return jsonify(resultado), 500
        return jsonify(resultado), 200
    except Exception as e:
        print(f"Error en /api/equipos DELETE: {e}")
        return jsonify({"error": "Error al registrar baja del equipo"}), 500

#-----------------------------------------------------------------------------------------------------------------------