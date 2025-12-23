import os
import uuid
import traceback                            # <-- agregado
from flask import Blueprint, request, jsonify, send_file, current_app
from io import BytesIO
from werkzeug.utils import secure_filename
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

# Importar servicios para equipos e impresión
from services.impresion_service import generar_pdf_asignacion_activos_tablas
from services.equipos_service import (
    listar_equipos_activos,
    buscar_equipos_por_responsable,
    detalle_equipo_por_serie,
    guardar_equipo,
    completar_registro,
    actualizar_equipo,
    registrar_baja_equipo,
    
  
 
    
    # Estas funciones NO las importes porque NO existen
    # sincronizar_radios_faltantes,      # ← NO EXISTE
    # verificar_integridad_radios,       # ← NO EXISTE
)

api_blueprint = Blueprint('api', __name__)

# Configuración para uploads
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ====================================================================
# ENDPOINTS DE AUTENTICACIÓN Y ARCHIVOS (MANTENER ESTOS)
# ====================================================================

@api_blueprint.route('/upload-image', methods=['POST'])
# @jwt_required()  # ✅ TEMPORALMENTE SIN JWT - igual que /imprimir-acta
def upload_image():
    """Endpoint para subir una imagen. TEMPORALMENTE SIN JWT para pruebas."""
    try:
        print("📤 Recibiendo solicitud de subida de imagen...")
        
        if 'file' not in request.files:
            print("❌ No se encontró el archivo en la solicitud")
            return jsonify({"error": "No se encontró el archivo en la solicitud"}), 400

        file = request.files['file']

        if file.filename == '':
            print("❌ No se seleccionó ningún archivo")
            return jsonify({"error": "No se seleccionó ningún archivo"}), 400

        if not allowed_file(file.filename):
            print(f"❌ Extensión no permitida: {file.filename}")
            return jsonify({"error": "Extensión de archivo no permitida"}), 400

        filename = secure_filename(file.filename)
        upload_folder = os.path.join(current_app.root_path, UPLOAD_FOLDER)
        os.makedirs(upload_folder, exist_ok=True)

        # ✅ GENERAR NOMBRE ÚNICO para evitar colisiones
        import uuid
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        file_path = os.path.join(upload_folder, unique_filename)
        
        file.save(file_path)
        print(f"✅ Archivo guardado: {file_path}")

        url_relativa = f'/{UPLOAD_FOLDER}/{unique_filename}'
        print(f"🌐 URL generada: {url_relativa}")
        
        return jsonify({
            "message": "Archivo cargado exitosamente", 
            "url": url_relativa,
            "filename": unique_filename,
            "image_url": url_relativa  # ✅ Por compatibilidad con el frontend
        }), 201
        
    except Exception as e:
        print(f"❌ Error en upload-image: {str(e)}")
        return jsonify({"error": f"Error interno del servidor: {str(e)}"}), 500

# ====================================================================
# Endpoint para generar PDF - VERSIÓN MEJORADA CON BASE64
@api_blueprint.route('/imprimir-acta', methods=['POST'])
def imprimir_acta():
    """
    Endpoint para generar PDF de acta de asignación.
    Ahora soporta imágenes en base64.
    """
    try:
        datos = request.json
        print("📥 DATOS RECIBIDOS EN /imprimir-acta:")
        print(f"   - datos_responsable: {datos.get('datos_responsable', {})}")
        print(f"   - datos_entrega: {datos.get('datos_entrega', {})}")
        print(f"   - lista_activos: {len(datos.get('lista_activos', []))} elementos")
        print(f"   - observaciones: {datos.get('observaciones', '')}")
        print(f"   - usar_base64: {datos.get('usar_base64', False)}")

        # ✅ VALIDAR DATOS OBLIGATORIOS
        if not datos:
            return jsonify({"error": "No se recibieron datos JSON"}), 422
            
        datos_responsable = datos.get('datos_responsable', {})
        datos_entrega = datos.get('datos_entrega', {})
        lista_activos = datos.get('lista_activos', [])
        observaciones = datos.get('observaciones', '')
        usar_base64 = datos.get('usar_base64', False)

        # ✅ DEBUG MEJORADO - VERIFICAR BASE64
        print("🔍 IMÁGENES RECIBIDAS EN BACKEND (BASE64):")
        equipos_con_base64 = 0
        equipos_con_url = 0
        
        for i, activo in enumerate(lista_activos):
            foto_base64 = activo.get('foto_base64')
            foto_url = activo.get('foto_url')
            
            tiene_base64 = bool(foto_base64)
            tiene_url = bool(foto_url)
            
            if tiene_base64:
                equipos_con_base64 += 1
                print(f"   ✅ Activo {i+1}: {activo.get('placa')} | BASE64 | Longitud: {len(foto_base64)}")
            elif tiene_url:
                equipos_con_url += 1
                if foto_url.startswith('http'):
                    tipo_imagen = "URL ABSOLUTA"
                elif foto_url.startswith('/'):
                    tipo_imagen = "URL RELATIVA" 
                elif foto_url.startswith('blob:'):
                    tipo_imagen = "BLOB"
                else:
                    tipo_imagen = "OTRO TIPO"
                print(f"   🔄 Activo {i+1}: {activo.get('placa')} | {tipo_imagen} | {foto_url}")
            else:
                print(f"   ❌ Activo {i+1}: {activo.get('placa')} | SIN IMAGEN")

        print(f"📊 RESUMEN: {equipos_con_base64} con base64, {equipos_con_url} con URL, {len(lista_activos)} total")

        # ✅ VALIDAR ESTRUCTURA MÍNIMA
        if not isinstance(datos_responsable, dict):
            return jsonify({"error": "datos_responsable debe ser un objeto"}), 422
            
        if not isinstance(datos_entrega, dict):
            return jsonify({"error": "datos_entrega debe ser un objeto"}), 422
            
        if not isinstance(lista_activos, list):
            return jsonify({"error": "lista_activos debe ser un array"}), 422

        if len(lista_activos) == 0:
            return jsonify({"error": "lista_activos no puede estar vacío"}), 422

        # ✅ VALIDAR PRIMER ELEMENTO DE lista_activos
        if lista_activos and len(lista_activos) > 0:
            primer_activo = lista_activos[0]
            print(f"   - Primer activo: {primer_activo}")
            
            # Verificar campos obligatorios en activos
            campos_requeridos = ['placa', 'descripcion', 'marca', 'modelo', 'serie']
            for campo in campos_requeridos:
                if campo not in primer_activo:
                    return jsonify({"error": f"Falta campo obligatorio en activos: {campo}"}), 422

        print("✅ Datos validados correctamente, generando PDF...")

        # ✅ LLAMAR A LA FUNCIÓN QUE SOPORTA BASE64
        pdf_bytes = generar_pdf_asignacion_activos_tablas(
            datos_responsable, datos_entrega, lista_activos, observaciones
        )

        print("✅ PDF generado exitosamente")

        return send_file(
            BytesIO(pdf_bytes),
            mimetype='application/pdf',
            as_attachment=True,
            download_name='asignacion_activos.pdf'
        )
        
    except Exception as e:
        print(f"❌ ERROR en /imprimir-acta: {str(e)}")
        print(f"🔍 Traceback: {traceback.format_exc()}")
        current_app.logger.error(f"Error inesperado en /api/imprimir-acta: {str(e)}")
        return jsonify({"error": f"Error al generar PDF: {str(e)}"}), 500


