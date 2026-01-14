import os
import uuid

import traceback                            # <-- agregado
import json  # ✅ ¡AGREGA ESTA LÍNEA!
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




# ====================================================================
# ✅ ENDPOINT 1: Dar de baja (para TODOS los usuarios)
# ====================================================================

@api_blueprint.route('/equipos/<serie>/baja', methods=['POST'])
def dar_baja_equipo(serie):
    """
    Da de baja un equipo (NO elimina, solo cambia estado a 'BAJA')
    Para TODOS los usuarios autenticados
    """
    try:
        # Obtener datos del request
        data = request.get_json()
        if not data:
            return jsonify({"error": "No se recibieron datos JSON"}), 400
            
        fecha_baja = data.get("fecha_baja")
        equipo_reemplazo = data.get("equipo_reemplazo", "")
        motivo_baja = data.get("motivo_baja", "Baja registrada")
        
        if not fecha_baja:
            return jsonify({"error": "Se requiere fecha de baja"}), 400
        
        # Llamar a la función mejorada de baja
        resultado = registrar_baja_equipo(serie, fecha_baja, equipo_reemplazo, motivo_baja)
        
        if "error" in resultado:
            return jsonify(resultado), 500
            
        return jsonify({
            "success": True,
            "message": f"Equipo {serie} dado de baja correctamente",
            "equipo": resultado
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Error en dar_baja_equipo: {str(e)}", exc_info=True)
        return jsonify({
            "error": "Error al dar de baja el equipo",
            "detalle": str(e)
        }), 500


# ✅ ENDPOINT 2: Eliminar permanentemente (SOLO Desarrolladora) - VERSIÓN CORREGIDA
@api_blueprint.route('/equipos/<serie>/eliminar', methods=['DELETE'])
def eliminar_equipo_permanentemente(serie):
    """
    Elimina PERMANENTEMENTE un equipo de la base de datos
    SOLO para usuarios con rol 'Desarrolladora'
    VERSIÓN SIN JWT - PARA PRUEBAS
    """
    try:
        print(f"🗑️ SOLICITUD DE ELIMINACIÓN PERMANENTE para serie: {serie}")
        
        from db.connection import get_connection
        
        conn = get_connection()
        if not conn:
            return jsonify({"error": "No se pudo conectar a la base de datos"}), 500
        
        cursor = conn.cursor(dictionary=True)
        
        # 1. Verificar que el equipo existe
        cursor.execute("SELECT Tipo_Equipo FROM Equipos WHERE Serie = %s", (serie,))
        equipo_existente = cursor.fetchone()
        
        if not equipo_existente:
            cursor.close()
            conn.close()
            return jsonify({
                "error": f"No se encontró el equipo con serie {serie}",
                "serie": serie
            }), 404
        
        tipo_equipo = equipo_existente['Tipo_Equipo']
        print(f"🔍 Equipo encontrado: {serie} - Tipo: {tipo_equipo}")
        
        # 2. Mapeo de tablas específicas
        mapeo_tablas = {
            'PC': 'PC',
            'RADIO': 'Radios',
            'RADIOS_SEGURIDAD': 'Radios_Seguridad',
            'IMPRESORA': 'Impresoras',
            'MONITOR': 'Monitor',
            'UPS': 'Ups',
            'DECODIFICADOR': 'Decodificadores',
            'VARIOS': 'Varios',
            'CAMARA': 'Camaras',
            'NV_DVR': 'NV_DVR',
            'HUB_RECEPTOR_VIDEO': 'HUB',
            'RAICECOM': 'Raicecom',
            'ROUTER_INTERNET': 'ROUTER_INTERNET',
            'SWITCH': 'Switch',
            'TELEFONO': 'Telefonos',
            'TABLET': 'Tablets',
            'LECTOR_CODIGOS': 'Lector_Codigos'
        }
        
        tipo_normalizado = str(tipo_equipo).upper().strip()
        tabla_especifica = mapeo_tablas.get(tipo_normalizado)
        
        # 3. Eliminar de tabla específica (si existe)
        eliminaciones = 0
        
        if tabla_especifica:
            try:
                # Verificar si la tabla existe
                cursor.execute(f"SHOW TABLES LIKE '{tabla_especifica}'")
                if cursor.fetchone():
                    cursor.execute(f"DELETE FROM {tabla_especifica} WHERE Serie = %s", (serie,))
                    eliminaciones += 1
                    print(f"✅ Eliminado de tabla específica: {tabla_especifica}")
                else:
                    print(f"⚠️ Tabla {tabla_especifica} no existe, continuando...")
            except Exception as e:
                print(f"⚠️ Error eliminando de {tabla_especifica}: {str(e)}")
                # Continuar aunque falle
        
        # 4. Eliminar de tabla principal Equipos
        cursor.execute("DELETE FROM Equipos WHERE Serie = %s", (serie,))
        eliminaciones += 1
        print(f"✅ Eliminado de tabla principal Equipos")
        
        # 5. Confirmar cambios
        conn.commit()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            "success": True,
            "message": f"Equipo {serie} eliminado PERMANENTEMENTE de la base de datos",
            "serie": serie,
            "tipo_equipo": tipo_equipo,
            "tabla_especifica": tabla_especifica,
            "eliminaciones_realizadas": eliminaciones
        }), 200
        
    except Exception as e:
        print(f"❌ ERROR CRÍTICO eliminando equipo: {str(e)}")
        import traceback
        traceback.print_exc()
        
        # Revertir cambios si hay error
        try:
            if 'conn' in locals() and conn:
                conn.rollback()
                print("🔙 Cambios revertidos por error")
        except:
            pass
        
        return jsonify({
            "error": f"Error al eliminar el equipo permanentemente: {str(e)}",
            "serie": serie,
            "detalle": str(e)
        }), 500


# ✅ FUNCIÓN AUXILIAR: Obtener tabla por tipo
def obtener_tabla_por_tipo(tipo_equipo):
    """
    Devuelve el nombre de la tabla específica según el tipo de equipo
    """
    mapeo_tablas = {
            'PC': 'PC',
            'RADIO': 'Radios',
            'RADIOS_SEGURIDAD': 'Radios_Seguridad',
            'IMPRESORA': 'Impresoras',
            'MONITOR': 'Monitor',
            'UPS': 'Ups',
            'DECODIFICADOR': 'Decodificadores',
            'VARIOS': 'Varios',
            'CAMARA': 'Camaras',
            'NV_DVR': 'NV_DVR',
            'HUB_RECEPTOR_VIDEO': 'HUB',
            'RAICECOM': 'Raicecom',
            'ROUTER_INTERNET': 'ROUTER_INTERNET',
            'SWITCH': 'Switch',
            'TELEFONO': 'Telefonos',
            'TABLET': 'Tablets',
            'LECTOR_CODIGOS': 'Lector_Codigos'
        }
    
    tipo_normalizado = str(tipo_equipo).upper().strip()
    return mapeo_tablas.get(tipo_normalizado, None)
    

