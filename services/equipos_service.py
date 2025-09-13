# En este módulo centralizamos la lógica de negocio asociada a los equipos,
# incluyendo llamadas a procedimientos almacenados y validaciones.

from db.connection import execute_query, execute_procedure, get_connection
from models.equipo import Equipo

# Diccionario que asocia categorías principales con subtipos específicos
MAPEO_CATEGORIAS = {
    'PC': ['TODO EN UNO', 'CPU', 'CPU MINI PC', 'PORTATIL', 'ESCRITORIO', 'CPU NUC', 'SERVIDOR', 'PENDIENTE'],
    'RADIO': ['RADIO'],
    'RADIO SEGURIDAD': ['RADIO SEGURIDAD'],
    'IMPRESORA': ['IMPRESORA TERMICA', 'IMPRESORA MATRICIAL', 'IMPRESORA MULTIFUNCIONAL', 'IMPRESORA DE ETIQUETAS', 'IMPRESORA FOTOGRAFICA ECO TANK'],
    'MONITOR': ['MONITOR', 'MONITOR / TELEVISOR', 'MONITOR INDUSTRIAL'],
    'UPS': ['UPS', 'BANCO DE BATERIAS UPS'],
    'DECODIFICADOR': ['DECODIFICADOR'],
    'VARIOS': ['ANTENA', 'BOCINA', 'RECONOCIMIENTO FACIAL', 'TECLADO LCD WIRED', 'SISTEMA METEOROLOGICO', 'MAQUINA PLASTIFICADORA', 'VARIOS'],
    'CAMARA': ['CAMARA', 'CAMARA / MINIDOMO'],
    'NV_DVR': ['DVR', 'NVR'],
    'HUB': ['HUB RECEPTOR VIDEO'],
    'RAICECOM': ['RAICECOM'],
    'ROUTER_INTERNET': ['FIREWALL', 'ROUTER', 'ACCESS POINT'],
    'SWITCH': ['SWITCH'],
    'TELEFONO': ['TELEFONO'],
    'TABLETS': ['TABLET'],
    'LECTOR_CODIGOS': ['LECTOR DE CODIGOS']
}

# Diccionario que asocia las categorías con sus correspondientes procedimientos almacenados
PROCEDIMIENTOS_COMPLETAR = {
    'PC': 'SP_CompletarPC',
    'RADIO': 'SP_CompletarRadios',
    'RADIO SEGURIDAD': 'SP_CompletarRadiosSeguridad',
    'IMPRESORA': 'SP_CompletarImpresoras',
    'MONITOR': 'SP_CompletarMonitores',
    'UPS': 'SP_CompletarUPS',
    'DECODIFICADOR': 'SP_CompletarDecodificadores',
    'VARIOS': 'SP_CompletarVarios',
    'CAMARA': 'SP_CompletarCamaras',
    'NV_DVR': 'SP_CompletarNVDVR',
    'HUB': 'SP_CompletarHUB',
    'RAICECOM': 'SP_CompletarRaicecom',
    'ROUTER_INTERNET': 'SP_CompletarROUTER_INTERNET',
    'SWITCH': 'SP_CompletarSwitch',
    'TELEFONO': 'SP_CompletarTelefono',
    'TABLETS': 'SP_CompletarTablets',
    'LECTOR_CODIGOS': 'SP_CompletarLectorCodigos'
}

#---------------------------------------------------------------------------------------------------------------

def get_categoria_por_subtipo(tipo_equipo_especifico):
    """Recibe un tipo específico de equipo y devuelve la categoría principal a la que pertenece.
       Retorna None si no se encuentra una categoría válida."""
    for categoria, subtipos in MAPEO_CATEGORIAS.items():
        if tipo_equipo_especifico in subtipos:
            return categoria
    return None

#---------------------------------------------------------------------------------------------------------------

def registro_rapido_equipo(data):
    """Registra un equipo con datos básicos en la tabla Equipos.
       Valida los datos básicos usando el modelo Equipo.
       Recibe un diccionario con los datos y retorna un mensaje de éxito o error."""
    equipo = Equipo(
        serie=data.get('serie'),
        tipo_equipo=data.get('tipo_equipo'),
        marca=data.get('marca'),
        modelo=data.get('modelo'),
        ubicacion=data.get('ubicacion'),
        foto_url=data.get('foto_url')  # Nuevo campo
    )
    try:
        # Validamos los campos obligatorios y reglas de negocio con el método validar()
        equipo.validar()
    except ValueError as e:
        # Si falla la validación, retornamos el error
        return {"error": str(e)}

    # Sentencia SQL para insertar un equipo nuevo en la base de datos
    sql = "INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, foto_url) VALUES (%s, %s, %s, %s, %s, %s)"
    success = execute_query(sql, (equipo.serie, equipo.tipo_equipo, equipo.marca, equipo.modelo, equipo.ubicacion, equipo.foto_url))

    if success:
        return {"message": "Equipo registrado exitosamente"}
    else:
        return {"error": "Error al insertar equipo"}