# ====================================================================
# CLASE EQUIPO (MANTENER)
# ====================================================================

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

# ====================================================================
# ENDPOINTS DE EQUIPOS PRINCIPALES (MANTENER ESTOS)
# ====================================================================

@api_blueprint.route('/registrar-rapido', methods=['POST'])
#@jwt_required()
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
#@jwt_required()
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
# Si tu endpoint debe ser público, quitar @jwt_required; si no, descomenta siguiente línea:
# @jwt_required()
def get_equipos():
    try:
        equipos = listar_equipos_activos()
        current_app.logger.info(f"[API] /equipos -> {len(equipos)} registros")
        # Responder en formato flexible: lista directa
        return jsonify(equipos), 200
    except Exception as e:
        current_app.logger.error(f"Error en /equipos: {e}")
        return jsonify({"error": "Error al obtener equipos"}), 500

@api_blueprint.route('/equipos/responsable', methods=['GET'])
# @jwt_required()
def get_equipos_por_responsable():
    responsable = request.args.get('responsable') or request.args.get('nombre')
    if not responsable:
        return jsonify({"error": "Falta parámetro 'responsable'"}), 400
    try:
        resultados = buscar_equipos_por_responsable(responsable)
        current_app.logger.info(f"[API] /equipos/responsable?responsable={responsable} -> {len(resultados)}")
        return jsonify(resultados), 200
    except Exception as e:
        current_app.logger.error(f"Error en /equipos/responsable: {e}")
        return jsonify({"error": "Error al buscar por responsable"}), 500

@api_blueprint.route('/equipos/<serie>', methods=['GET'])
# @jwt_required()
def get_equipo_por_serie(serie):
    try:
        detalle = detalle_equipo_por_serie(serie)
        if not detalle:
            return jsonify({"error": "Equipo no encontrado"}), 404
        return jsonify(detalle), 200
    except Exception as e:
        current_app.logger.error(f"Error en /equipos/{serie}: {e}")
        return jsonify({"error": "Error al obtener detalle de equipo"}), 500

@api_blueprint.route('/equipos/<serie>', methods=['PUT'])
#@jwt_required()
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
#@jwt_required()
def delete_equipo(serie):
    """
    Registra la baja de un equipo.
    SOLO para usuarios con rol 'Desarrolladora'
    """
    try:
        # ✅ VERIFICAR ROL DE DESARROLLADORA
        current_user_id = get_jwt_identity()
        
        # Usar la función existente de usuarios_service
        from services.usuarios_service import get_user_by_id
        usuario = get_user_by_id(current_user_id)
        
        # Verificar si el usuario existe y tiene el rol correcto
        if not usuario or getattr(usuario, 'rol', None) != 'Desarrolladora':
            return jsonify({
                'error': 'No tienes permisos para eliminar equipos. Solo la Desarrolladora puede realizar esta acción.'
            }), 403
        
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
        current_app.logger.error(f"Error en /api/equipos DELETE: {e}")
        return jsonify({"error": "Error al registrar baja del equipo"}), 500
    

    
# ====================================================================
# ENDPOINTS PARA VERIFICAR ROL 
# ====================================================================
from services.usuarios_service import get_user_by_id

def verificar_rol_desarrollador(user_id):
    """
    Verifica si el usuario tiene rol de Desarrolladora
    """
    try:
        usuario = get_user_by_id(user_id)
        if usuario and usuario.rol == 'Desarrolladora':
            return True
        return False
    except Exception as e:
        current_app.logger.error(f"Error verificando rol: {e}")
        return False


# ====================================================================
# ENDPOINTS NUEVOS PARA EQUIPOS PENDIENTES (CORREGIDOS CON NOMBRES EXACTOS DE TABLAS)
# ====================================================================

