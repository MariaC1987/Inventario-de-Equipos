import os
from flask import Blueprint, request, jsonify, send_file, current_app
from io import BytesIO
from werkzeug.utils import secure_filename
from flask_jwt_extended import jwt_required, get_jwt_identity

# Importar servicios para equipos e impresión
from services.impresion_service import generar_pdf_asignacion_activos_tablas
from services.equipos_service import (
    completar_registro, listar_equipos_activos, detalle_equipo_por_serie,
    mover_equipo, registrar_baja_equipo, guardar_equipo, actualizar_equipo,
    buscar_equipos_por_responsable
)

# Definición del blueprint para agrupar rutas de la API
api_blueprint = Blueprint('api', __name__)

# Carpeta y extensiones permitidas para subida de imágenes
UPLOAD_FOLDER = os.path.join('static', 'images')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    """Valida que un archivo tenga extensión permitida para subir."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Endpoint para subir imágenes
@api_blueprint.route('/upload-image', methods=['POST'])
@jwt_required()
def upload_image():
    """Endpoint para subir una imagen. Requiere token JWT válido.
    Valida archivo, guarda en carpeta estática y devuelve URL relativa."""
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
@jwt_required()
def imprimir_acta():
    """
    Endpoint para generar PDF de acta de asignación.
    Recibe datos JSON con responsable, entrega, activos y observaciones.
    Devuelve PDF para descarga.
    """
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
        current_app.logger.error(f"Error inesperado en /api/imprimir-acta: {str(e)}")
        raise e

# Clase para modelo Equipo
class Equipo:
    """
    Modelo simple para representar un equipo y sus atributos.
    """
    def __init__(self, serie, tipo_equipo, marca, modelo, ubicacion, foto_url=None):
        self.serie = serie
        self.tipo_equipo = tipo_equipo
        self.marca = marca
        self.modelo = modelo
        self.ubicacion = ubicacion
        self.foto_url = foto_url

    def to_dict(self):
        """Convierte la instancia a diccionario para JSON."""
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
@jwt_required()
def registrar_rapido():
    """
    Registra un equipo con datos mínimos obligatorios.
    Recibe JSON con datos del equipo, valida y llama servicio para guardar.
    """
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

        # Valida que estén los campos mínimos
        if not all([equipo.serie, equipo.tipo_equipo, equipo.marca, equipo.modelo]):
            return jsonify({"error": "Faltan datos obligatorios para el registro rápido"}), 400

        resultado = guardar_equipo(equipo)

        if "error" in resultado:
            return jsonify(resultado), 500

        return jsonify({"mensaje": "Registro rápido exitoso", "datos": resultado}), 201

    except Exception as e:
        current_app.logger.error(f"Error inesperado en /api/registrar-rapido: {str(e)}")
        raise e

@api_blueprint.route('/registrar-completo', methods=['POST'])
@jwt_required()
def registrar_completo():
    """
    Registra un equipo con datos detallados.
    Valida tipo de equipo y estructura de datos recibidos.
    """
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
        current_app.logger.error(f"Error en /api/registrar-completo: {str(e)}")
        return jsonify({"error": "Error interno del servidor"}), 500

@api_blueprint.route('/equipos', methods=['GET'])
@jwt_required()
def get_equipos():
    """
    Devuelve la lista de equipos activos.
    """
    try:
        equipos = listar_equipos_activos()
        return jsonify({"equipos": equipos}), 200
    except Exception as e:
        current_app.logger.error(f"Error inesperado en /api/equipos: {str(e)}")
        raise e

@api_blueprint.route('/equipos/responsable', methods=['GET'])
@jwt_required()
def get_equipos_por_responsable():
    """
    Busca equipos asociado a un responsable pasado como parámetro `responsable`.
    """
    responsable = request.args.get('responsable')
    if not responsable:
        return jsonify({"error": "Falta parámetro responsable"}), 400
    try:
        equipos = buscar_equipos_por_responsable(responsable)
        return jsonify({"equipos": equipos}), 200
    except Exception as e:
        current_app.logger.error(f"Error inesperado en /api/equipos/responsable: {str(e)}")
        raise e

@api_blueprint.route('/equipos/<serie>', methods=['PUT'])
@jwt_required()
def put_equipo(serie):
    """
    Actualiza información de un equipo específico identificado por su serie.
    Espera datos JSON con nueva ubicación, responsable y foto_url.
    """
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
        current_app.logger.error(f"Error inesperado en /api/equipos PUT: {str(e)}")
        raise e

@api_blueprint.route('/equipos/<serie>', methods=['DELETE'])
@jwt_required()
def delete_equipo(serie):
    """
    Registra la baja de un equipo.
    Espera JSON con fecha_baja y opcional equipo_reemplazo.
    """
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
        current_app.logger.error(f"Error en /api/equipos DELETE: {str(e)}")
        return jsonify({"error": "Error al registrar baja del equipo"}), 500
#-----------------------------------------------------------------------------------------------------------------------