#-------------------------------------------------------------------------------------------------------

# ====================================================================
# ✅ ENDPOINTS PARA EQUIPOS DE BAJA
# ====================================================================

@api_blueprint.route('/equipos-baja/restaurar', methods=['POST'])
def restaurar_equipo_de_baja():
    """Restaura un equipo de baja a estado ACTIVO"""
    try:
        data = request.get_json()
        serie = data.get('serie')
        
        if not serie:
            return jsonify({"error": "Se requiere el número de serie"}), 400
        
        from db.connection import get_connection
        
        conn = get_connection()
        if not conn:
            return jsonify({"error": "No se pudo conectar a la base de datos"}), 500
        
        cursor = conn.cursor()
        
        # 1. Verificar que el equipo existe y está de baja
        cursor.execute("SELECT Estado FROM Equipos WHERE Serie = %s", (serie,))
        equipo = cursor.fetchone()
        
        if not equipo:
            return jsonify({"error": f"No se encontró el equipo con serie {serie}"}), 404
        
        if equipo[0] != 'BAJA':
            return jsonify({"error": f"El equipo {serie} no está dado de baja"}), 400
        
        # 2. Restaurar el equipo
        cursor.execute("""
            UPDATE Equipos 
            SET Estado = 'ACTIVO', 
                Fecha_Baja = NULL,
                Equipo_Reemplazo = NULL
            WHERE Serie = %s
        """, (serie,))
        
        # 3. Obtener tipo para restaurar en tabla específica
        cursor.execute("SELECT Tipo_Equipo FROM Equipos WHERE Serie = %s", (serie,))
        tipo_result = cursor.fetchone()
        tipo_equipo = tipo_result[0] if tipo_result else None
        
        # 4. Restaurar en tabla específica si tiene campo Estado
        if tipo_equipo:
            mapeo_tablas = {
                'PC': 'PC',
                'RADIO': 'Radios',
                'RADIOS_SEGURIDAD': 'Radios_Seguridad',
                'IMPRESORA': 'Impresoras',
                'MONITOR': 'Monitor',
                'UPS': 'Ups',
                'DECODIFICADOR': 'Decodificadores',
                'VARIOS': 'Varios',
                'CAMARA': 'Camaras',
                'NV_DVR': 'NV_DVR',
                'HUB_RECEPTOR_VIDEO': 'HUB',
                'RAICECOM': 'Raicecom',
                'ROUTER_INTERNET': 'ROUTER_INTERNET',
                'SWITCH': 'Switch',
                'TELEFONO': 'Telefonos',
                'TABLET': 'Tablets',
                'LECTOR_CODIGOS': 'Lector_Codigos'
            }
            
            tabla_especifica = mapeo_tablas.get(str(tipo_equipo).upper().strip())
            
            if tabla_especifica:
                try:
                    # Verificar si la tabla tiene campo Estado
                    cursor.execute(f"SHOW COLUMNS FROM {tabla_especifica} LIKE 'Estado'")
                    if cursor.fetchone():
                        cursor.execute(f"""
                            UPDATE {tabla_especifica} 
                            SET Estado = 'ACTIVO'
                            WHERE Serie = %s
                        """, (serie,))
                except Exception as e:
                    print(f"⚠️ No se pudo restaurar en tabla específica: {str(e)}")
        
        conn.commit()
        
        return jsonify({
            "success": True,
            "message": f"Equipo {serie} restaurado exitosamente",
            "serie": serie,
            "estado": "ACTIVO"
        }), 200
        
    except Exception as e:
        print(f"❌ Error restaurando equipo: {str(e)}")
        return jsonify({"error": f"Error al restaurar equipo: {str(e)}"}), 500

@api_blueprint.route('/equipos-baja/asignar-reemplazo', methods=['POST'])
def asignar_reemplazo_baja():
    """Asigna un equipo reemplazante a un equipo dado de baja"""
    try:
        data = request.get_json()
        serie_baja = data.get('serie_baja')
        serie_reemplazo = data.get('serie_reemplazo')
        
        if not serie_baja:
            return jsonify({"error": "Se requiere la serie del equipo de baja"}), 400
        
        if not serie_reemplazo:
            return jsonify({"error": "Se requiere la serie del equipo reemplazante"}), 400
        
        from db.connection import get_connection
        
        conn = get_connection()
        if not conn:
            return jsonify({"error": "No se pudo conectar a la base de datos"}), 500
        
        cursor = conn.cursor()
        
        # 1. Verificar que el equipo de baja existe
        cursor.execute("SELECT Estado FROM Equipos WHERE Serie = %s", (serie_baja,))
        equipo_baja = cursor.fetchone()
        
        if not equipo_baja:
            return jsonify({"error": f"No se encontró el equipo de baja {serie_baja}"}), 404
        
        if equipo_baja[0] != 'BAJA':
            return jsonify({"error": f"El equipo {serie_baja} no está dado de baja"}), 400
        
        # 2. Verificar que el equipo reemplazante existe y está activo
        cursor.execute("SELECT Estado FROM Equipos WHERE Serie = %s", (serie_reemplazo,))
        equipo_reemplazo = cursor.fetchone()
        
        if not equipo_reemplazo:
            return jsonify({"error": f"No se encontró el equipo reemplazante {serie_reemplazo}"}), 404
        
        if equipo_reemplazo[0] != 'ACTIVO':
            return jsonify({"error": f"El equipo reemplazante {serie_reemplazo} no está activo"}), 400
        
        # 3. Asignar reemplazo
        cursor.execute("""
            UPDATE Equipos 
            SET Equipo_Reemplazo = %s
            WHERE Serie = %s
        """, (serie_reemplazo, serie_baja))
        
        conn.commit()
        
        return jsonify({
            "success": True,
            "message": f"Reemplazo asignado exitosamente",
            "serie_baja": serie_baja,
            "serie_reemplazo": serie_reemplazo
        }), 200
        
    except Exception as e:
        print(f"❌ Error asignando reemplazo: {str(e)}")
        return jsonify({"error": f"Error al asignar reemplazo: {str(e)}"}), 500