@api_blueprint.route('/equipos-pendientes/estadisticas', methods=['GET'])
#@jwt_required()  # ← COMENTADO TEMPORALMENTE PARA PRUEBAS
def obtener_estadisticas_pendientes():
    """
    Devuelve estadísticas REALES de equipos pendientes basadas en observaciones en tablas hijas.
    Usa los nombres exactos de las tablas de tu base de datos.
    """
    try:
        from db.connection import get_connection
        
        conn = get_connection()
        if not conn:
            return jsonify({"error": "No se pudo conectar a la base de datos"}), 500
            
        cursor = conn.cursor(dictionary=True)
        
        # 1. CONTAR EQUIPOS CON OBSERVACIONES (PENDIENTES REALES)
        cursor.execute("""
            SELECT COUNT(DISTINCT e.Serie) as total_pendientes
            FROM Equipos e
            LEFT JOIN Radios r ON e.Serie = r.Serie
            LEFT JOIN PC p ON e.Serie = p.Serie
            LEFT JOIN Tablets t ON e.Serie = t.Serie
            LEFT JOIN Monitor m ON e.Serie = m.Serie
            LEFT JOIN Impresoras i ON e.Serie = i.Serie
            LEFT JOIN Lector_Codigos l ON e.Serie = l.Serie
            LEFT JOIN Ups u ON e.Serie = u.Serie
            LEFT JOIN Telefonos tel ON e.Serie = tel.Serie
            LEFT JOIN Camaras c ON e.Serie = c.Serie
            LEFT JOIN NV_DVR nv ON e.Serie = nv.Serie
            LEFT JOIN HUB h ON e.Serie = h.Serie
            LEFT JOIN Raicecom rc ON e.Serie = rc.Serie
            LEFT JOIN ROUTER_INTERNET ri ON e.Serie = ri.Serie
            LEFT JOIN Switch s ON e.Serie = s.Serie
            LEFT JOIN Decodificadores d ON e.Serie = d.Serie
            LEFT JOIN Varios v ON e.Serie = v.Serie
            LEFT JOIN Radios_Seguridad rs ON e.Serie = rs.Serie
            WHERE e.Estado = 'ACTIVO'
            AND (
                (r.Observaciones IS NOT NULL AND r.Observaciones != '') OR
                (p.Observaciones IS NOT NULL AND p.Observaciones != '') OR
                (t.Observaciones IS NOT NULL AND t.Observaciones != '') OR
                (m.Observaciones IS NOT NULL AND m.Observaciones != '') OR
                (i.Observaciones IS NOT NULL AND i.Observaciones != '') OR
                (l.Observaciones IS NOT NULL AND l.Observaciones != '') OR
                (u.Observaciones IS NOT NULL AND u.Observaciones != '') OR
                (tel.Observaciones IS NOT NULL AND tel.Observaciones != '') OR
                (c.Observaciones IS NOT NULL AND c.Observaciones != '') OR
                (nv.Observaciones IS NOT NULL AND nv.Observaciones != '') OR
                (h.Observaciones IS NOT NULL AND h.Observaciones != '') OR
                (rc.Observaciones IS NOT NULL AND rc.Observaciones != '') OR
                (ri.Observaciones IS NOT NULL AND ri.Observaciones != '') OR
                (s.Observaciones IS NOT NULL AND s.Observaciones != '') OR
                (d.Observaciones IS NOT NULL AND d.Observaciones != '') OR
                (v.Observaciones IS NOT NULL AND v.Observaciones != '') OR
                (rs.Observaciones IS NOT NULL AND rs.Observaciones != '')
            )
        """)
        total_pendientes = cursor.fetchone()['total_pendientes']
        
        # 2. ESTADÍSTICAS DE RESPONSABLE (solo para equipos con observaciones)
        cursor.execute("""
            SELECT 
                COUNT(DISTINCT e.Serie) as con_responsable,
                (SELECT COUNT(DISTINCT e2.Serie)
                 FROM Equipos e2
                 LEFT JOIN Radios r2 ON e2.Serie = r2.Serie
                 LEFT JOIN PC p2 ON e2.Serie = p2.Serie
                 LEFT JOIN Tablets t2 ON e2.Serie = t2.Serie
                 LEFT JOIN Monitor m2 ON e2.Serie = m2.Serie
                 LEFT JOIN Impresoras i2 ON e2.Serie = i2.Serie
                 LEFT JOIN Lector_Codigos l2 ON e2.Serie = l2.Serie
                 LEFT JOIN Ups u2 ON e2.Serie = u2.Serie
                 LEFT JOIN Telefonos tel2 ON e2.Serie = tel2.Serie
                 LEFT JOIN Camaras c2 ON e2.Serie = c2.Serie
                 LEFT JOIN NV_DVR nv2 ON e2.Serie = nv2.Serie
                 LEFT JOIN HUB h2 ON e2.Serie = h2.Serie
                 LEFT JOIN Raicecom rc2 ON e2.Serie = rc2.Serie
                 LEFT JOIN ROUTER_INTERNET ri2 ON e2.Serie = ri2.Serie
                 LEFT JOIN Switch s2 ON e2.Serie = s2.Serie
                 LEFT JOIN Decodificadores d2 ON e2.Serie = d2.Serie
                 LEFT JOIN Varios v2 ON e2.Serie = v2.Serie
                 LEFT JOIN Radios_Seguridad rs2 ON e2.Serie = rs2.Serie
                 WHERE e2.Estado = 'ACTIVO'
                 AND (
                    (r2.Observaciones IS NOT NULL AND r2.Observaciones != '') OR
                    (p2.Observaciones IS NOT NULL AND p2.Observaciones != '') OR
                    (t2.Observaciones IS NOT NULL AND t2.Observaciones != '') OR
                    (m2.Observaciones IS NOT NULL AND m2.Observaciones != '') OR
                    (i2.Observaciones IS NOT NULL AND i2.Observaciones != '') OR
                    (l2.Observaciones IS NOT NULL AND l2.Observaciones != '') OR
                    (u2.Observaciones IS NOT NULL AND u2.Observaciones != '') OR
                    (tel2.Observaciones IS NOT NULL AND tel2.Observaciones != '') OR
                    (c2.Observaciones IS NOT NULL AND c2.Observaciones != '') OR
                    (nv2.Observaciones IS NOT NULL AND nv2.Observaciones != '') OR
                    (h2.Observaciones IS NOT NULL AND h2.Observaciones != '') OR
                    (rc2.Observaciones IS NOT NULL AND rc2.Observaciones != '') OR
                    (ri2.Observaciones IS NOT NULL AND ri2.Observaciones != '') OR
                    (s2.Observaciones IS NOT NULL AND s2.Observaciones != '') OR
                    (d2.Observaciones IS NOT NULL AND d2.Observaciones != '') OR
                    (v2.Observaciones IS NOT NULL AND v2.Observaciones != '') OR
                    (rs2.Observaciones IS NOT NULL AND rs2.Observaciones != '')
                 )
                 AND (e2.Responsable IS NULL OR e2.Responsable = '' OR e2.Responsable = 'SIN RESPONSABLE')
                ) as sin_responsable
            FROM Equipos e
            LEFT JOIN Radios r ON e.Serie = r.Serie
            LEFT JOIN PC p ON e.Serie = p.Serie
            LEFT JOIN Tablets t ON e.Serie = t.Serie
            LEFT JOIN Monitor m ON e.Serie = m.Serie
            LEFT JOIN Impresoras i ON e.Serie = i.Serie
            LEFT JOIN Lector_Codigos l ON e.Serie = l.Serie
            LEFT JOIN Ups u ON e.Serie = u.Serie
            LEFT JOIN Telefonos tel ON e.Serie = tel.Serie
            LEFT JOIN Camaras c ON e.Serie = c.Serie
            LEFT JOIN NV_DVR nv ON e.Serie = nv.Serie
            LEFT JOIN HUB h ON e.Serie = h.Serie
            LEFT JOIN Raicecom rc ON e.Serie = rc.Serie
            LEFT JOIN ROUTER_INTERNET ri ON e.Serie = ri.Serie
            LEFT JOIN Switch s ON e.Serie = s.Serie
            LEFT JOIN Decodificadores d ON e.Serie = d.Serie
            LEFT JOIN Varios v ON e.Serie = v.Serie
            LEFT JOIN Radios_Seguridad rs ON e.Serie = rs.Serie
            WHERE e.Estado = 'ACTIVO'
            AND (
                (r.Observaciones IS NOT NULL AND r.Observaciones != '') OR
                (p.Observaciones IS NOT NULL AND p.Observaciones != '') OR
                (t.Observaciones IS NOT NULL AND t.Observaciones != '') OR
                (m.Observaciones IS NOT NULL AND m.Observaciones != '') OR
                (i.Observaciones IS NOT NULL AND i.Observaciones != '') OR
                (l.Observaciones IS NOT NULL AND l.Observaciones != '') OR
                (u.Observaciones IS NOT NULL AND u.Observaciones != '') OR
                (tel.Observaciones IS NOT NULL AND tel.Observaciones != '') OR
                (c.Observaciones IS NOT NULL AND c.Observaciones != '') OR
                (nv.Observaciones IS NOT NULL AND nv.Observaciones != '') OR
                (h.Observaciones IS NOT NULL AND h.Observaciones != '') OR
                (rc.Observaciones IS NOT NULL AND rc.Observaciones != '') OR
                (ri.Observaciones IS NOT NULL AND ri.Observaciones != '') OR
                (s.Observaciones IS NOT NULL AND s.Observaciones != '') OR
                (d.Observaciones IS NOT NULL AND d.Observaciones != '') OR
                (v.Observaciones IS NOT NULL AND v.Observaciones != '') OR
                (rs.Observaciones IS NOT NULL AND rs.Observaciones != '')
            )
            AND e.Responsable IS NOT NULL 
            AND e.Responsable != '' 
            AND e.Responsable != 'SIN RESPONSABLE'
        """)
        stats_responsable = cursor.fetchone()
        
        # 3. ESTADÍSTICAS DE UBICACIÓN (solo para equipos con observaciones)
        cursor.execute("""
            SELECT 
                COUNT(DISTINCT e.Serie) as con_ubicacion,
                (SELECT COUNT(DISTINCT e2.Serie)
                 FROM Equipos e2
                 LEFT JOIN Radios r2 ON e2.Serie = r2.Serie
                 LEFT JOIN PC p2 ON e2.Serie = p2.Serie
                 LEFT JOIN Tablets t2 ON e2.Serie = t2.Serie
                 LEFT JOIN Monitor m2 ON e2.Serie = m2.Serie
                 LEFT JOIN Impresoras i2 ON e2.Serie = i2.Serie
                 LEFT JOIN Lector_Codigos l2 ON e2.Serie = l2.Serie
                 LEFT JOIN Ups u2 ON e2.Serie = u2.Serie
                 LEFT JOIN Telefonos tel2 ON e2.Serie = tel2.Serie
                 LEFT JOIN Camaras c2 ON e2.Serie = c2.Serie
                 LEFT JOIN NV_DVR nv2 ON e2.Serie = nv2.Serie
                 LEFT JOIN HUB h2 ON e2.Serie = h2.Serie
                 LEFT JOIN Raicecom rc2 ON e2.Serie = rc2.Serie
                 LEFT JOIN ROUTER_INTERNET ri2 ON e2.Serie = ri2.Serie
                 LEFT JOIN Switch s2 ON e2.Serie = s2.Serie
                 LEFT JOIN Decodificadores d2 ON e2.Serie = d2.Serie
                 LEFT JOIN Varios v2 ON e2.Serie = v2.Serie
                 LEFT JOIN Radios_Seguridad rs2 ON e2.Serie = rs2.Serie
                 WHERE e2.Estado = 'ACTIVO'
                 AND (
                    (r2.Observaciones IS NOT NULL AND r2.Observaciones != '') OR
                    (p2.Observaciones IS NOT NULL AND p2.Observaciones != '') OR
                    (t2.Observaciones IS NOT NULL AND t2.Observaciones != '') OR
                    (m2.Observaciones IS NOT NULL AND m2.Observaciones != '') OR
                    (i2.Observaciones IS NOT NULL AND i2.Observaciones != '') OR
                    (l2.Observaciones IS NOT NULL AND l2.Observaciones != '') OR
                    (u2.Observaciones IS NOT NULL AND u2.Observaciones != '') OR
                    (tel2.Observaciones IS NOT NULL AND tel2.Observaciones != '') OR
                    (c2.Observaciones IS NOT NULL AND c2.Observaciones != '') OR
                    (nv2.Observaciones IS NOT NULL AND nv2.Observaciones != '') OR
                    (h2.Observaciones IS NOT NULL AND h2.Observaciones != '') OR
                    (rc2.Observaciones IS NOT NULL AND rc2.Observaciones != '') OR
                    (ri2.Observaciones IS NOT NULL AND ri2.Observaciones != '') OR
                    (s2.Observaciones IS NOT NULL AND s2.Observaciones != '') OR
                    (d2.Observaciones IS NOT NULL AND d2.Observaciones != '') OR
                    (v2.Observaciones IS NOT NULL AND v2.Observaciones != '') OR
                    (rs2.Observaciones IS NOT NULL AND rs2.Observaciones != '')
                 )
                 AND (e2.Ubicacion IS NULL OR e2.Ubicacion = '' OR e2.Ubicacion = 'SIN UBICACIÓN')
                ) as sin_ubicacion
            FROM Equipos e
            LEFT JOIN Radios r ON e.Serie = r.Serie
            LEFT JOIN PC p ON e.Serie = p.Serie
            LEFT JOIN Tablets t ON e.Serie = t.Serie
            LEFT JOIN Monitor m ON e.Serie = m.Serie
            LEFT JOIN Impresoras i ON e.Serie = i.Serie
            LEFT JOIN Lector_Codigos l ON e.Serie = l.Serie
            LEFT JOIN Ups u ON e.Serie = u.Serie
            LEFT JOIN Telefonos tel ON e.Serie = tel.Serie
            LEFT JOIN Camaras c ON e.Serie = c.Serie
            LEFT JOIN NV_DVR nv ON e.Serie = nv.Serie
            LEFT JOIN HUB h ON e.Serie = h.Serie
            LEFT JOIN Raicecom rc ON e.Serie = rc.Serie
            LEFT JOIN ROUTER_INTERNET ri ON e.Serie = ri.Serie
            LEFT JOIN Switch s ON e.Serie = s.Serie
            LEFT JOIN Decodificadores d ON e.Serie = d.Serie
            LEFT JOIN Varios v ON e.Serie = v.Serie
            LEFT JOIN Radios_Seguridad rs ON e.Serie = rs.Serie
            WHERE e.Estado = 'ACTIVO'
            AND (
                (r.Observaciones IS NOT NULL AND r.Observaciones != '') OR
                (p.Observaciones IS NOT NULL AND p.Observaciones != '') OR
                (t.Observaciones IS NOT NULL AND t.Observaciones != '') OR
                (m.Observaciones IS NOT NULL AND m.Observaciones != '') OR
                (i.Observaciones IS NOT NULL AND i.Observaciones != '') OR
                (l.Observaciones IS NOT NULL AND l.Observaciones != '') OR
                (u.Observaciones IS NOT NULL AND u.Observaciones != '') OR
                (tel.Observaciones IS NOT NULL AND tel.Observaciones != '') OR
                (c.Observaciones IS NOT NULL AND c.Observaciones != '') OR
                (nv.Observaciones IS NOT NULL AND nv.Observaciones != '') OR
                (h.Observaciones IS NOT NULL AND h.Observaciones != '') OR
                (rc.Observaciones IS NOT NULL AND rc.Observaciones != '') OR
                (ri.Observaciones IS NOT NULL AND ri.Observaciones != '') OR
                (s.Observaciones IS NOT NULL AND s.Observaciones != '') OR
                (d.Observaciones IS NOT NULL AND d.Observaciones != '') OR
                (v.Observaciones IS NOT NULL AND v.Observaciones != '') OR
                (rs.Observaciones IS NOT NULL AND rs.Observaciones != '')
            )
            AND e.Ubicacion IS NOT NULL 
            AND e.Ubicacion != '' 
            AND e.Ubicacion != 'SIN UBICACIÓN'
        """)
        stats_ubicacion = cursor.fetchone()
        
        # 4. ESTADÍSTICAS DE INFORMACIÓN COMPLETA (solo para equipos con observaciones)
        cursor.execute("""
            SELECT 
                COUNT(DISTINCT e.Serie) as completas,
                (SELECT COUNT(DISTINCT e2.Serie)
                 FROM Equipos e2
                 LEFT JOIN Radios r2 ON e2.Serie = r2.Serie
                 LEFT JOIN PC p2 ON e2.Serie = p2.Serie
                 LEFT JOIN Tablets t2 ON e2.Serie = t2.Serie
                 LEFT JOIN Monitor m2 ON e2.Serie = m2.Serie
                 LEFT JOIN Impresoras i2 ON e2.Serie = i2.Serie
                 LEFT JOIN Lector_Codigos l2 ON e2.Serie = l2.Serie
                 LEFT JOIN Ups u2 ON e2.Serie = u2.Serie
                 LEFT JOIN Telefonos tel2 ON e2.Serie = tel2.Serie
                 LEFT JOIN Camaras c2 ON e2.Serie = c2.Serie
                 LEFT JOIN NV_DVR nv2 ON e2.Serie = nv2.Serie
                 LEFT JOIN HUB h2 ON e2.Serie = h2.Serie
                 LEFT JOIN Raicecom rc2 ON e2.Serie = rc2.Serie
                 LEFT JOIN ROUTER_INTERNET ri2 ON e2.Serie = ri2.Serie
                 LEFT JOIN Switch s2 ON e2.Serie = s2.Serie
                 LEFT JOIN Decodificadores d2 ON e2.Serie = d2.Serie
                 LEFT JOIN Varios v2 ON e2.Serie = v2.Serie
                 LEFT JOIN Radios_Seguridad rs2 ON e2.Serie = rs2.Serie
                 WHERE e2.Estado = 'ACTIVO'
                 AND (
                    (r2.Observaciones IS NOT NULL AND r2.Observaciones != '') OR
                    (p2.Observaciones IS NOT NULL AND p2.Observaciones != '') OR
                    (t2.Observaciones IS NOT NULL AND t2.Observaciones != '') OR
                    (m2.Observaciones IS NOT NULL AND m2.Observaciones != '') OR
                    (i2.Observaciones IS NOT NULL AND i2.Observaciones != '') OR
                    (l2.Observaciones IS NOT NULL AND l2.Observaciones != '') OR
                    (u2.Observaciones IS NOT NULL AND u2.Observaciones != '') OR
                    (tel2.Observaciones IS NOT NULL AND tel2.Observaciones != '') OR
                    (c2.Observaciones IS NOT NULL AND c2.Observaciones != '') OR
                    (nv2.Observaciones IS NOT NULL AND nv2.Observaciones != '') OR
                    (h2.Observaciones IS NOT NULL AND h2.Observaciones != '') OR
                    (rc2.Observaciones IS NOT NULL AND rc2.Observaciones != '') OR
                    (ri2.Observaciones IS NOT NULL AND ri2.Observaciones != '') OR
                    (s2.Observaciones IS NOT NULL AND s2.Observaciones != '') OR
                    (d2.Observaciones IS NOT NULL AND d2.Observaciones != '') OR
                    (v2.Observaciones IS NOT NULL AND v2.Observaciones != '') OR
                    (rs2.Observaciones IS NOT NULL AND rs2.Observaciones != '')
                 )
                 AND e2.Estado_Registro = 'BORRADOR'
                ) as incompletas
            FROM Equipos e
            LEFT JOIN Radios r ON e.Serie = r.Serie
            LEFT JOIN PC p ON e.Serie = p.Serie
            LEFT JOIN Tablets t ON e.Serie = t.Serie
            LEFT JOIN Monitor m ON e.Serie = m.Serie
            LEFT JOIN Impresoras i ON e.Serie = i.Serie
            LEFT JOIN Lector_Codigos l ON e.Serie = l.Serie
            LEFT JOIN Ups u ON e.Serie = u.Serie
            LEFT JOIN Telefonos tel ON e.Serie = tel.Serie
            LEFT JOIN Camaras c ON e.Serie = c.Serie
            LEFT JOIN NV_DVR nv ON e.Serie = nv.Serie
            LEFT JOIN HUB h ON e.Serie = h.Serie
            LEFT JOIN Raicecom rc ON e.Serie = rc.Serie
            LEFT JOIN ROUTER_INTERNET ri ON e.Serie = ri.Serie
            LEFT JOIN Switch s ON e.Serie = s.Serie
            LEFT JOIN Decodificadores d ON e.Serie = d.Serie
            LEFT JOIN Varios v ON e.Serie = v.Serie
            LEFT JOIN Radios_Seguridad rs ON e.Serie = rs.Serie
            WHERE e.Estado = 'ACTIVO'
            AND (
                (r.Observaciones IS NOT NULL AND r.Observaciones != '') OR
                (p.Observaciones IS NOT NULL AND p.Observaciones != '') OR
                (t.Observaciones IS NOT NULL AND t.Observaciones != '') OR
                (m.Observaciones IS NOT NULL AND m.Observaciones != '') OR
                (i.Observaciones IS NOT NULL AND i.Observaciones != '') OR
                (l.Observaciones IS NOT NULL AND l.Observaciones != '') OR
                (u.Observaciones IS NOT NULL AND u.Observaciones != '') OR
                (tel.Observaciones IS NOT NULL AND tel.Observaciones != '') OR
                (c.Observaciones IS NOT NULL AND c.Observaciones != '') OR
                (nv.Observaciones IS NOT NULL AND nv.Observaciones != '') OR
                (h.Observaciones IS NOT NULL AND h.Observaciones != '') OR
                (rc.Observaciones IS NOT NULL AND rc.Observaciones != '') OR
                (ri.Observaciones IS NOT NULL AND ri.Observaciones != '') OR
                (s.Observaciones IS NOT NULL AND s.Observaciones != '') OR
                (d.Observaciones IS NOT NULL AND d.Observaciones != '') OR
                (v.Observaciones IS NOT NULL AND v.Observaciones != '') OR
                (rs.Observaciones IS NOT NULL AND rs.Observaciones != '')
            )
            AND e.Estado_Registro = 'COMPLETO'
        """)
        stats_info = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        # Estructurar respuesta
        estadisticas = {
            "total_pendientes": total_pendientes,
            "con_responsable": stats_responsable['con_responsable'] if stats_responsable else 0,
            "sin_responsable": stats_responsable['sin_responsable'] if stats_responsable else 0,
            "con_ubicacion": stats_ubicacion['con_ubicacion'] if stats_ubicacion else 0,
            "sin_ubicacion": stats_ubicacion['sin_ubicacion'] if stats_ubicacion else 0,
            "completas": stats_info['completas'] if stats_info else 0,
            "incompletas": stats_info['incompletas'] if stats_info else 0
        }
        
        return jsonify(estadisticas), 200
        
    except Exception as e:
        current_app.logger.error(f"Error en /api/equipos-pendientes/estadisticas: {str(e)}")
        return jsonify({"error": f"Error al obtener estadísticas: {str(e)}"}), 500