def guardar_equipo(equipo):
    """Guarda un equipo en la base de datos incluyendo el campo foto_url"""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        sql = """
        INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, foto_url)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        valores = (
            equipo.serie,
            equipo.tipo_equipo,
            equipo.marca,
            equipo.modelo,
            equipo.ubicacion,
            equipo.foto_url
        )
        cursor.execute(sql, valores)
        conn.commit()
        cursor.close()
        return equipo.to_dict()
    except Exception as e:
        conn.rollback()
        print(f"Error guardando equipo: {e}")
        return {"error": str(e)}


def actualizar_equipo(serie, ubicacion, responsable, foto_url=None):
    """Actualiza ubicación, responsable y foto_url en tabla Equipos por número de serie"""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        sql = """
        UPDATE Equipos
        SET Ubicacion=%s, Responsable=%s, foto_url=%s
        WHERE Serie=%s
        """
        cursor.execute(sql, (ubicacion, responsable, foto_url, serie))
        conn.commit()
        cursor.close()
        return {"mensaje": f"Equipo {serie} actualizado"}
    except Exception as e:
        conn.rollback()
        print(f"Error actualizando equipo: {e}")
        return {"error": str(e)}


def completar_registro(tipo_equipo_especifico, datos_detallados):
    """Completa el registro de un equipo llamando al procedimiento almacenado correspondiente.
    Identifica el procedimiento con get_categoria_por_subtipo y ejecuta con los parametros dados."""
    categoria = get_categoria_por_subtipo(tipo_equipo_especifico)
    if not categoria:
        return {"error": f"Tipo de equipo '{tipo_equipo_especifico}' no soportado para completar registro."}

    nombre_sp = PROCEDIMIENTOS_COMPLETAR.get(categoria)
    if not nombre_sp:
        return {"error": f"No hay procedimiento almacenado definido para categoría '{categoria}'."}

    # Ejecuta el procedimiento almacenado con los datos indicados
    resultados = execute_procedure(nombre_sp, datos_detallados)
    if resultados is None:
        return {"error": f"Error al ejecutar el procedimiento almacenado '{nombre_sp}'."}
    return {"message": "Registro completado exitosamente.", "resultados": resultados}

#----------------------------------------------------------------------------------------------------------------

# Funciones adicionales para manipulación de equipos usando procedimientos almacenados

"""Buscar equipo(s) por distintos parámetros usando procedimiento almacenado."""
def buscar_equipo(serie=None, placa=None, placa_homologada=None, placa_2014=None):
    resultados = execute_procedure('SP_BuscarEquipo', (serie, placa, placa_homologada, placa_2014))
    return resultados


"""Actualiza la ubicación y responsable de un equipo con el procedimiento almacenado."""
def mover_equipo(serie, nueva_ubicacion, responsable):
    success = execute_procedure('SP_MoverEquipo', (serie, nueva_ubicacion, responsable))
    if success:
        return {"message": "Equipo movido exitosamente"}
    return {"error": "Error al mover equipo"}


"""Registra la baja de un equipo con fecha y posible equipo de reemplazo."""
def registrar_baja_equipo(serie, fecha_baja, equipo_reemplazo):
    success = execute_procedure('SP_RegistrarBajaEquipo', (serie, fecha_baja, equipo_reemplazo))
    if success:
        return {"message": "Baja registrada correctamente"}
    return {"error": "Error al registrar baja"}


"""Retorna la lista de equipos activos usando procedimiento almacenado."""
def listar_equipos_activos():
    resultados = execute_procedure('SP_EquiposActivos', ())
    return resultados


"""Retorna la lista de equipos dados de baja usando procedimiento almacenado."""
def listar_equipos_baja():
    resultados = execute_procedure('SP_EquiposBaja', ())
    return resultados


"""Exporta la lista de equipos activos, para generar reportes o archivos."""
def exportar_equipos_activos():
    resultados = execute_procedure('SP_ExportarEquiposActivos', ())
    return resultados


"""Realiza búsqueda avanzada de equipos con filtros opcionales."""
def buscar_equipos_avanzado(tipo_equipo=None, marca=None, ubicacion=None, estado=None):
    resultados = execute_procedure('SP_BuscarEquiposAvanzado', (tipo_equipo, marca, ubicacion, estado))
    return resultados


"""Retorna los detalles completos de un equipo dado su número de serie"""
def detalle_equipo_por_serie(serie):
    resultados = execute_procedure('SP_EquipoDetallePorSerie', (serie,))
    return resultados

"""Retorna la lista de equipos asignados a un responsable específico."""
def buscar_equipos_por_responsable(responsable):
    resultados = execute_procedure('SP_EquiposPorResponsable', (responsable,))
    return resultados