@api_blueprint.route('/equipos-baja/actualizar', methods=['PUT'])
def actualizar_equipo_baja():
    """Actualiza información de un equipo de baja"""
    try:
        data = request.get_json()
        serie = data.get('serie')
        
        if not serie:
            return jsonify({"error": "Se requiere el número de serie"}), 400
        
        from db.connection import get_connection
        
        conn = get_connection()
        if not conn:
            return jsonify({"error": "No se pudo conectar a la base de datos"}), 500
        
        cursor = conn.cursor()
        
        # Verificar que el equipo existe y está de baja
        cursor.execute("SELECT Estado FROM Equipos WHERE Serie = %s", (serie,))
        equipo = cursor.fetchone()
        
        if not equipo:
            return jsonify({"error": f"No se encontró el equipo {serie}"}), 404
        
        # Solo permitir actualizar ciertos campos para equipos de baja
        campos_permitidos = ['observaciones', 'ubicacion_anterior']
        actualizaciones = []
        valores = []
        
        for campo in campos_permitidos:
            if campo in data and data[campo] is not None:
                actualizaciones.append(f"{campo} = %s")
                valores.append(data[campo])
        
        if not actualizaciones:
            return jsonify({"error": "No se proporcionaron campos para actualizar"}), 400
        
        # Actualizar en tabla específica si tiene los campos
        cursor.execute("SELECT Tipo_Equipo FROM Equipos WHERE Serie = %s", (serie,))
        tipo_result = cursor.fetchone()
        tipo_equipo = tipo_result[0] if tipo_result else None
        
        if tipo_equipo:
            mapeo_tablas = {
                'PC': 'PC',
                'RADIO': 'Radios',
                'RADIOS_SEGURIDAD': 'Radios_Seguridad',
                'IMPRESORA': 'Impresoras',
                'MONITOR': 'Monitor',
                'UPS': 'Ups',
                'DECODIFICADOR': 'Decodificadores',
                'VARIOS': 'Varios',
                'CAMARA': 'Camaras',
                'NV_DVR': 'NV_DVR',
                'HUB_RECEPTOR_VIDEO': 'HUB',
                'RAICECOM': 'Raicecom',
                'ROUTER_INTERNET': 'ROUTER_INTERNET',
                'SWITCH': 'Switch',
                'TELEFONO': 'Telefonos',
                'TABLET': 'Tablets',
                'LECTOR_CODIGOS': 'Lector_Codigos'
            }
            
            tabla_especifica = mapeo_tablas.get(str(tipo_equipo).upper().strip())
            
            if tabla_especifica:
                try:
                    # Verificar qué campos tiene la tabla
                    cursor.execute(f"SHOW COLUMNS FROM {tabla_especifica}")
                    columnas = [col[0] for col in cursor.fetchall()]
                    
                    actualizaciones_especificas = []
                    valores_especificos = []
                    
                    # Solo actualizar campos que existan en la tabla específica
                    if 'observaciones' in data and 'Observaciones' in columnas:
                        actualizaciones_especificas.append("Observaciones = %s")
                        valores_especificos.append(data['observaciones'])
                    
                    if 'ubicacion_anterior' in data and 'Ubicacion_Anterior' in columnas:
                        actualizaciones_especificas.append("Ubicacion_Anterior = %s")
                        valores_especificos.append(data['ubicacion_anterior'])
                    
                    if actualizaciones_especificas:
                        valores_especificos.append(serie)
                        sql_especifico = f"""
                            UPDATE {tabla_especifica} 
                            SET {', '.join(actualizaciones_especificas)}
                            WHERE Serie = %s
                        """
                        cursor.execute(sql_especifico, tuple(valores_especificos))
                except Exception as e:
                    print(f"⚠️ Error actualizando tabla específica: {str(e)}")
        
        conn.commit()
        
        return jsonify({
            "success": True,
            "message": f"Equipo {serie} actualizado exitosamente",
            "serie": serie
        }), 200
        
    except Exception as e:
        print(f"❌ Error actualizando equipo de baja: {str(e)}")
        return jsonify({"error": f"Error al actualizar equipo: {str(e)}"}), 500    


#-------------------------------------------------------------------------------------------------------
    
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
def obtener_equipos_baja():
    """
    Devuelve lista de equipos dados de baja.
    """
    try:
        from db.connection import get_connection
        
        conn = get_connection()
        if not conn:
            return jsonify({"error": "No se pudo conectar a la base de datos"}), 500
        
        cursor = conn.cursor(dictionary=True)
        
        # Obtener equipos con estado BAJA
        cursor.execute("""
            SELECT 
                e.*,
                COALESCE(p.Observaciones, r.Observaciones, i.Observaciones, 
                         m.Observaciones, u.Observaciones, t.Observaciones,
                         c.Observaciones) as Observaciones_Especificas
            FROM Equipos e
            LEFT JOIN PC p ON e.Serie = p.Serie
            LEFT JOIN Radios r ON e.Serie = r.Serie
            LEFT JOIN Impresoras i ON e.Serie = i.Serie
            LEFT JOIN Monitor m ON e.Serie = m.Serie
            LEFT JOIN Ups u ON e.Serie = u.Serie
            LEFT JOIN Tablets t ON e.Serie = t.Serie
            LEFT JOIN Camaras c ON e.Serie = c.Serie
            WHERE e.Estado = 'BAJA'
            ORDER BY e.Fecha_Baja DESC, e.Serie
        """)
        
        equipos = cursor.fetchall()
        
        # Procesar los resultados
        equipos_procesados = []
        for equipo in equipos:
            observaciones = equipo.get("Observaciones_Especificas", "") or ""
            
            # ✅ DETERMINAR estado_baja BASADO EN OBSERVACIONES
            # Si las observaciones contienen "BAJA", es "Baja total"
            # Si no, es "Pendiente por baja"
            if "BAJA" in observaciones.upper():
                estado_baja = "Baja total"
            else:
                estado_baja = "Pendiente por baja"
            
            equipo_procesado = {
                "serie": equipo.get("Serie"),
                "tipo_equipo": equipo.get("Tipo_Equipo"),
                "marca": equipo.get("Marca"),
                "modelo": equipo.get("Modelo"),
                "ubicacion": equipo.get("Ubicacion"),
                "ubicacion_anterior": equipo.get("Ubicacion"),
                "responsable": equipo.get("Responsable"),
                "fecha_baja": equipo.get("Fecha_Baja"),
                "equipo_reemplazo": equipo.get("Equipo_Reemplazo"),
                "estado": "BAJA",
                "estado_baja": estado_baja,  # ← ¡ESTO ES LO NUEVO!
                "placa": equipo.get("Placa"),
                "observaciones": observaciones,
                "foto_url": equipo.get("foto_url")
            }
            equipos_procesados.append(equipo_procesado)
        
        cursor.close()
        conn.close()
        
        return jsonify(equipos_procesados), 200
        
    except Exception as e:
        print(f"❌ Error en /api/equipos-baja: {str(e)}")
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
#---- 