#-------------------------------------------------------------------

@api_blueprint.route('/equipos-pendientes', methods=['GET'])
#@jwt_required()  # ← COMENTADO TEMPORALMENTE PARA PRUEBAS
def obtener_equipos_pendientes():
    """
    Devuelve lista REAL de equipos con observaciones en tablas hijas (pendientes reales).
    """
    try:
        from db.connection import get_connection
        
        conn = get_connection()
        if not conn:
            return jsonify({"error": "No se pudo conectar a la base de datos"}), 500
            
        cursor = conn.cursor(dictionary=True)
        
        # CONSULTA DEFINITIVA - SOLO LAS 7 TABLAS QUE REALMENTE TIENEN NOVEDAD
        cursor.execute("""
            SELECT 
                e.Serie,
                e.Tipo_Equipo,
                e.Placa,
                e.Responsable,
                e.Ubicacion,
                e.Estado_Registro,
                COALESCE(
                    r.Observaciones, 
                    p.Observaciones, 
                    t.Observaciones, 
                    m.Observaciones, 
                    i.Observaciones, 
                    l.Observaciones,
                    u.Observaciones,
                    tel.Observaciones,
                    c.Observaciones,
                    nv.Observaciones,
                    h.Observaciones,
                    rc.Observaciones,
                    ri.Observaciones,
                    s.Observaciones,
                    d.Observaciones,
                    v.Observaciones,
                    rs.Observaciones
                ) as Observaciones,
                COALESCE(
                    r.Novedad, 
                    p.Novedad, 
                    m.Novedad, 
                    i.Novedad, 
                    u.Novedad,
                    c.Novedad,
                    nv.Novedad,
                    NULL
                ) as Novedad
            FROM Equipos e
            LEFT JOIN Radios r ON e.Serie = r.Serie
            LEFT JOIN PC p ON e.Serie = p.Serie
            LEFT JOIN Tablets t ON e.Serie = t.Serie
            LEFT JOIN Monitor m ON e.Serie = m.Serie
            LEFT JOIN Impresoras i ON e.Serie = i.Serie
            LEFT JOIN Lector_Codigos l ON e.Serie = l.Serie
            LEFT JOIN Ups u ON e.Serie = u.Serie
            LEFT JOIN Telefonos tel ON e.Serie = tel.Serie
            LEFT JOIN Camaras c ON e.Serie = c.Serie
            LEFT JOIN NV_DVR nv ON e.Serie = nv.Serie
            LEFT JOIN HUB h ON e.Serie = h.Serie
            LEFT JOIN Raicecom rc ON e.Serie = rc.Serie
            LEFT JOIN ROUTER_INTERNET ri ON e.Serie = ri.Serie
            LEFT JOIN Switch s ON e.Serie = s.Serie
            LEFT JOIN Decodificadores d ON e.Serie = d.Serie
            LEFT JOIN Varios v ON e.Serie = v.Serie
            LEFT JOIN Radios_Seguridad rs ON e.Serie = rs.Serie
            WHERE e.Estado = 'ACTIVO'
            AND (
                (r.Observaciones IS NOT NULL AND r.Observaciones != '') OR
                (p.Observaciones IS NOT NULL AND p.Observaciones != '') OR
                (t.Observaciones IS NOT NULL AND t.Observaciones != '') OR
                (m.Observaciones IS NOT NULL AND m.Observaciones != '') OR
                (i.Observaciones IS NOT NULL AND i.Observaciones != '') OR
                (l.Observaciones IS NOT NULL AND l.Observaciones != '') OR
                (u.Observaciones IS NOT NULL AND u.Observaciones != '') OR
                (tel.Observaciones IS NOT NULL AND tel.Observaciones != '') OR
                (c.Observaciones IS NOT NULL AND c.Observaciones != '') OR
                (nv.Observaciones IS NOT NULL AND nv.Observaciones != '') OR
                (h.Observaciones IS NOT NULL AND h.Observaciones != '') OR
                (rc.Observaciones IS NOT NULL AND rc.Observaciones != '') OR
                (ri.Observaciones IS NOT NULL AND ri.Observaciones != '') OR
                (s.Observaciones IS NOT NULL AND s.Observaciones != '') OR
                (d.Observaciones IS NOT NULL AND d.Observaciones != '') OR
                (v.Observaciones IS NOT NULL AND v.Observaciones != '') OR
                (rs.Observaciones IS NOT NULL AND rs.Observaciones != '')
            )
            ORDER BY e.Tipo_Equipo, e.Serie
        """)
        
        equipos_db = cursor.fetchall()
        cursor.close()
        conn.close()
        
        # Procesar resultados para el frontend
        equipos = []
        for equipo in equipos_db:
            # Determinar tipo de pendiente basado en observaciones
            observaciones = equipo['Observaciones'] or ''
            novedad = equipo['Novedad'] or ''
            
            # Clasificar el tipo de pendiente
            tipo_pendiente = "Pendiente por REVISAR"  # Por defecto
            
            if any(word in observaciones.lower() for word in ['instalar', 'zeva', 'configurar']):
                tipo_pendiente = "Pendiente por INSTALAR"
            elif any(word in observaciones.lower() for word in ['mantenimiento', 'funcionando', 'reparar', 'correctamente']):
                tipo_pendiente = "Pendiente por MANTENIMIENTO"
            elif any(word in observaciones.lower() for word in ['baja', 'reemplazo', 'sustituir']):
                tipo_pendiente = "Pendiente por BAJA/REEMPLAZO"
            
            # Crear objeto para frontend
            equipo_frontend = {
                "serie": equipo['Serie'],
                "tipo_equipo": equipo['Tipo_Equipo'] or "EQUIPO",
                "placa": equipo['Placa'] or "No asignada",
                "responsable": equipo['Responsable'] or "No asignado",
                "ubicacion": equipo['Ubicacion'] or "No asignada",
                "estado_registro": equipo['Estado_Registro'] or "BORRADOR",
                "observaciones": observaciones,
                "novedad": novedad,
                "tipo_pendiente": tipo_pendiente
            }
            equipos.append(equipo_frontend)
        
        return jsonify(equipos), 200
        
    except Exception as e:
        current_app.logger.error(f"Error en /api/equipos-pendientes: {str(e)}")
        return jsonify({"error": f"Error al obtener equipos pendientes: {str(e)}"}), 500


