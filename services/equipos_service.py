from db.connection import execute_query, execute_procedure
from models.equipo import Equipo

# Diccionario que relaciona categorías con listas de subtipos de equipos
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

# Diccionario que mapea categorías a procedimientos almacenados para completar registros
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

def get_categoria_por_subtipo(tipo_equipo_especifico):
    """Recibe el nombre específico de tipo de equipo y devuelve la categoría principal
       a la que pertenece usando MAPEO_CATEGORIAS.
       Retorna None si no encuentra ninguna categoría válida."""
    for categoria, subtipos in MAPEO_CATEGORIAS.items():
        if tipo_equipo_especifico in subtipos:
            return categoria
    return None


def registro_rapido_equipo(data):
    """Registra un equipo con datos básicos en la tabla Equipos.
       Valida usando el modelo Equipo y realiza inserción directa SQL.
       Recibe un diccionario con datos.
       Devuelve diccionario con mensaje de éxito o error."""
    
    # Crear objeto Equipo con datos del request
    equipo = Equipo(
        serie=data.get('serie'),
        tipo_equipo=data.get('tipo_equipo'),
        marca=data.get('marca'),
        modelo=data.get('modelo'),
        ubicacion=data.get('ubicacion')
    )
    
    # Validar datos mínimos obligatorios
    try:
        equipo.validar()
    except ValueError as e:
        return {"error": str(e)}
    
    # Insertar en base de datos
    sql = "INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion) VALUES (%s, %s, %s, %s, %s)"
    success = execute_query(sql, (equipo.serie, equipo.tipo_equipo, equipo.marca, equipo.modelo, equipo.ubicacion))
    
    if success:
        return {"message": "Equipo registrado exitosamente"}
    else:
        return {"error": "Error al insertar equipo"}


def completar_registro(tipo_equipo_especifico, datos_detallados):
    """Completa el registro de un equipo llamando al procedimiento almacenado correspondiente.
       Usa get_categoria_por_subtipo para identificar el nombre del procedimiento.
       'datos_detallados' debe ser una lista o tupla con los parámetros necesarios por el SP.
       Devuelve resultados o mensaje de error."""

    categoria = get_categoria_por_subtipo(tipo_equipo_especifico)
    if not categoria:
        return {"error": f"Tipo de equipo '{tipo_equipo_especifico}' no soportado para completar registro."}

    nombre_sp = PROCEDIMIENTOS_COMPLETAR.get(categoria)
    if not nombre_sp:
        return {"error": f"No hay procedimiento almacenado definido para categoría '{categoria}'."}
    
    resultados = execute_procedure(nombre_sp, datos_detallados)
    if resultados is None:
        return {"error": f"Error al ejecutar el procedimiento almacenado '{nombre_sp}'."}
    return {"message": "Registro completado exitosamente.", "resultados": resultados}

#-----------------------------------------------------------------------------------------------------------------------

# --- Funciones adicionales para todos los procedimientos almacenados ---

def buscar_equipo(serie=None, placa=None, placa_homologada=None, placa_2014=None):
    resultados = execute_procedure('SP_BuscarEquipo', (serie, placa, placa_homologada, placa_2014))
    return resultados

def mover_equipo(serie, nueva_ubicacion, responsable):
    success = execute_procedure('SP_MoverEquipo', (serie, nueva_ubicacion, responsable))
    if success:
        return {"message": "Equipo movido exitosamente"}
    return {"error": "Error al mover equipo"}

def registrar_baja_equipo(serie, fecha_baja, equipo_reemplazo):
    success = execute_procedure('SP_RegistrarBajaEquipo', (serie, fecha_baja, equipo_reemplazo))
    if success:
        return {"message": "Baja registrada correctamente"}
    return {"error": "Error al registrar baja"}

def listar_equipos_activos():
    resultados = execute_procedure('SP_EquiposActivos', ())
    return resultados

def listar_equipos_baja():
    resultados = execute_procedure('SP_EquiposBaja', ())
    return resultados

def exportar_equipos_activos():
    resultados = execute_procedure('SP_ExportarEquiposActivos', ())
    return resultados

def buscar_equipos_avanzado(tipo_equipo=None, marca=None, ubicacion=None, estado=None):
    resultados = execute_procedure('SP_BuscarEquiposAvanzado', (tipo_equipo, marca, ubicacion, estado))
    return resultados

def detalle_equipo_por_serie(serie):
    resultados = execute_procedure('SP_EquipoDetallePorSerie', (serie,))
    return resultados

