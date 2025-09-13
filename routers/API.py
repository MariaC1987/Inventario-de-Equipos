import os
from flask import Blueprint, request, jsonify, send_file, current_app
from io import BytesIO
from werkzeug.utils import secure_filename

# Importar servicios para equipos e impresión
from services.impresion_service import generar_pdf_asignacion_activos_tablas
from services.equipos_service import (
    completar_registro, listar_equipos_activos, detalle_equipo_por_serie,
    mover_equipo, registrar_baja_equipo, guardar_equipo, actualizar_equipo,
    buscar_equipos_por_responsable  # Nueva función importada
)

# Crear el blueprint 'api' para agrupar las rutas del API
api_blueprint = Blueprint('api', __name__)

# Carpeta para guardar imágenes subidas
UPLOAD_FOLDER = os.path.join('static', 'images')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# Endpoint para subir imágenes
@api_blueprint.route('/upload-image', methods=['POST'])
def upload_image():
    if 'file' not in request.files:
        return jsonify({"error": "No se encontró el archivo en la solicitud"}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({"error": "No se seleccionó ningún archivo"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Extensión de archivo no permitida"}), 400

    filename = secure_filename(file.filename)
    upload_folder = os.path.join(current_app.root_path, UPLOAD_FOLDER)
    os.makedirs(upload_folder, exist_ok=True)

    file_path = os.path.join(upload_folder, filename)
    file.save(file_path)

    url_relativa = f'/{UPLOAD_FOLDER}/{filename}'
    return jsonify({"message": "Archivo cargado exitosamente", "url": url_relativa}), 201


# Endpoint para generar PDF
@api_blueprint.route('/imprimir-acta', methods=['POST'])
def imprimir_acta():
    try:
        datos = request.json

        datos_responsable = datos.get('datos_responsable', {})
        datos_entrega = datos.get('datos_entrega', {})
        lista_activos = datos.get('lista_activos', [])
        observaciones = datos.get('observaciones', '')

        pdf_bytes = generar_pdf_asignacion_activos_tablas(
            datos_responsable, datos_entrega, lista_activos, observaciones
        )

        return send_file(
            BytesIO(pdf_bytes),
            mimetype='application/pdf',
            as_attachment=True,
            download_name='asignacion_activos.pdf'
        )
    except Exception as e:
        current_app.logger.error(f"Error generando PDF: {str(e)}")
        return jsonify({"error": f"Error generando PDF: {str(e)}"}), 500


# Clase para modelo Equipo
class Equipo:
    def __init__(self, serie, tipo_equipo, marca, modelo, ubicacion, foto_url=None):
        self.serie = serie
        self.tipo_equipo = tipo_equipo
        self.marca = marca
        self.modelo = modelo
        self.ubicacion = ubicacion
        self.foto_url = foto_url

    def to_dict(self):
        return {
            "serie": self.serie,
            "tipo_equipo": self.tipo_equipo,
            "marca": self.marca,
            "modelo": self.modelo,
            "ubicacion": self.ubicacion,
            "foto_url": self.foto_url
        }


# Endpoints para manejo de equipos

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
            ubicacion=data.get('ubicacion'),
            foto_url=data.get('foto_url')
        )

        if not all([equipo.serie, equipo.tipo_equipo, equipo.marca, equipo.modelo]):
            return jsonify({"error": "Faltan datos obligatorios para el registro rápido"}), 400

        resultado = guardar_equipo(equipo)

        if "error" in resultado:
            return jsonify(resultado), 500

        return jsonify({"mensaje": "Registro rápido exitoso", "datos": resultado}), 201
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
        foto_url = data.get("foto_url")

        if not nueva_ubicacion or not responsable:
            return jsonify({"error": "Faltan datos para actualizar equipo"}), 400

        resultado = actualizar_equipo(serie, nueva_ubicacion, responsable, foto_url)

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


# Nuevo endpoint para buscar equipos por responsable
@api_blueprint.route('/equipos/responsable', methods=['GET'])
def get_equipos_por_responsable():
    responsable = request.args.get('responsable')
    if not responsable:
        return jsonify({"error": "Falta parámetro responsable"}), 400
    try:
        equipos = buscar_equipos_por_responsable(responsable)
        return jsonify({"equipos": equipos}), 200
    except Exception as e:
        print(f"Error en /api/equipos/responsable: {e}")
        return jsonify({"error": "Error al buscar equipos por responsable"}), 500

#-----------------------------------------------------------------------------------------------------------------------