# ====================================================================
# ENDPOINT PARA EQUIPOS DE BAJA (NUEVO)
# ====================================================================

@api_blueprint.route('/equipos-baja', methods=['GET'])
# @jwt_required()  # ← COMENTADO TEMPORALMENTE PARA PRUEBAS
def get_equipos_baja():
    """
    Devuelve lista de equipos dados de baja.
    Usa la función existente listar_equipos_baja() del servicio.
    """
    try:
        from services.equipos_service import listar_equipos_baja
        
        equipos_baja = listar_equipos_baja()
        
        current_app.logger.info(f"[API] /equipos-baja -> {len(equipos_baja)} registros")
        
        # Procesar los datos para el frontend
        equipos_procesados = []
        for equipo in equipos_baja:
            equipo_procesado = {
                "serie": equipo.get("Serie") or equipo.get("serie") or "",
                "tipo_equipo": equipo.get("Tipo_Equipo") or equipo.get("tipo_equipo") or "EQUIPO",
                "marca": equipo.get("Marca") or equipo.get("marca") or "NO ESPECIFICADA",
                "modelo": equipo.get("Modelo") or equipo.get("modelo") or "NO ESPECIFICADO",
                "ubicacion": equipo.get("Ubicacion") or equipo.get("ubicacion") or "NO ESPECIFICADA",
                "ubicacion_anterior": equipo.get("Ubicacion_Anterior") or equipo.get("ubicacion_anterior") or equipo.get("Ubicacion") or "NO ESPECIFICADA",
                "responsable": equipo.get("Responsable") or equipo.get("responsable") or "NO ASIGNADO",
                "fecha_baja": equipo.get("Fecha_Baja") or equipo.get("fecha_baja") or None,
                "estado_baja": "Baja total",  # Por defecto, ya que están en tabla de bajas
                "motivo_baja": equipo.get("Motivo_Baja") or equipo.get("motivo_baja") or "",
                "equipo_reemplazo": equipo.get("Equipo_Reemplazo") or equipo.get("equipo_reemplazo") or None,
                "estado": "BAJA",
                "placa": equipo.get("Placa") or equipo.get("placa") or None,
                "observaciones": equipo.get("Observaciones") or equipo.get("observaciones") or "",
                "foto_url": equipo.get("foto_url") or None
            }
            equipos_procesados.append(equipo_procesado)
        
        return jsonify(equipos_procesados), 200
        
    except Exception as e:
        current_app.logger.error(f"Error en /api/equipos-baja: {str(e)}")
        return jsonify({"error": f"Error al obtener equipos de baja: {str(e)}"}), 500