@api_blueprint.route('/diagnostico/radios-mezclados', methods=['GET'])
def api_diagnostico_radios_mezclados():
    """
    Endpoint para diagnosticar por qué los radios se están mezclando
    """
    try:
        from services.equipos_service import diagnosticar_radios_mezclados
        resultado = diagnosticar_radios_mezclados()
        return jsonify(resultado), 200
    except Exception as e:
        print(f"❌ Error en diagnóstico de radios mezclados: {str(e)}")
        return jsonify({"error": f"Error en diagnóstico: {str(e)}"}), 500
    



#==========================================================================================================

@api_blueprint.route('/equipos/registro-universal', methods=['POST'])
def registrar_equipo_universal():
    """
    Endpoint COMPLETO para registrar CUALQUIER tipo de equipo con TODOS sus campos.
    """
    try:
        data = request.json
        print("📦 REGISTRO UNIVERSAL - Datos recibidos:", json.dumps(data, indent=2))
        
        if not data:
            return jsonify({"error": "No se recibieron datos JSON"}), 400
        
        # Validar campos mínimos
        if not data.get('serie'):
            return jsonify({"error": "El campo 'serie' es obligatorio"}), 400
        if not data.get('tipo_equipo'):
            return jsonify({"error": "El campo 'tipo_equipo' es obligatorio"}), 400
        
        serie = data.get('serie')
        tipo_equipo = data.get('tipo_equipo').upper()
        
        # 🔍 Verificar si el equipo ya existe
        from db.connection import get_connection
        conn = get_connection()
        if not conn:
            return jsonify({"error": "No se pudo conectar a la base de datos"}), 500
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) as count FROM Equipos WHERE Serie = %s", (serie,))
        existe = cursor.fetchone()['count'] > 0
        
        if existe:
            cursor.close()
            conn.close()
            return jsonify({"error": f"Ya existe un equipo con la serie {serie}"}), 409
        
        # 📝 1. INSERTAR EN TABLA PRINCIPAL (Equipos)
        print(f"📝 1. Insertando en tabla Equipos: {serie} - {tipo_equipo}")
        
        # Campos para tabla Equipos
        campos_equipos = []
        valores_equipos = []
        
        # Campos obligatorios
        campos_equipos.extend(['Serie', 'Tipo_Equipo', 'Estado_Registro'])
        valores_equipos.extend([serie, tipo_equipo, 'BORRADOR'])
        
        # Mapeo para Equipos
        mapeo_equipos = {
            'marca': 'Marca',
            'modelo': 'Modelo',
            'ubicacion': 'Ubicacion',
            'ubicacion_general': 'Ubicacion',
            'responsable': 'Responsable',
            'nombre_responsable': 'Responsable',
            'estado': 'Estado',
            'foto_url': 'foto_url',
            'placa': 'Placa',
            'placa_2014': 'Placa_2014',
            'placa_homologada': 'Placa_Homologada',
            'nombre_equipo': 'Nombre_Equipo'
        }
        
        for campo_front, campo_bd in mapeo_equipos.items():
            if campo_front in data and data[campo_front] not in [None, '']:
                valor = limpiar_valor(data[campo_front], campo_bd)
                if campo_bd not in campos_equipos:
                    campos_equipos.append(campo_bd)
                    valores_equipos.append(valor)
        
        # Insertar en Equipos
        placeholders = ['%s'] * len(campos_equipos)
        sql_equipos = f"INSERT INTO Equipos ({', '.join(campos_equipos)}) VALUES ({', '.join(placeholders)})"
        cursor.execute(sql_equipos, tuple(valores_equipos))
        print(f"✅ 1. Insertado en tabla Equipos ({len(campos_equipos)} campos)")
        
        # 📝 2. INSERTAR EN TABLA ESPECÍFICA CON MAPEOS COMPLETOS
        print(f"📝 2. Insertando en tabla específica para {tipo_equipo}")
        
        # Mapeo de tablas
        mapeo_tablas = {
            'PC': 'PC',
            'RADIO': 'Radios',
            'RADIOS_SEGURIDAD': 'Radios_Seguridad',
            'IMPRESORA': 'Impresoras',
            'MONITOR': 'Monitor',
            'UPS': 'Ups',
            'DECODIFICADOR': 'Decodificadores',
            'VARIOS': 'Varios',
            'CAMARA': 'Camaras',
            'NV_DVR': 'NV_DVR',
            'HUB_RECEPTOR_VIDEO': 'HUB',
            'RAICECOM': 'Raicecom',
            'ROUTER_INTERNET': 'ROUTER_INTERNET',
            'SWITCH': 'Switch',
            'TELEFONO': 'Telefonos',
            'TABLET': 'Tablets',
            'LECTOR_CODIGOS': 'Lector_Codigos'
        }
        
        tabla_especifica = mapeo_tablas.get(tipo_equipo)
        
        if tabla_especifica:
            try:
                # Obtener estructura de la tabla
                cursor.execute(f"DESCRIBE {tabla_especifica}")
                estructura_tabla = cursor.fetchall()
                columnas_tabla = [col['Field'] for col in estructura_tabla]
                
                print(f"📋 {tabla_especifica} tiene {len(columnas_tabla)} columnas")
                
                # ✅ MAPEOS COMPLETOS PARA CADA TIPO
                mapeos_por_tipo = {
                    # 🖥️ PC - EL MÁS COMPLETO
                    'PC': {
                        'serie': 'Serie',
                        'nombre_equipo': 'Nombre_Equipo',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'ip': 'IP',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'ubicacion_anterior': 'Ubicacion_Anterior',
                        'ubicacion_general': 'Ubicacion_General',
                        'placa': 'Placa',
                        'placa_2014': 'Placa_2014',
                        'placa_homologada': 'Placa_Homologada',
                        'usuario_red': 'Usuario_Red',
                        'usuario_red3': 'Usuario_Red3',
                        'correo': 'Correo',
                        'nombre_responsable': 'Nombre_Responsable',
                        'nombre_quien_entrega': 'Nombre_Quien_Entrega',
                        'area_dependiente': 'Area_Dependiente',
                        'dominio': 'Dominio',
                        'sistema_operativo': 'Sistema_Operativo',
                        'licencia_windows': 'Licencia_Windows',
                        'software_zeus': 'Software_Zeus',
                        'antivirus': 'Antivirus',
                        'office': 'Office',
                        'version': 'Version',
                        'version2': 'Version2',
                        'verificacion_antiv': 'Verificacion_AntiV',
                        'activado': 'Activado',
                        'activo': 'Activo',
                        'ram': 'Ram',
                        'disco_duro': 'Disco_Duro',
                        'tipo_disco': 'Tipo_Disco',
                        'procesador': 'Procesador',
                        'formato_entrega': 'Formato_Entrega',
                        'formato_traslado': 'Formato_Traslado',
                        'estado': 'Estado',
                        'novedad': 'Novedad',
                        'observaciones': 'Observaciones',
                        'verificado': 'Verificado',
                        'limpieza_temporales': 'Limpieza_Temporales',
                        'actualizacion_general': 'Actualizacion_General',
                        'actualizacion_antivirus': 'Actualizacion_Antivirus',
                        'fecha_inicio_garantia': 'Fecha_Inicio_Garantia',
                        'tiempo_garantia': 'Tiempo_Garantia',
                        'fin_garantia': 'Fin_Garantia',
                        'backup_claro': 'Backup_Claro'
                    },
                    
                    # 📻 RADIO GENERAL
                    'RADIO': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'nombre': 'Nombre',
                        'placa': 'Placa',
                        'para_revisar_placa': 'Para_Revisar_Placa',
                        'acta_entrega': 'Acta_Entrega',
                        'traslado': 'Traslado',
                        'nombre_responsable': 'Nombre_Responsable',
                        'ubicacion_general': 'Ubicacion_General',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'ubicacion_anterior': 'Ubicacion_Anterior',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'novedad': 'Novedad',
                        'observaciones': 'Observaciones',
                        'verificado_por_activos': 'Verificado_Por_Activos'
                    },
                    
                    # 🔒 RADIOS SEGURIDAD
                    'RADIOS_SEGURIDAD': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'ubicacion_general': 'Ubicacion_General',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 🖨️ IMPRESORAS
                    'IMPRESORA': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'nombre': 'Nombre',
                        'placa': 'Placa',
                        'placa_2014': 'Placa_2014',
                        'placa_homologada': 'Placa_Homologada',
                        'ip': 'IP',
                        'acta_entrega': 'Acta_Entrega',
                        'acta_traslado': 'Acta_Traslado',
                        'nombre_responsable': 'Nombre_Responsable',
                        'ubicacion_general': 'Ubicacion_General',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'ubicacion_anterior': 'Ubicacion_Anterior',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'novedad': 'Novedad',
                        'observaciones': 'Observaciones',
                        'verificado_por_activos': 'Verificado_Por_Activos'
                    },
                    
                    # 🖥️ MONITOR
                    'MONITOR': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'placa_2014': 'Placa_2014',
                        'placa_homologada': 'Placa_Homologada',
                        'nombre_responsable': 'Nombre_Responsable',
                        'ubicacion_general': 'Ubicacion_General',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'ubicacion_anterior': 'Ubicacion_Anterior',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'novedad': 'Novedad',
                        'observaciones': 'Observaciones',
                        'verificado_por_activos': 'Verificado'
                    },
                    
                    # 🔌 UPS
                    'UPS': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'placa_2014': 'Placa_2014',
                        'placa_homologada': 'Placa_Homologada',
                        'cabidades': 'Cabidades',
                        'nombre_responsable': 'Nombre_Responsable',
                        'ubicacion_general': 'Ubicacion_General',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'ubicacion_anterior': 'Ubicacion_Anterior',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'novedad': 'Novedad',
                        'observaciones': 'Observaciones',
                        'verificado': 'Verificado',
                        'acta_entrega': 'Acta_Entrega'
                    },
                    
                    # 📺 DECODIFICADOR
                    'DECODIFICADOR': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'numero_tarjeta': 'Numero_Tatjeta',
                        'id': 'ID',
                        'suscripcion': 'Suscripcion',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 🎯 VARIOS
                    'VARIOS': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'ip': 'IP',
                        'dependencia': 'Dependencia',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 📹 CAMARAS
                    'CAMARA': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'ip': 'IP',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 📼 NV_DVR
                    'NV_DVR': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'ip': 'IP',
                        'dependencia': 'Dependencias',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 🔗 HUB_RECEPTOR_VIDEO
                    'HUB_RECEPTOR_VIDEO': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'ip': 'IP',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 🌐 RAICECOM
                    'RAICECOM': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'ip': 'IP',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 🌐 ROUTER_INTERNET
                    'ROUTER_INTERNET': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'ip': 'IP',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 🔌 SWITCH
                    'SWITCH': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'placa_homologada': 'Placa_Homologada',
                        'ip': 'IP',
                        'sistema_operativo': 'Sistema_Operativo',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'verificado': 'Verificado',
                        'novedad': 'Novedad'
                    },
                    
                    # 📞 TELEFONOS
                    'TELEFONO': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'placa_2014': 'Placa_2014',
                        'ip': 'IP',
                        'nombre_responsable': 'Nombre_Responsable',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 📱 TABLETS
                    'TABLET': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'nombre': 'Nombre',
                        'placa': 'Placa',
                        'placa_homologada': 'Placa_Homologada',
                        'ip': 'IP',
                        'imei': 'Imei',
                        'ram': 'Ram',
                        'disco_duro': 'Disco_Duro',
                        'tipo_disco': 'Tipo_Disco',
                        'sistema_operativo': 'Sistema_Operativo',
                        'licencia_windows': 'Licencia_Windows',
                        'software': 'Software',
                        'office': 'Office',
                        'version': 'Version',
                        'antivirus': 'Antivirus',
                        'nombre_responsable': 'Nombre_Responsable',
                        'ubicacion_general': 'Ubicacion_General',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad',
                        'verificado_por_activos': 'Verificado_Por_Activos'
                    },
                    
                    # 📊 LECTOR_CODIGOS
                    'LECTOR_CODIGOS': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'acta_entrega': 'Acta_Entrega',
                        'traslado': 'Traslado',
                        'nombre_responsable': 'Nombre_Responsable',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'observaciones': 'Observaciones',
                        'verificado_por_activos': 'Verificado_Por_Activos',
                        'novedad': 'Novedad'
                    }
                }
                
                # Seleccionar mapeo según tipo
                mapeo_usar = mapeos_por_tipo.get(tipo_equipo, {})
                
                # Preparar campos para la tabla específica
                campos_especificos = []
                valores_especificos = []
                
                # Agregar campos que existen en la tabla y en los datos
                for campo_frontend, campo_bd in mapeo_usar.items():
                    if (campo_bd in columnas_tabla and 
                        campo_frontend in data and 
                        data[campo_frontend] not in [None, '']):
                        
                        valor = limpiar_valor(data[campo_frontend], campo_bd)
                        campos_especificos.append(campo_bd)
                        valores_especificos.append(valor)
                
                print(f"📊 Campos para {tabla_especifica}: {len(campos_especificos)} campos")
                
                if campos_especificos:
                    placeholders = ['%s'] * len(campos_especificos)
                    sql = f"INSERT INTO {tabla_especifica} ({', '.join(campos_especificos)}) VALUES ({', '.join(placeholders)})"
                    
                    cursor.execute(sql, tuple(valores_especificos))
                    print(f"✅ 2. Insertado en {tabla_especifica} ({len(campos_especificos)} campos)")
                else:
                    # Insertar solo Serie si la tabla lo requiere
                    if 'Serie' in columnas_tabla:
                        cursor.execute(f"INSERT INTO {tabla_especifica} (Serie) VALUES (%s)", (serie,))
                        print(f"✅ 2. Insertado solo Serie en {tabla_especifica}")
                
            except Exception as e:
                print(f"⚠️  Error insertando en {tabla_especifica}: {str(e)}")
                import traceback
                traceback.print_exc()
        
        # ✅ Confirmar transacción
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            "success": True,
            "message": f"Equipo {serie} registrado exitosamente",
            "serie": serie,
            "tipo_equipo": tipo_equipo,
            "campos_guardados": len(campos_especificos) if 'campos_especificos' in locals() else 0
        }), 201
        
    except Exception as e:
        print(f"❌ ERROR en registro universal: {str(e)}")
        import traceback
        traceback.print_exc()
        
        # Revertir cambios si hay error
        try:
            if 'conn' in locals() and conn:
                conn.rollback()
                if 'cursor' in locals():
                    cursor.close()
                conn.close()
        except:
            pass
        
        return jsonify({
            "error": f"Error al registrar equipo: {str(e)}"
        }), 500