#-------------------------------------------------------------------


@api_blueprint.route('/debug-equipos', methods=['GET'])
def debug_equipos():
    """
    Endpoint temporal para diagnosticar qué datos se están obteniendo
    """
    try:
        from services.equipos_service import listar_equipos_activos
        
        equipos = listar_equipos_activos()
        
        # Información de diagnóstico
        diagnostico = {
            "total_equipos": len(equipos),
            "primeros_3_equipos": equipos[:3] if equipos else [],
            "tipos_equipos_unicos": list(set([e.get('tipo_equipo', '') for e in equipos])),
            "estructura_primer_equipo": equipos[0] if equipos else {}
        }
        
        return jsonify(diagnostico), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500





# ====================================================================
# ENDPOINTS NUEVOS PARA DIAGNÓSTICO Y CORRECCIÓN ESPECÍFICA
# ====================================================================






# ====================================================================
# ENDPOINTS PARA CORRECCIÓN DE DISCREPANCIAS
# 
@api_blueprint.route('/correccion/rapida', methods=['POST'])
def api_correccion_rapida():
    """
    Corrección rápida solo para monitores y cámaras
    """
    try:
        resultado = corregir_solo_monitores_y_camaras()
        return jsonify(resultado), 200
    except Exception as e:
        current_app.logger.error(f"Error en /api/correccion/rapida: {str(e)}")
        return jsonify({"error": f"Error en corrección rápida: {str(e)}"}), 500



@api_blueprint.route('/correccion/exacta', methods=['POST'])
def api_correccion_exacta_monitores():  # <-- Cambia el nombre aquí
    """
    Corrección EXACTA según lista oficial
    """
    try:
        resultado = corregir_exactamente_segun_lista_oficial()
        return jsonify(resultado), 200
    except Exception as e:
        current_app.logger.error(f"Error en /api/correccion/exacta: {str(e)}")
        return jsonify({"error": f"Error en corrección exacta: {str(e)}"}), 500




@api_blueprint.route('/diagnostico/camaras-especifico', methods=['GET'])
def api_diagnostico_camaras_especifico():
    """
    Diagnóstico ESPECÍFICO para encontrar las 8 cámaras faltantes
    """
    try:
        from services.equipos_service import diagnosticar_camaras_problema
        resultado = diagnosticar_camaras_problema()
        return jsonify(resultado), 200
    except Exception as e:
        current_app.logger.error(f"Error en /api/diagnostico/camaras-especifico: {str(e)}")
        return jsonify({"error": f"Error en diagnóstico específico de cámaras: {str(e)}"}), 500

@api_blueprint.route('/correccion/camaras-auto', methods=['POST'])
def api_correccion_camaras_auto():
    """
    Corrección automática de cámaras faltantes
    """
    try:
        from services.equipos_service import corregir_camaras_faltantes_automatico
        resultado = corregir_camaras_faltantes_automatico()
        return jsonify(resultado), 200
    except Exception as e:
        current_app.logger.error(f"Error en /api/correccion/camaras-auto: {str(e)}")
        return jsonify({"error": f"Error en corrección automática de cámaras: {str(e)}"}), 500