# 🔧 FUNCIÓN AUXILIAR PARA LIMPIAR VALORES
def limpiar_valor(valor, campo):
    """Limpia valores antes de insertar en BD"""
    if valor is None:
        return None
    
    if isinstance(valor, str):
        valor = valor.strip()
        
        # Limpiar emojis del estado
        if campo in ['Estado', 'estado']:
            emojis = ['🟢', '⚫', '🟡', '🟣', '🔴', '🟠', '🔵', '🟤', '⚪', '✅', '❌', '🚩', '🔧']
            for emoji in emojis:
                valor = valor.replace(emoji, '')
            valor = valor.strip()
            
            # Normalizar valores de estado
            estado_upper = valor.upper()
            if 'MANTENIMENTO' in estado_upper or 'MANTENIMIENTO' in estado_upper:
                return 'MANTENIMIENTO'
            elif 'ACTIVO' in estado_upper:
                return 'ACTIVO'
            elif 'INACTIVO' in estado_upper:
                return 'INACTIVO'
            elif 'BAJA' in estado_upper:
                return 'BAJA'
            elif 'PENDIENTE' in estado_upper:
                return 'PENDIENTE'
        
        # Convertir booleanos a SI/NO
        if campo in ['Formato_Entrega', 'Formato_Traslado', 'Activado', 'Activo', 'Backup_Claro', 
                     'Acta_Entrega', 'Acta_Traslado', 'Dominio']:
            if valor.upper() in ['SI', 'YES', 'TRUE', '1']:
                return 'SI'
            elif valor.upper() in ['NO', 'FALSE', '0']:
                return 'NO'
    
    return valor