@api_blueprint.route('/diagnostico/camaras-especial', methods=['GET'])
def api_diagnostico_camaras_especial():
    """
    Diagnóstico ESPECIAL detallado para cámaras
    """
    try:
        from services.equipos_service import diagnosticar_camaras_detallado_especial
        resultado = diagnosticar_camaras_detallado_especial()
        return jsonify(resultado), 200
    except Exception as e:
        current_app.logger.error(f"Error en /api/diagnostico/camaras-especial: {str(e)}")
        return jsonify({"error": f"Error en diagnóstico especial de cámaras: {str(e)}"}), 500



@api_blueprint.route('/diagnostico/radios-duplicados', methods=['GET'])
def api_diagnostico_radios_duplicados():
    """
    Diagnóstico de radios duplicados (solo información)
    """
    try:
        from services.equipos_service import diagnosticar_radios_duplicados_sin_eliminar
        resultado = diagnosticar_radios_duplicados_sin_eliminar()
        return jsonify(resultado), 200
    except Exception as e:
        current_app.logger.error(f"Error en /api/diagnostico/radios-duplicados: {str(e)}")
        return jsonify({"error": f"Error en diagnóstico de radios: {str(e)}"}), 500

@api_blueprint.route('/correccion/radios-duplicados', methods=['POST'])
def api_correccion_radios_duplicados():
    """
    Corrección automática de radios duplicados
    """
    try:
        from services.equipos_service import diagnosticar_y_corregir_radios_duplicados
        resultado = diagnosticar_y_corregir_radios_duplicados()
        return jsonify(resultado), 200
    except Exception as e:
        current_app.logger.error(f"Error en /api/correccion/radios-duplicados: {str(e)}")
        return jsonify({"error": f"Error en corrección de radios: {str(e)}"}), 500





# Crear un Blueprint para diagnóstico




# ====================================================================
# ENDPOINTS PARA RADIOS GENERALES
# ====================================================================

@api_blueprint.route('/diagnostico/radios-generales', methods=['GET'])
def api_diagnostico_radios_generales():
    """
    Diagnóstico específico de radios generales (no seguridad)
    """
    try:
        from services.equipos_service import diagnosticar_radios_generales
        resultado = diagnosticar_radios_generales()
        return jsonify(resultado), 200
    except Exception as e:
        current_app.logger.error(f"Error en /api/diagnostico/radios-generales: {str(e)}")
        return jsonify({"error": f"Error en diagnóstico de radios generales: {str(e)}"}), 500

@api_blueprint.route('/correccion/radios-generales', methods=['POST'])
def api_correccion_radios_generales():
    """
    Corrección de duplicados en radios generales
    """
    try:
        from services.equipos_service import eliminar_duplicados_radios_generales
        resultado = eliminar_duplicados_radios_generales()
        return jsonify(resultado), 200
    except Exception as e:
        current_app.logger.error(f"Error en /api/correccion/radios-generales: {str(e)}")
        return jsonify({"error": f"Error en corrección de radios generales: {str(e)}"}), 500


# ====================================================================
# ENDPOINTS PARA CORRECCIÓN DE DISCREPANCIAS
# ====================================================================