#----------------------------------------------------------------------------------------------------------

#==========================================================================================================
# ENDPOINT PARA EDICIÓN UNIVERSAL DE EQUIPOS
#==========================================================================================================


@api_blueprint.route('/equipos/editar-universal', methods=['PUT'])
def editar_equipo_universal():
    """
    Endpoint para editar CUALQUIER tipo de equipo con TODOS sus campos.
    """
    try:
        data = request.json
        print("📦 EDICIÓN UNIVERSAL - Datos recibidos:", json.dumps(data, indent=2))
        
        if not data:
            return jsonify({"error": "No se recibieron datos JSON"}), 400
        
        # Validar campos mínimos
        if not data.get('serie'):
            return jsonify({"error": "El campo 'serie' es obligatorio"}), 400
        if not data.get('tipo_equipo'):
            return jsonify({"error": "El campo 'tipo_equipo' es obligatorio"}), 400
        
        serie = data.get('serie')
        tipo_equipo = data.get('tipo_equipo').upper()
        
        # 🔍 Verificar si el equipo existe
        from db.connection import get_connection
        conn = get_connection()
        if not conn:
            return jsonify({"error": "No se pudo conectar a la base de datos"}), 500
        
        cursor = conn.cursor(dictionary=True)
        
        # Verificar existencia
        cursor.execute("SELECT COUNT(*) as count FROM Equipos WHERE Serie = %s", (serie,))
        existe = cursor.fetchone()['count'] > 0
        
        if not existe:
            cursor.close()
            conn.close()
            return jsonify({"error": f"No existe un equipo con la serie {serie}"}), 404
        
        print(f"🔄 Iniciando edición para {serie} - {tipo_equipo}")
        
        # 📝 1. ACTUALIZAR TABLA PRINCIPAL (Equipos)
        print(f"📝 1. Actualizando tabla Equipos: {serie}")
        
        # Mapeo para Equipos
        mapeo_equipos = {
            'marca': 'Marca',
            'modelo': 'Modelo',
            'ubicacion': 'Ubicacion',
            'ubicacion_general': 'Ubicacion',
            'responsable': 'Responsable',
            'nombre_responsable': 'Responsable',
            'estado': 'Estado',
            'foto_url': 'foto_url',
            'placa': 'Placa',
            'placa_2014': 'Placa_2014',
            'placa_homologada': 'Placa_Homologada',
            'nombre_equipo': 'Nombre_Equipo',
            'tipo_equipo': 'Tipo_Equipo'
        }
        
        # Preparar SET para Equipos
        set_equipos = []
        valores_equipos = []
        
        for campo_front, campo_bd in mapeo_equipos.items():
            if campo_front in data:
                valor = limpiar_valor(data[campo_front], campo_bd)
                if valor is not None:
                    set_equipos.append(f"{campo_bd} = %s")
                    valores_equipos.append(valor)
        
        # Agregar actualización de estado de registro
        set_equipos.append("Estado_Registro = 'COMPLETO'")
        
        if set_equipos:
            valores_equipos.append(serie)  # Para el WHERE
            sql_equipos = f"UPDATE Equipos SET {', '.join(set_equipos)} WHERE Serie = %s"
            cursor.execute(sql_equipos, tuple(valores_equipos))
            print(f"✅ 1. Actualizada tabla Equipos ({len(set_equipos)} campos)")
        
        # 📝 2. ACTUALIZAR TABLA ESPECÍFICA
        print(f"📝 2. Actualizando tabla específica para {tipo_equipo}")
        
        # Mapeo de tablas (el mismo que en registro)
        mapeo_tablas = {
            'PC': 'PC',
            'RADIO': 'Radios',
            'RADIOS_SEGURIDAD': 'Radios_Seguridad',
            'IMPRESORA': 'Impresoras',
            'MONITOR': 'Monitor',
            'UPS': 'Ups',
            'DECODIFICADOR': 'Decodificadores',
            'VARIOS': 'Varios',
            'CAMARA': 'Camaras',
            'NV_DVR': 'NV_DVR',
            'HUB_RECEPTOR_VIDEO': 'HUB',
            'RAICECOM': 'Raicecom',
            'ROUTER_INTERNET': 'ROUTER_INTERNET',
            'SWITCH': 'Switch',
            'TELEFONO': 'Telefonos',
            'TABLET': 'Tablets',
            'LECTOR_CODIGOS': 'Lector_Codigos'
        }
        
        tabla_especifica = mapeo_tablas.get(tipo_equipo)
        
        if tabla_especifica:
            try:
                # Obtener estructura de la tabla
                cursor.execute(f"DESCRIBE {tabla_especifica}")
                estructura_tabla = cursor.fetchall()
                columnas_tabla = [col['Field'] for col in estructura_tabla]
                
                print(f"📋 {tabla_especifica} tiene {len(columnas_tabla)} columnas")
                
                # Usar el MISMO mapeo que en registro
                mapeos_por_tipo = {
                    # 🖥️ PC
                    'PC': {
                        'serie': 'Serie',
                        'nombre_equipo': 'Nombre_Equipo',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'ip': 'IP',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'ubicacion_anterior': 'Ubicacion_Anterior',
                        'ubicacion_general': 'Ubicacion_General',
                        'placa': 'Placa',
                        'placa_2014': 'Placa_2014',
                        'placa_homologada': 'Placa_Homologada',
                        'usuario_red': 'Usuario_Red',
                        'usuario_red3': 'Usuario_Red3',
                        'correo': 'Correo',
                        'nombre_responsable': 'Nombre_Responsable',
                        'nombre_quien_entrega': 'Nombre_Quien_Entrega',
                        'area_dependiente': 'Area_Dependiente',
                        'dominio': 'Dominio',
                        'sistema_operativo': 'Sistema_Operativo',
                        'licencia_windows': 'Licencia_Windows',
                        'software_zeus': 'Software_Zeus',
                        'antivirus': 'Antivirus',
                        'office': 'Office',
                        'version': 'Version',
                        'version2': 'Version2',
                        'verificacion_antiv': 'Verificacion_AntiV',
                        'activado': 'Activado',
                        'activo': 'Activo',
                        'ram': 'Ram',
                        'disco_duro': 'Disco_Duro',
                        'tipo_disco': 'Tipo_Disco',
                        'procesador': 'Procesador',
                        'formato_entrega': 'Formato_Entrega',
                        'formato_traslado': 'Formato_Traslado',
                        'estado': 'Estado',
                        'novedad': 'Novedad',
                        'observaciones': 'Observaciones',
                        'verificado': 'Verificado',
                        'limpieza_temporales': 'Limpieza_Temporales',
                        'actualizacion_general': 'Actualizacion_General',
                        'actualizacion_antivirus': 'Actualizacion_Antivirus',
                        'fecha_inicio_garantia': 'Fecha_Inicio_Garantia',
                        'tiempo_garantia': 'Tiempo_Garantia',
                        'fin_garantia': 'Fin_Garantia',
                        'backup_claro': 'Backup_Claro'
                    },
                    
                    # 📻 RADIO GENERAL
                    'RADIO': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'nombre': 'Nombre',
                        'placa': 'Placa',
                        'para_revisar_placa': 'Para_Revisar_Placa',
                        'acta_entrega': 'Acta_Entrega',
                        'traslado': 'Traslado',
                        'nombre_responsable': 'Nombre_Responsable',
                        'ubicacion_general': 'Ubicacion_General',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'ubicacion_anterior': 'Ubicacion_Anterior',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'novedad': 'Novedad',
                        'observaciones': 'Observaciones',
                        'verificado_por_activos': 'Verificado_Por_Activos'
                    },
                    
                    # 🔒 RADIOS SEGURIDAD
                    'RADIOS_SEGURIDAD': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'ubicacion_general': 'Ubicacion_General',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 🖨️ IMPRESORAS
                    'IMPRESORA': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'nombre': 'Nombre',
                        'placa': 'Placa',
                        'placa_2014': 'Placa_2014',
                        'placa_homologada': 'Placa_Homologada',
                        'ip': 'IP',
                        'acta_entrega': 'Acta_Entrega',
                        'acta_traslado': 'Acta_Traslado',
                        'nombre_responsable': 'Nombre_Responsable',
                        'ubicacion_general': 'Ubicacion_General',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'ubicacion_anterior': 'Ubicacion_Anterior',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'novedad': 'Novedad',
                        'observaciones': 'Observaciones',
                        'verificado_por_activos': 'Verificado_Por_Activos'
                    },
                    
                    # 🖥️ MONITOR
                    'MONITOR': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'placa_2014': 'Placa_2014',
                        'placa_homologada': 'Placa_Homologada',
                        'nombre_responsable': 'Nombre_Responsable',
                        'ubicacion_general': 'Ubicacion_General',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'ubicacion_anterior': 'Ubicacion_Anterior',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'novedad': 'Novedad',
                        'observaciones': 'Observaciones',
                        'verificado_por_activos': 'Verificado'
                    },
                    
                    # 🔌 UPS
                    'UPS': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'placa_2014': 'Placa_2014',
                        'placa_homologada': 'Placa_Homologada',
                        'cabidades': 'Cabidades',
                        'nombre_responsable': 'Nombre_Responsable',
                        'ubicacion_general': 'Ubicacion_General',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'ubicacion_anterior': 'Ubicacion_Anterior',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'novedad': 'Novedad',
                        'observaciones': 'Observaciones',
                        'verificado': 'Verificado',
                        'acta_entrega': 'Acta_Entrega'
                    },
                    
                    # 📺 DECODIFICADOR
                    'DECODIFICADOR': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'numero_tarjeta': 'Numero_Tatjeta',
                        'id': 'ID',
                        'suscripcion': 'Suscripcion',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 🎯 VARIOS
                    'VARIOS': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'ip': 'IP',
                        'dependencia': 'Dependencia',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 📹 CAMARAS
                    'CAMARA': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'ip': 'IP',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 📼 NV_DVR
                    'NV_DVR': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'ip': 'IP',
                        'dependencia': 'Dependencias',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 🔗 HUB_RECEPTOR_VIDEO
                    'HUB_RECEPTOR_VIDEO': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'ip': 'IP',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 🌐 RAICECOM
                    'RAICECOM': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'ip': 'IP',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 🌐 ROUTER_INTERNET
                    'ROUTER_INTERNET': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'ip': 'IP',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 🔌 SWITCH
                    'SWITCH': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'placa_homologada': 'Placa_Homologada',
                        'ip': 'IP',
                        'sistema_operativo': 'Sistema_Operativo',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'observaciones': 'Observaciones',
                        'verificado': 'Verificado',
                        'novedad': 'Novedad'
                    },
                    
                    # 📞 TELEFONOS
                    'TELEFONO': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'placa_2014': 'Placa_2014',
                        'ip': 'IP',
                        'nombre_responsable': 'Nombre_Responsable',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad'
                    },
                    
                    # 📱 TABLETS
                    'TABLET': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'nombre': 'Nombre',
                        'placa': 'Placa',
                        'placa_homologada': 'Placa_Homologada',
                        'ip': 'IP',
                        'imei': 'Imei',
                        'ram': 'Ram',
                        'disco_duro': 'Disco_Duro',
                        'tipo_disco': 'Tipo_Disco',
                        'sistema_operativo': 'Sistema_Operativo',
                        'licencia_windows': 'Licencia_Windows',
                        'software': 'Software',
                        'office': 'Office',
                        'version': 'Version',
                        'antivirus': 'Antivirus',
                        'nombre_responsable': 'Nombre_Responsable',
                        'ubicacion_general': 'Ubicacion_General',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'observaciones': 'Observaciones',
                        'novedad': 'Novedad',
                        'verificado_por_activos': 'Verificado_Por_Activos'
                    },
                    
                    # 📊 LECTOR_CODIGOS
                    'LECTOR_CODIGOS': {
                        'serie': 'Serie',
                        'tipo_equipo': 'Tipo_Equipo',
                        'marca': 'Marca',
                        'modelo': 'Modelo',
                        'placa': 'Placa',
                        'acta_entrega': 'Acta_Entrega',
                        'traslado': 'Traslado',
                        'nombre_responsable': 'Nombre_Responsable',
                        'ubicacion_general': 'Ubicacion',
                        'ubicacion_especifica': 'Ubicacion_Especifica',
                        'area_dependiente': 'Area_Dependiente',
                        'estado': 'Estado',
                        'observaciones': 'Observaciones',
                        'verificado_por_activos': 'Verificado_Por_Activos',
                        'novedad': 'Novedad'
                    }
                }
                
                # Seleccionar mapeo según tipo
                mapeo_usar = mapeos_por_tipo.get(tipo_equipo, {})
                
                # Preparar SET para la tabla específica
                set_especifico = []
                valores_especifico = []
                
                # Solo campos que existen en la tabla
                for campo_frontend, campo_bd in mapeo_usar.items():
                    if campo_bd in columnas_tabla and campo_frontend in data:
                        valor = limpiar_valor(data[campo_frontend], campo_bd)
                        if valor is not None:
                            set_especifico.append(f"{campo_bd} = %s")
                            valores_especifico.append(valor)
                
                print(f"📊 Campos para actualizar en {tabla_especifica}: {len(set_especifico)} campos")
                
                if set_especifico:
                    valores_especifico.append(serie)  # Para el WHERE
                    sql_especifico = f"UPDATE {tabla_especifica} SET {', '.join(set_especifico)} WHERE Serie = %s"
                    cursor.execute(sql_especifico, tuple(valores_especifico))
                    print(f"✅ 2. Actualizada {tabla_especifica} ({len(set_especifico)} campos)")
                else:
                    print(f"ℹ️  No hay campos específicos para actualizar en {tabla_especifica}")
                    
            except Exception as e:
                print(f"⚠️  Error actualizando {tabla_especifica}: {str(e)}")
                import traceback
                traceback.print_exc()
        
        # ✅ Confirmar transacción
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            "success": True,
            "message": f"Equipo {serie} actualizado exitosamente",
            "serie": serie,
            "tipo_equipo": tipo_equipo,
            "campos_actualizados": len(set_equipos) + len(set_especifico) if 'set_especifico' in locals() else len(set_equipos)
        }), 200
        
    except Exception as e:
        print(f"❌ ERROR en edición universal: {str(e)}")
        import traceback
        traceback.print_exc()
        
        # Revertir cambios si hay error
        try:
            if 'conn' in locals() and conn:
                conn.rollback()
                if 'cursor' in locals():
                    cursor.close()
                conn.close()
        except:
            pass
        
        return jsonify({
            "error": f"Error al actualizar equipo: {str(e)}"
        }), 500