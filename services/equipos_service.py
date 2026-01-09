# En este módulo centralizamos la lógica de negocio asociada a los equipos,
# incluyendo llamadas a procedimientos almacenados y validaciones.

from db.connection import execute_query, execute_procedure, get_connection
from models.equipo import Equipo
from utils.categorias import CATEGORIAS_Y_SUBTIPOS, PROCEDIMIENTOS_COMPLETAR
from mysql.connector import Error

# ---------------------------------------------------------------------------------------------------------------

def get_categoria_por_subtipo(tipo_equipo_especifico):
    """
    Recibe un tipo específico de equipo y devuelve la categoría principal a la que pertenece.
    Retorna None si no se encuentra una categoría válida.
    """
    for categoria, subtipos in CATEGORIAS_Y_SUBTIPOS.items():
        if tipo_equipo_especifico in subtipos:
            return categoria
    return None

# ---------------------------------------------------------------------------------------------------------------

def registro_rapido_equipo(data):
    """
    Registra un equipo con datos básicos en la tabla Equipos.
    Valida los datos básicos usando el modelo Equipo.
    Recibe un diccionario con los datos y retorna un mensaje de éxito o error.
    """
    equipo = Equipo(
        serie=data.get('serie'),
        tipo_equipo=data.get('tipo_equipo'),
        marca=data.get('marca'),
        modelo=data.get('modelo'),
        ubicacion=data.get('ubicacion'),
        foto_url=data.get('foto_url')
    )
    try:
        # Validamos los campos obligatorios y reglas de negocio con el método validar()
        equipo.validar()
    except ValueError as e:
        # Si falla la validación, retornamos el error
        return {"error": str(e)}

    # Usamos la función unificada guardar_equipo
    resultado = guardar_equipo(equipo)
    
    if "error" in resultado:
        return {"error": resultado["error"]}
    else:
        return {"message": "Equipo registrado exitosamente"}

# ---------------------------------------------------------------------------------------------------------------

def guardar_equipo(equipo):
    """Guarda un equipo en la base de datos usando execute_query para consistencia."""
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
    
    success = execute_query(sql, valores)
    
    if success:
        return equipo.to_dict()
    else:
        return {"error": "Error al guardar equipo en la base de datos"}

# ---------------------------------------------------------------------------------------------------------------

def actualizar_equipo(serie, ubicacion, responsable, foto_url=None):
    """Actualiza ubicación, responsable y foto_url en tabla Equipos por número de serie."""
    sql = """
    UPDATE Equipos
    SET Ubicacion=%s, Responsable=%s, foto_url=%s
    WHERE Serie=%s
    """
    
    success = execute_query(sql, (ubicacion, responsable, foto_url, serie))
    
    if success:
        return {"mensaje": f"Equipo {serie} actualizado exitosamente"}
    else:
        return {"error": f"Error al actualizar equipo {serie}"}

# ---------------------------------------------------------------------------------------------------------------

def completar_registro(tipo_equipo_especifico, datos_detallados):
    """
    Completa el registro de un equipo llamando al procedimiento almacenado correspondiente.
    Identifica el procedimiento con get_categoria_por_subtipo y ejecuta con los parametros dados.
    """
    categoria = get_categoria_por_subtipo(tipo_equipo_especifico)
    if not categoria:
        return {"error": f"Tipo de equipo '{tipo_equipo_especifico}' no soportado para completar registro."}

    nombre_sp = PROCEDIMIENTOS_COMPLETAR.get(categoria)
    if not nombre_sp:
        return {"error": f"No hay procedimiento almacenado definido para categoría '{categoria}'."}

    # Convertir datos_detallados a tupla si es una lista
    if isinstance(datos_detallados, list):
        params = tuple(datos_detallados)
    else:
        params = (datos_detallados,)

    # Ejecuta el procedimiento almacenado con los datos indicados
    resultados = execute_procedure(nombre_sp, params)
    if resultados is None:
        return {"error": f"Error al ejecutar el procedimiento almacenado '{nombre_sp}'."}
    
    return {"message": "Registro completado exitosamente.", "resultados": resultados}

# ---------------------------------------------------------------------------------------------------------------

def obtener_datos_tabla_hija(serie, tipo_equipo):
    """
    Obtiene datos específicos de la tabla hija de forma SEGURA
    con consultas específicas para cada tabla
    """
    if not tipo_equipo:
        return {}
        
    conn = get_connection()
    if not conn:
        return {}
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        tipo_upper = tipo_equipo.upper()
        
        # CONSULTAS ESPECÍFICAS Y SEGURAS PARA CADA TABLA
        if tipo_upper in ['PC', 'COMPUTADOR', 'COMPUTADORA']:
            query = "SELECT Observaciones, Ubicacion_Especifica, Nombre_Responsable, IP, Usuario_Red, Ram, Disco_Duro FROM PC WHERE Serie = %s"
        
        elif tipo_upper in ['RADIO', 'RADIOS']:
            query = "SELECT Observaciones, Ubicacion_Especifica, Nombre_Responsable, Acta_Entrega FROM Radios WHERE Serie = %s"
        
        elif tipo_upper in ['IMPRESORA', 'IMPRESORAS']:
            query = "SELECT Observaciones, Ubicacion_Especifica, Nombre_Responsable, IP FROM Impresoras WHERE Serie = %s"
        
        elif tipo_upper == 'MONITOR':
            query = "SELECT Observaciones, Ubicacion_Especifica, Nombre_Responsable FROM Monitor WHERE Serie = %s"
        
        elif tipo_upper in ['TABLET', 'TABLETS']:
            # ✅ TABLETS NO TIENE NOVEDAD - consulta segura
            query = "SELECT Observaciones, Ubicacion_Especifica, Nombre_Responsable, Imei, Ram, Disco_Duro FROM Tablets WHERE Serie = %s"
        
        elif tipo_upper in ['TELEFONO', 'TELEFONOS']:
            query = "SELECT Observaciones, Ubicacion_Especifica, Nombre_Responsable, IP FROM Telefonos WHERE Serie = %s"
        
        elif tipo_upper == 'UPS':
            query = "SELECT Observaciones, Ubicacion_Especifica, Nombre_Responsable, Cabidades FROM Ups WHERE Serie = %s"
        
        elif tipo_upper in ['CAMARA', 'CAMARAS']:
            # ✅ CAMARAS NO TIENE NOVEDAD en algunas versiones
            query = "SELECT Observaciones, Ubicacion_Especifica FROM Camaras WHERE Serie = %s"
        
        elif tipo_upper == 'SWITCH':
            query = "SELECT Observaciones, Ubicacion_Especifica, IP, Marca, Tipo_Equipo FROM Switch WHERE Serie = %s"
        
        else:
            # Para otras tablas, intentamos solo con Observaciones que es común
            try:
                query = f"SELECT Observaciones, Tipo_Equipo FROM {tipo_upper} WHERE Serie = %s"
            except:
                return {}
        
        cursor.execute(query, (serie,))
        datos = cursor.fetchone()
        
        return dict(datos) if datos else {}
        
    except Exception as e:
        print(f"⚠️  No se pudieron obtener datos de {tipo_equipo} para {serie}: {str(e)}")
        return {}
    finally:
        try:
            cursor.close()
        except:
            pass
        try:
            conn.close()
        except:
            pass

# ---------------------------------------------------------------------------------------------------------------

def determinar_tipo_real(row):
    """
    Determina el tipo real del equipo basado en múltiples criterios
    VERSIÓN CORREGIDA PARA RADIOS - CON LÓGICA MÁS ESTRICTA
    """
    # Obtener valores SEGUROS (evitar None)
    tipo_original = row.get('Tipo_Equipo')
    if tipo_original is None:
        tipo_original = ''
    tipo_original_upper = str(tipo_original).upper().strip()
    
    serie = row.get('Serie', '')
    
    # DIAGNÓSTICO solo para radios (puedes activar/desactivar)
    debug_radio = False
    if 'RADIO' in tipo_original_upper or 'RADIOS' in tipo_original_upper:
        debug_radio = True
        #print(f"\n📻 DIAGNÓSTICO RADIO - Serie: {serie}")
        #print(f"   Tipo original: '{tipo_original}' -> '{tipo_original_upper}'")
    
    # ===================================================================
    # ✅ 1. DETECCIÓN PRIORITARIA: POR TIPO ORIGINAL (ESTO ES CLAVE)
    # ===================================================================
    if tipo_original_upper:
        # 🔒 RADIO SEGURIDAD - PRIORIDAD ALTA (marcas claras)
        seguridad_keywords = [
            'RADIO SEGURIDAD', 'RADIOS SEGURIDAD', 
            'RADIO_SEGURIDAD', 'RADIOS_SEGURIDAD',
            'RADIOSEGURIDAD', 'RADIO-SEGURIDAD'
        ]
        
        for keyword in seguridad_keywords:
            if keyword in tipo_original_upper:
                if debug_radio:

                    return 'RADIOS_SEGURIDAD'
        
        # 📻 RADIO GENERAL - sin palabras "seguridad"
        if ('RADIO' in tipo_original_upper or 'RADIOS' in tipo_original_upper) and 'SEGURIDAD' not in tipo_original_upper:
            if debug_radio:

                return 'RADIO'
    
    # ===================================================================
    # ✅ 2. DETECCIÓN POR CAMPOS ESPECÍFICOS (EXCLUSIVOS)
    # ===================================================================
    
    # 🔍 Verificar qué campos tiene realmente
    if debug_radio:
        print(f"   📊 Campos disponibles:")
        campos_radio = [k for k in row.keys() if 'radio' in k.lower()]
        for campo in campos_radio:
            print(f"     - {campo}: {row.get(campo)}")
    
    # 🔒 RADIO SEGURIDAD: Campos EXCLUSIVOS de esta tabla
    tiene_campos_seguridad = (
        row.get('radio_seguridad_placa') is not None or
        row.get('radio_seguridad_marca') is not None or
        row.get('radio_seguridad_modelo') is not None or
        row.get('radio_seguridad_tipo_equipo') is not None or
        row.get('radio_seguridad_ubicacion_general') is not None or
        row.get('radio_seguridad_area_dependiente') is not None
    )
    
    # 📻 RADIO GENERAL: Campos EXCLUSIVOS de esta tabla
    tiene_campos_general = (
        row.get('radio_acta_entrega') is not None or
        row.get('radio_para_revisar_placa') is not None or
        row.get('radio_traslado') is not None or
        row.get('radio_verificado_por_activos') is not None or
        row.get('radio_nombre') is not None  # ¡Este es clave! Solo radios generales tienen "Nombre"
    )
    
    # ✅ LÓGICA ESTRICTA: Si tiene campos EXCLUSIVOS de seguridad -> RADIO SEGURIDAD
    if tiene_campos_seguridad and not tiene_campos_general:
        if debug_radio:
            print(f"   🎯 DETECTADO: RADIO SEGURIDAD por campos exclusivos")
            print(f"   🔍 Tiene campos seguridad: Sí")
            print(f"   🔍 Tiene campos general: No")
        return 'RADIOS_SEGURIDAD'
    
    # ✅ LÓGICA ESTRICTA: Si tiene campos EXCLUSIVOS de general -> RADIO GENERAL
    if tiene_campos_general and not tiene_campos_seguridad:
        if debug_radio:
            print(f"   🎯 DETECTADO: RADIO GENERAL por campos exclusivos")
            print(f"   🔍 Tiene campos general: Sí")
            print(f"   🔍 Tiene campos seguridad: No")
        return 'RADIO'
    
    # ===================================================================
    # ✅ 3. FALLBACK: Si tiene AMBOS tipos de campos (caso raro)
    # ===================================================================
    if tiene_campos_seguridad and tiene_campos_general:
        if debug_radio:
            print(f"   ⚠️  CONFLICTO: Tiene campos de AMBOS tipos")
            print(f"   🤔 Decidiendo por prevalencia...")
        
        # Priorizar por el campo "Nombre" que es EXCLUSIVO de radio general
        if row.get('radio_nombre') is not None:
            if debug_radio:
                print(f"   🎯 DECISIÓN: RADIO GENERAL (tiene campo 'Nombre')")
            return 'RADIO'
        else:
            if debug_radio:
                print(f"   🎯 DECISIÓN: RADIO SEGURIDAD (no tiene campo 'Nombre')")
            return 'RADIOS_SEGURIDAD'
    
    # ===================================================================
    # ✅ 4. DETECCIÓN POR OTROS TIPOS (mantener el resto del código)
    # ===================================================================
    
    # SWITCH
    if (row.get('switch_sistema_operativo') is not None or 
        row.get('switch_placa') is not None or
        row.get('switch_placa_homologada') is not None):
        return 'SWITCH'
    
    # MAPEO COMPLETO PARA OTROS EQUIPOS
    mapeo_tipos = {
        # PC y variantes
        'PC': 'PC',
        'CPU': 'PC',
        'LAPTOP': 'PC',
        'PORTATIL': 'PC',
        'TODO EN UNO': 'PC',
        'COMPUTADOR': 'PC',
        
        # Impresoras
        'IMPRESORA': 'IMPRESORA',
        'IMPRESORAS': 'IMPRESORA',
        
        # Monitor
        'MONITOR': 'MONITOR',
        
        # UPS
        'UPS': 'UPS',
        
        # Decodificador
        'DECODIFICADOR': 'DECODIFICADOR',
        'DECODIFICADORES': 'DECODIFICADOR',
        
        # Varios
        'VARIOS': 'VARIOS',
        
        # Cámaras
        'CAMARA': 'CAMARA',
        'CÁMARA': 'CAMARA',
        
        # NV_DVR
        'NV_DVR': 'NV_DVR',
        'NVDVR': 'NV_DVR',
        'DVR': 'NV_DVR',
        'NVR': 'NV_DVR',
        
        # HUB
        'HUB': 'HUB_RECEPTOR_VIDEO',
        'HUB RECEPTOR VIDEO': 'HUB_RECEPTOR_VIDEO',
        
        # Raicecom
        'RAICECOM': 'RAICECOM',
        'RAISECOM': 'RAICECOM',
        
        # Router
        'ROUTER': 'ROUTER_INTERNET',
        'ROUTER INTERNET': 'ROUTER_INTERNET',
        'ACCESS POINT': 'ROUTER_INTERNET',
        
        # Teléfono
        'TELEFONO': 'TELEFONO',
        'TELEFONOS': 'TELEFONO',
        
        # Tablet
        'TABLET': 'TABLET',
        'TABLETS': 'TABLET',
        
        # Lector
        'LECTOR': 'LECTOR_CODIGOS',
        'LECTOR CODIGOS': 'LECTOR_CODIGOS',
        'LECTOR_CODIGOS': 'LECTOR_CODIGOS'
    }
    
    # Buscar coincidencia exacta
    if tipo_original_upper in mapeo_tipos:
        return mapeo_tipos[tipo_original_upper]
    
    # Buscar coincidencia parcial
    for key, value in mapeo_tipos.items():
        if key in tipo_original_upper:
            return value
    
    # ===================================================================
    # ✅ 5. ÚLTIMO RECURSO
    # ===================================================================
    
    # Detección por otros campos específicos
    if (row.get('pc_ram') is not None or row.get('pc_disco_duro') is not None):
        return 'PC'
    
    if row.get('impresora_ip') is not None:
        return 'IMPRESORA'
    
    if row.get('monitor_placa') is not None:
        return 'MONITOR'
    
    if row.get('ups_cabidades') is not None:
        return 'UPS'
    
    if row.get('decodificador_numero_tarjeta') is not None:
        return 'DECODIFICADOR'
    
    if row.get('camara_cant') is not None:
        return 'CAMARA'
    
    if row.get('router_ubicacion_especifica') is not None:
        return 'ROUTER_INTERNET'
    
    if row.get('telefono_cant') is not None:
        return 'TELEFONO'
    
    if row.get('tablet_imei') is not None:
        return 'TABLET'
    
    if row.get('lector_acta_entrega') is not None:
        return 'LECTOR_CODIGOS'
    
    # Si no se pudo determinar
    if tipo_original:
        tipo_final = str(tipo_original).upper().replace(' ', '_')
        tipo_final = ''.join(c for c in tipo_final if c.isalnum() or c == '_')
        return tipo_final
    
    return 'EQUIPO'
#---------------------------------------------------------------------------------------------------------------

def diagnosticar_radios_mezclados():
    """
    Diagnóstico específico para ver por qué los radios se están mezclando
    Llama a esta función para ver qué está pasando con la clasificación
    """
    print("\n" + "="*100)
    print("🔍 DIAGNÓSTICO DETALLADO: RADIOS MEZCLADOS")
    print("="*100)
    
    # Cargar todos los equipos
    equipos = listar_equipos_activos(mostrar_todos=False)
    
    # Filtrar solo radios
    radios_todos = [e for e in equipos if 'RADIO' in str(e.get('tipo_equipo', '')).upper()]
    
    # Separar por tipo detectado
    radios_generales = [e for e in radios_todos if e.get('tipo_equipo') == 'RADIO']
    radios_seguridad = [e for e in radios_todos if e.get('tipo_equipo') == 'RADIOS_SEGURIDAD']
    radios_otros = [e for e in radios_todos if e.get('tipo_equipo') not in ['RADIO', 'RADIOS_SEGURIDAD']]
    
    print(f"\n📊 ESTADÍSTICAS DE CLASIFICACIÓN:")
    print(f"   • Total equipos con 'RADIO' en tipo: {len(radios_todos)}")
    print(f"   • ✅ Radios generales (RADIO): {len(radios_generales)}")
    print(f"   • ✅ Radios seguridad (RADIOS_SEGURIDAD): {len(radios_seguridad)}")
    print(f"   • ❌ Otros tipos de radio: {len(radios_otros)}")
    
    # Mostrar los "otros" si hay
    if radios_otros:
        print(f"\n⚠️  EQUIPOS CON CLASIFICACIÓN RARA:")
        for i, radio in enumerate(radios_otros[:10]):
            print(f"   {i+1}. Serie: {radio.get('serie')}")
            print(f"      Tipo detectado: {radio.get('tipo_equipo')}")
            print(f"      Tipo original: {radio.get('Tipo_Equipo', radio.get('tipo_equipo_original', 'N/A'))}")
    
    print(f"\n🔍 EJEMPLOS DE CADA TIPO (primeros 3):")
    
    # Radios generales
    if radios_generales:
        print(f"\n📻 RADIOS GENERALES (deberían estar aquí):")
        for i, radio in enumerate(radios_generales[:3]):
            print(f"   {i+1}. {radio.get('serie')} - {radio.get('marca', '')} {radio.get('modelo', '')}")
            print(f"      Tipo: {radio.get('tipo_equipo')}")
            print(f"      Responsable: {radio.get('responsable', 'No asignado')}")
            print(f"      Ubicación: {radio.get('ubicacion', 'No asignada')}")
            print(f"      ¿Tiene 'Nombre'?: {'Sí' if radio.get('nombre') else 'No'}")
            print(f"      ¿Tiene 'Acta_Entrega'?: {'Sí' if radio.get('acta_entrega') else 'No'}")
    
    # Radios seguridad
    if radios_seguridad:
        print(f"\n🔒 RADIOS SEGURIDAD (deberían estar aquí):")
        for i, radio in enumerate(radios_seguridad[:3]):
            print(f"   {i+1}. {radio.get('serie')} - {radio.get('marca', '')} {radio.get('modelo', '')}")
            print(f"      Tipo: {radio.get('tipo_equipo')}")
            print(f"      Responsable: {radio.get('responsable', 'No asignado')}")
            print(f"      Ubicación: {radio.get('ubicacion', 'No asignada')}")
            print(f"      ¿Tiene 'Nombre'?: {'Sí' if radio.get('nombre') else 'No'}")
            print(f"      Área dependiente: {radio.get('area_dependiente', 'No especificada')}")
    
    # Verificar si hay equipos que deberían estar en otro lado
    print(f"\n🔧 VERIFICACIÓN DE POSIBLES ERRORES:")
    
    # Buscar radios de seguridad en generales
    seg_en_generales = []
    for radio in radios_generales:
        tipo_str = str(radio.get('tipo_equipo', '')).upper()
        serie_str = str(radio.get('serie', '')).upper()
        if 'SEGURIDAD' in tipo_str or 'SEGURIDAD' in serie_str:
            seg_en_generales.append(radio)
    
    if seg_en_generales:
        print(f"   ⚠️  POSIBLE ERROR: {len(seg_en_generales)} radios con 'SEGURIDAD' en generales:")
        for radio in seg_en_generales[:3]:
            print(f"      - {radio.get('serie')}: tipo='{radio.get('tipo_equipo')}'")
    
    # Buscar generales en seguridad
    gen_en_seguridad = []
    for radio in radios_seguridad:
        tipo_str = str(radio.get('tipo_equipo', '')).upper()
        if 'SEGURIDAD' not in tipo_str:
            gen_en_seguridad.append(radio)
    
    if gen_en_seguridad:
        print(f"   ⚠️  POSIBLE ERROR: {len(gen_en_seguridad)} radios sin 'SEGURIDAD' en seguridad:")
        for radio in gen_en_seguridad[:3]:
            print(f"      - {radio.get('serie')}: tipo='{radio.get('tipo_equipo')}'")
    
    print(f"\n💡 RECOMENDACIONES:")
    print(f"   1. Verifica que 'determinar_tipo_real()' esté funcionando correctamente")
    print(f"   2. Revisa los campos 'radio_nombre' (solo generales) y 'radio_seguridad_*' (solo seguridad)")
    print(f"   3. Si hay errores, ajusta la función de detección")
    print("="*100)
    
    return {
        "total_radios": len(radios_todos),
        "radios_generales": len(radios_generales),
        "radios_seguridad": len(radios_seguridad),
        "radios_otros": len(radios_otros),
        "posibles_errores": {
            "seguridad_en_generales": len(seg_en_generales),
            "generales_en_seguridad": len(gen_en_seguridad)
        }
    }


#---------------------------------------------------------------------------------------------------------------


#==========================================================================
# ✅ FUNCIONES MEJORADAS CON MANEJO CORRECTO DE CONEXIONES
#==========================================================================

def listar_equipos_activos(mostrar_todos=False):
    """
    Retorna lista de equipos activos con TODOS los campos
    VERSIÓN FUSIONADA Y CORREGIDA
    mostrar_todos=True: Muestra todos los equipos (sin filtrar por estado)
    mostrar_todos=False: Filtra solo equipos ACTIVOS (excluye BAJA)
    """
    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)
        
        # CONSULTA COMPLETA con TODAS las tablas y TODOS los campos importantes
        # BASADA EN EL PRIMER CÓDIGO (COMPLETO) PERO CON FILTRO DE ESTADO
        query = """
        SELECT 
            -- Campos base de Equipos
            e.Serie,
            e.Tipo_Equipo,
            e.Marca,
            e.Modelo,
            e.Ubicacion,
            e.Responsable,
            e.Estado,
            e.foto_url,
            e.Placa,
            e.Placa_2014,
            e.Placa_Homologada,
            e.Nombre_Equipo,
            
            -- Campos específicos de PC
            p.Observaciones as pc_observaciones,
            p.Novedad as pc_novedad,
            p.Ubicacion_Especifica as pc_ubicacion_especifica,
            p.Ubicacion_Anterior as pc_ubicacion_anterior,
            p.Placa_2014 as pc_placa_2014,
            p.Placa as pc_placa,
            p.Placa_Homologada as pc_placa_homologada,
            p.Nombre_Equipo as pc_nombre_equipo,
            p.Tipo_Equipo as pc_tipo_equipo,  -- ✅ Trae Tipo_Equipo de la tabla PC
            p.Marca as pc_marca,
            p.Modelo as pc_modelo,
            p.IP as pc_ip,
            p.Formato_Entrega as pc_formato_entrega,
            p.Formato_Traslado as pc_formato_traslado,
            p.Correo as pc_correo,
            p.Usuario_Red as pc_usuario_red,
            p.Usuario_Red3 as pc_usuario_red3,
            p.Office as pc_office,
            p.Version as pc_version,
            p.Ram as pc_ram,
            p.Disco_Duro as pc_disco_duro,
            p.Tipo_Disco as pc_tipo_disco,
            p.Procesador as pc_procesador,
            p.Dominio as pc_dominio,
            p.Software_Zeus as pc_software_zeus,
            p.Antivirus as pc_antivirus,
            p.Version2 as pc_version2,
            p.Verificacion_AntiV as pc_verificacion_antiv,
            p.Activado as pc_activado,
            p.Sistema_Operativo as pc_sistema_operativo,
            p.Activo as pc_activo,
            p.Licencia_Windows as pc_licencia_windows,
            p.Nombre_Quien_Entrega as pc_nombre_quien_entrega,
            p.Nombre_Responsable as pc_nombre_responsable,
            p.Ubicacion_General as pc_ubicacion_general,
            p.Area_Dependiente as pc_area_dependiente,
            p.Estado as pc_estado,
            p.Verificado as pc_verificado,
            p.Limpieza_Temporales as pc_limpieza_temporales,
            p.Actualizacion_General as pc_actualizacion_general,
            p.Actualizacion_Antivirus as pc_actualizacion_antivirus,
            p.Fecha_Inicio_Garantia as pc_fecha_inicio_garantia,
            p.Tiempo_Garantia as pc_tiempo_garantia,
            p.Fin_Garantia as pc_fin_garantia,
            p.Backup_Claro as pc_backup_claro,
            
            -- Campos de Radios
            r.Observaciones as radio_observaciones,
            r.Novedad as radio_novedad,
            r.Ubicacion_Especifica as radio_ubicacion_especifica,
            r.Ubicacion_Anterior as radio_ubicacion_anterior,
            r.Placa as radio_placa,
            r.Para_Revisar_Placa as radio_para_revisar_placa,
            r.Tipo_Equipo as radio_tipo_equipo,  -- ✅ Trae Tipo_Equipo de la tabla Radios
            r.Marca as radio_marca,
            r.Modelo as radio_modelo,
            r.Nombre as radio_nombre,
            r.Acta_Entrega as radio_acta_entrega,
            r.Traslado as radio_traslado,
            r.Nombre_Responsable as radio_nombre_responsable,
            r.Ubicacion_General as radio_ubicacion_general,
            r.Area_Dependiente as radio_area_dependiente,
            r.Verificado_Por_Activos as radio_verificado_por_activos,
            
            -- Campos de Radios Seguridad
            rs.Observaciones as radio_seguridad_observaciones,
            rs.Ubicacion_Especifica as radio_seguridad_ubicacion_especifica,
            rs.Marca as radio_seguridad_marca,
            rs.Modelo as radio_seguridad_modelo,
            rs.Tipo_Equipo as radio_seguridad_tipo_equipo,  -- ✅ Trae Tipo_Equipo
            rs.Placa as radio_seguridad_placa,
            rs.Ubicacion_General as radio_seguridad_ubicacion_general,
            rs.Area_Dependiente as radio_seguridad_area_dependiente,
            rs.Estado as radio_seguridad_estado,
            
            -- Campos de Impresoras
            i.Observaciones as impresora_observaciones,
            i.Novedad as impresora_novedad,
            i.Ubicacion_Especifica as impresora_ubicacion_especifica,
            i.Ubicacion_Anterior as impresora_ubicacion_anterior,
            i.Placa_2014 as impresora_placa_2014,
            i.Placa as impresora_placa,
            i.Placa_Homologada as impresora_placa_homologada,
            i.Tipo_Equipo as impresora_tipo_equipo,  -- ✅ Trae Tipo_Equipo
            i.Marca as impresora_marca,
            i.Modelo as impresora_modelo,
            i.Acta_Entrega as impresora_acta_entrega,
            i.Acta_Traslado as impresora_acta_traslado,
            i.Nombre as impresora_nombre,
            i.IP as impresora_ip,
            i.Nombre_Responsable as impresora_nombre_responsable,
            i.Ubicacion_General as impresora_ubicacion_general,
            i.Area_Dependiente as impresora_area_dependiente,
            i.Estado as impresora_estado,
            i.Verificado_Por_Activos as impresora_verificado_por_activos,
            
            -- Campos de Monitor
            m.Observaciones as monitor_observaciones,
            m.Item as monitor_item,
            m.Novedad as monitor_novedad,
            m.Ubicacion_Especifica as monitor_ubicacion_especifica,
            m.Ubicacion_Anterior as monitor_ubicacion_anterior,
            m.Placa_2014 as monitor_placa_2014,
            m.Placa as monitor_placa,
            m.Placa_Homologada as monitor_placa_homologada,
            m.Marca as monitor_marca,
            m.Modelo as monitor_modelo,
            m.Tipo_Equipo as monitor_tipo_equipo,  -- ✅ Trae Tipo_Equipo
            m.Nombre_Responsable as monitor_nombre_responsable,
            m.Ubicacion_General as monitor_ubicacion_general,
            m.Area_Dependiente as monitor_area_dependiente,
            m.Estado as monitor_estado,
            m.Verificado as monitor_verificado,
            
            -- Campos de UPS
            u.Item as ups_item,
            u.Novedad as ups_novedad,
            u.Ubicacion_Especifica as ups_ubicacion_especifica,
            u.Ubicacion_Anterior as ups_ubicacion_anterior,
            u.Placa_2014 as ups_placa_2014,
            u.Placa as ups_placa,
            u.Placa_Homologada as ups_placa_homologada,
            u.Tipo_Equipo as ups_tipo_equipo,  -- ✅ Trae Tipo_Equipo
            u.Marca as ups_marca,
            u.Modelo as ups_modelo,
            u.Cabidades as ups_cabidades,
            u.Nombre_Responsable as ups_nombre_responsable,
            u.Ubicacion_General as ups_ubicacion_general,
            u.Area_Dependiente as ups_area_dependiente,
            u.Observaciones as ups_observaciones,
            u.Estado as ups_estado,
            u.Verificado as ups_verificado,
            u.Acta_Entrega as ups_acta_entrega,
            
            -- Campos de Decodificadores
            d.Item as decodificador_item,
            d.Tipo_Equipo as decodificador_tipo_equipo,  -- ✅ Trae Tipo_Equipo
            d.Numero_Tatjeta as decodificador_numero_tarjeta,
            d.ID as decodificador_id,
            d.Modelo as decodificador_modelo,
            d.Suscripcion as decodificador_suscripcion,
            d.Marca as decodificador_marca,
            d.Ubicacion_Especifica as decodificador_ubicacion_especifica,
            d.Ubicacion as decodificador_ubicacion,
            d.Observaciones as decodificador_observaciones,
            
            -- Campos de Varios
            v.Item as varios_item,
            v.Cant as varios_cant,
            v.IP as varios_ip,
            v.Placa as varios_placa,
            v.Tipo_Equipo as varios_tipo_equipo,  -- ✅ Trae Tipo_Equipo
            v.Modelo as varios_modelo,
            v.Marca as varios_marca,
            v.Ubicacion_Especifica as varios_ubicacion_especifica,
            v.Ubicacion as varios_ubicacion,
            v.Dependencia as varios_dependencia,
            v.Observaciones as varios_observaciones,
            
            -- Campos de Camaras
            c.Item as camara_item,
            c.Cant as camara_cant,
            c.IP as camara_ip,
            c.Placa as camara_placa,
            c.Tipo_Equipo as camara_tipo_equipo,  -- ✅ Trae Tipo_Equipo
            c.Modelo as camara_modelo,
            c.Marca as camara_marca,
            c.Ubicacion_Especifica as camara_ubicacion_especifica,
            c.Ubicacion as camara_ubicacion,
            c.Novedad as camara_novedad,
            c.Observaciones as camara_observaciones,
            
            -- Campos de NV_DVR
            nv.Item as nv_dvr_item,
            nv.Cant as nv_dvr_cant,
            nv.IP as nv_dvr_ip,
            nv.Placa as nv_dvr_placa,
            nv.Tipo_Equipo as nv_dvr_tipo_equipo,  -- ✅ Trae Tipo_Equipo
            nv.Modelo as nv_dvr_modelo,
            nv.Marca as nv_dvr_marca,
            nv.Ubicacion_Especifica as nv_dvr_ubicacion_especifica,
            nv.Ubicacion as nv_dvr_ubicacion,
            nv.Dependencias as nv_dvr_dependencia,
            nv.Novedad as nv_dvr_novedad,
            nv.Observaciones as nv_dvr_observaciones,
            
            -- Campos de HUB
            h.Item as hub_item,
            h.Cant as hub_cant,
            h.Ubicacion_Especifica as hub_ubicacion_especifica,
            h.Ubicacion as hub_ubicacion,
            h.IP as hub_ip,
            h.Placa as hub_placa,
            h.Tipo_Equipo as hub_tipo_equipo,  -- ✅ Trae Tipo_Equipo
            h.Marca as hub_marca,
            h.Modelo as hub_modelo,
            h.Observaciones as hub_observaciones,
            
            -- Campos de Raicecom
            rc.Item as raicecom_item,
            rc.Cant as raicecom_cant,
            rc.Ubicacion_Especifica as raicecom_ubicacion_especifica,
            rc.Ubicacion as raicecom_ubicacion,
            rc.IP as raicecom_ip,
            rc.Placa as raicecom_placa,
            rc.Tipo_Equipo as raicecom_tipo_equipo,  -- ✅ Trae Tipo_Equipo
            rc.Marca as raicecom_marca,
            rc.Modelo as raicecom_modelo,
            rc.Observaciones as raicecom_observaciones,
            
            -- Campos de ROUTER_INTERNET
            ri.Item as router_item,
            ri.Cant as router_cant,
            ri.Ubicacion_Especifica as router_ubicacion_especifica,
            ri.Ubicacion as router_ubicacion,
            ri.IP as router_ip,
            ri.Placa as router_placa,
            ri.Tipo_Equipo as router_tipo_equipo,  -- ✅ Trae Tipo_Equipo
            ri.Marca as router_marca,
            ri.Modelo as router_modelo,
            ri.Observaciones as router_observaciones,
            
            -- ✅ CAMPOS DE SWITCH - ¡COMPLETOS Y CON TIPO_EQUIPO!
            s.Item as switch_item,
            s.Cant as switch_cant,
            s.Ubicacion_Especifica as switch_ubicacion_especifica,
            s.Ubicacion as switch_ubicacion,
            s.IP as switch_ip,
            s.Placa as switch_placa,
            s.Placa_Homologada as switch_placa_homologada,
            s.Marca as switch_marca,
            s.Modelo as switch_modelo,
            s.Tipo_Equipo as switch_tipo_equipo,  -- ✅ ¡ESTO ES LO QUE FALTABA!
            s.Sistema_Operativo as switch_sistema_operativo,
            s.Verificado as switch_verificado,
            s.Observaciones as switch_observaciones,
            
            -- Campos de Telefonos
            t.Item as telefono_item,
            t.Cant as telefono_cant,
            t.Ubicacion_Especifica as telefono_ubicacion_especifica,
            t.Ubicacion as telefono_ubicacion,
            t.IP as telefono_ip,
            t.Marca as telefono_marca,
            t.Modelo as telefono_modelo,
            t.Tipo_Equipo as telefono_tipo_equipo,  -- ✅ Trae Tipo_Equipo
            t.Placa_2014 as telefono_placa_2014,
            t.Placa as telefono_placa,
            t.Nombre_Responsable as telefono_nombre_responsable,
            t.Area_Dependiente as telefono_area_dependiente,
            t.Estado as telefono_estado,
            t.Observaciones as telefono_observaciones,
            
            -- Campos de Tablets
            tb.Item as tablet_item,
            tb.Cant as tablet_cant,
            tb.Ubicacion_Especifica as tablet_ubicacion_especifica,
            tb.Nombre as tablet_nombre,
            tb.Placa as tablet_placa,
            tb.Placa_Homologada as tablet_placa_homologada,
            tb.IP as tablet_ip,
            tb.Software as tablet_software,
            tb.Marca as tablet_marca,
            tb.Modelo as tablet_modelo,
            tb.Tipo_Equipo as tablet_tipo_equipo,  -- ✅ Trae Tipo_Equipo
            tb.Imei as tablet_imei,
            tb.Ram as tablet_ram,
            tb.Disco_Duro as tablet_disco_duro,
            tb.Tipo_Disco as tablet_tipo_disco,
            tb.Sistema_Operativo as tablet_sistema_operativo,
            tb.Licencia_Windows as tablet_licencia_windows,
            tb.Nombre_Responsable as tablet_nombre_responsable,
            tb.Office as tablet_office,
            tb.Version as tablet_version,
            tb.Antivirus as tablet_antivirus,
            tb.Ubicacion_General as tablet_ubicacion_general,
            tb.Area_Dependiente as tablet_area_dependiente,
            tb.Estado as tablet_estado,
            tb.Verificado_Por_Activos as tablet_verificado_por_activos,
            tb.Observaciones as tablet_observaciones,
            
            -- Campos de Lector_Codigos
            lc.Item as lector_codigos_item,
            lc.Ubicacion_Especifica as lector_codigos_ubicacion_especifica,
            lc.Ubicacion as lector_codigos_ubicacion,
            lc.Placa as lector_codigos_placa,
            lc.Marca as lector_codigos_marca,
            lc.Modelo as lector_codigos_modelo,
            lc.Tipo_Equipo as lector_codigos_tipo_equipo,  -- ✅ Trae Tipo_Equipo
            lc.Area_Dependiente as lector_codigos_area_dependiente,
            lc.Estado as lector_codigos_estado,
            lc.Verificado_Por_Activos as lector_codigos_verificado_por_activos,
            lc.Nombre_Responsable as lector_codigos_nombre_responsable,
            lc.Acta_Entrega as lector_codigos_acta_entrega,
            lc.Traslado as lector_codigos_traslado,
            lc.Observaciones as lector_codigos_observaciones
            
        FROM Equipos e
        
        -- LEFT JOIN para todas las tablas específicas
        LEFT JOIN PC p ON e.Serie = p.Serie
        LEFT JOIN Radios r ON e.Serie = r.Serie AND e.Tipo_Equipo NOT LIKE '%SEGURIDAD%'
        LEFT JOIN Radios_Seguridad rs ON e.Serie = rs.Serie AND (e.Tipo_Equipo LIKE '%SEGURIDAD%' OR rs.Serie IS NOT NULL)
        LEFT JOIN Impresoras i ON e.Serie = i.Serie
        LEFT JOIN Monitor m ON e.Serie = m.Serie
        LEFT JOIN Ups u ON e.Serie = u.Serie
        LEFT JOIN Decodificadores d ON e.Serie = d.Serie
        LEFT JOIN Varios v ON e.Serie = v.Serie
        LEFT JOIN Camaras c ON e.Serie = c.Serie
        LEFT JOIN NV_DVR nv ON e.Serie = nv.Serie
        LEFT JOIN HUB h ON e.Serie = h.Serie
        LEFT JOIN Raicecom rc ON e.Serie = rc.Serie
        LEFT JOIN ROUTER_INTERNET ri ON e.Serie = ri.Serie
        LEFT JOIN Switch s ON e.Serie = s.Serie  -- ✅ JOIN con Switch
        LEFT JOIN Telefonos t ON e.Serie = t.Serie
        LEFT JOIN Tablets tb ON e.Serie = tb.Serie
        LEFT JOIN Lector_Codigos lc ON e.Serie = lc.Serie
        
        """
        
        # ✅ AGREGAR FILTRO POR ESTADO (DEL SEGUNDO CÓDIGO)
        if not mostrar_todos:
            query += """
            WHERE (e.Estado NOT IN ('BAJA', 'DADO DE BAJA', 'ELIMINADO', 'RETIRADO') 
                   OR e.Estado IS NULL)
            """
        
        query += " ORDER BY e.Tipo_Equipo, e.Serie"
        
        cursor.execute(query)
        rows = cursor.fetchall()

        print(f"✅ Se encontraron {len(rows)} equipos")
        
        resultados = []
        conteo_tipos = {}
        
        for row in rows:
            equipo = {}
            
            # 1. Copiar campos base de Equipos
            for key, value in row.items():
                if not key.startswith(('pc_', 'radio_', 'radio_seguridad_', 'impresora_', 'monitor_', 
                                     'ups_', 'decodificador_', 'varios_', 'camara_', 'nv_dvr_', 
                                     'hub_', 'raicecom_', 'router_', 'switch_', 'telefono_', 
                                     'tablet_', 'lector_codigos_')):
                    if value is not None:
                        equipo[key.lower()] = value
            
            # 2. Determinar tipo REAL usando la lógica mejorada del segundo código
            tipo_equipo = determinar_tipo_real(row)
            conteo_tipos[tipo_equipo] = conteo_tipos.get(tipo_equipo, 0) + 1
            
            tipo_lower = tipo_equipo.lower()
            
            # 3. Mapeo de prefijos (ACTUALIZADO CON SWITCH)
            mapeo_prefijos = {
                'PC': 'pc_',
                'RADIOS_SEGURIDAD': 'radio_seguridad_',
                'RADIO': 'radio_',
                'IMPRESORA': 'impresora_',
                'MONITOR': 'monitor_',
                'UPS': 'ups_',
                'DECODIFICADOR': 'decodificador_',
                'VARIOS': 'varios_',
                'CAMARA': 'camara_',
                'NV_DVR': 'nv_dvr_',
                'HUB_RECEPTOR_VIDEO': 'hub_',
                'RAICECOM': 'raicecom_',
                'ROUTER_INTERNET': 'router_',
                'SWITCH': 'switch_',  # ✅ ¡AGREGADO!
                'TELEFONO': 'telefono_',
                'TABLET': 'tablet_',
                'LECTOR_CODIGOS': 'lector_codigos_',
            }
            
            # 4. Encontrar prefijo
            prefijo = None
            for key, value in mapeo_prefijos.items():
                if key in tipo_equipo.upper():
                    prefijo = value
                    break
            
            # 5. Si no encuentra por tipo, buscar por tipo en datos
            if not prefijo:
                tipo_en_datos = str(row.get('Tipo_Equipo', '')).lower()
                for key, value in mapeo_prefijos.items():
                    if key.lower() in tipo_en_datos:
                        prefijo = value
                        break
            
            # 6. Agregar campos específicos
            if prefijo:
                for key, value in row.items():
                    if key.startswith(prefijo) and value is not None:
                        campo_sin_prefijo = key[len(prefijo):].lower()
                        equipo[campo_sin_prefijo] = value
            
            # 7. Asegurar campos críticos
            equipo['serie'] = equipo.get('serie', row.get('Serie', ''))
            equipo['tipo_equipo'] = equipo.get('tipo_equipo', tipo_equipo)
            equipo['ubicacion'] = equipo.get('ubicacion', row.get('Ubicacion', ''))
            equipo['responsable'] = equipo.get('responsable', row.get('Responsable', ''))
            equipo['estado'] = equipo.get('estado', row.get('Estado', ''))
            
            # 8. Normalizar ubicación
            if 'ubicacion_general' not in equipo and 'ubicacion' in equipo:
                equipo['ubicacion_general'] = equipo['ubicacion']

            resultados.append(equipo)
        
        # ✅ ESTADÍSTICAS
        print(f"\n📊 ESTADÍSTICAS ({len(resultados)} equipos):")
        print("-" * 50)
        
        # Ordenar por cantidad descendente
        tipos_ordenados = sorted(conteo_tipos.items(), key=lambda x: x[1], reverse=True)
        
        for tipo, cantidad in tipos_ordenados:
            porcentaje = (cantidad / len(resultados)) * 100 if resultados else 0
            print(f"   • {tipo.upper():20} : {cantidad:4} equipos ({porcentaje:.1f}%)")
        
        # ✅ DIAGNÓSTICO ESPECIAL PARA SWITCHES
        if 'switch' in conteo_tipos:
            print(f"\n🔍 DIAGNÓSTICO SWITCHES:")
            print(f"   • Total switches detectados: {conteo_tipos['switch']}")
            
            # Verificar algunos switches específicos
            switches_ejemplo = [e for e in resultados if e.get('tipo_equipo') == 'switch'][:5]
            for i, switch in enumerate(switches_ejemplo):
                print(f"   {i+1}. {switch.get('serie')}: IP={switch.get('ip')}, SO={switch.get('sistema_operativo')}")
        
        print("-" * 50)
        
        return resultados

    except Exception as e:
        print(f"❌ Error en listar_equipos_activos: {str(e)}")
        import traceback
        traceback.print_exc()
        return []
    finally:
        try:
            cursor.close()
        except:
            pass
        try:
            conn.close()
        except:
            pass

#---------------------------------------------------------------------------------------------------------------

def buscar_equipos_por_responsable(responsable):
    """Retorna la lista de equipos asignados a un responsable específico (normalizados)."""
    try:
        todos = listar_equipos_activos(mostrar_todos=False)
        filtrados = [e for e in todos if (e.get("responsable") or "").lower() == (responsable or "").lower() or (e.get("nombre_responsable") or "").lower() == (responsable or "").lower()]
        return filtrados
    except Exception as e:
        print(f"❌ Error buscando equipos por responsable: {e}")
        return []



def detalle_equipo_por_serie(serie):
    """Retorna detalles COMPLETOS de un equipo con todos sus campos específicos"""
    conn = get_connection()
    if not conn:
        return None

    try:
        cursor = conn.cursor(dictionary=True)
        
        # Usar la misma consulta completa que listar_equipos_activos
        query = """
        SELECT 
            -- Campos base de Equipos
            e.*,
            
            -- Campos específicos de PC (si existe)
            p.Observaciones as pc_observaciones,
            p.Novedad as pc_novedad,
            p.Ubicacion_Especifica as pc_ubicacion_especifica,
            p.Ubicacion_Anterior as pc_ubicacion_anterior,
            p.Placa_2014 as pc_placa_2014,
            p.Placa as pc_placa,
            p.Placa_Homologada as pc_placa_homologada,
            p.Nombre_Equipo as pc_nombre_equipo,
            p.Tipo_Equipo as pc_tipo_equipo,
            p.Marca as pc_marca,
            p.Modelo as pc_modelo,
            p.IP as pc_ip,
            p.Formato_Entrega as pc_formato_entrega,
            p.Formato_Traslado as pc_formato_traslado,
            p.Correo as pc_correo,
            p.Usuario_Red as pc_usuario_red,
            p.Usuario_Red3 as pc_usuario_red3,
            p.Office as pc_office,
            p.Version as pc_version,
            p.Ram as pc_ram,
            p.Disco_Duro as pc_disco_duro,
            p.Tipo_Disco as pc_tipo_disco,
            p.Procesador as pc_procesador,
            p.Dominio as pc_dominio,
            p.Software_Zeus as pc_software_zeus,
            p.Antivirus as pc_antivirus,
            p.Version2 as pc_version2,
            p.Verificacion_AntiV as pc_verificacion_antiv,
            p.Activado as pc_activado,
            p.Sistema_Operativo as pc_sistema_operativo,
            p.Activo as pc_activo,
            p.Licencia_Windows as pc_licencia_windows,
            p.Nombre_Quien_Entrega as pc_nombre_quien_entrega,
            p.Nombre_Responsable as pc_nombre_responsable,
            p.Ubicacion_General as pc_ubicacion_general,
            p.Area_Dependiente as pc_area_dependiente,
            p.Estado as pc_estado,
            p.Verificado as pc_verificado,
            p.Limpieza_Temporales as pc_limpieza_temporales,
            p.Actualizacion_General as pc_actualizacion_general,
            p.Actualizacion_Antivirus as pc_actualizacion_antivirus,
            p.Fecha_Inicio_Garantia as pc_fecha_inicio_garantia,
            p.Tiempo_Garantia as pc_tiempo_garantia,
            p.Fin_Garantia as pc_fin_garantia,
            p.Backup_Claro as pc_backup_claro,
            
            -- ✅ Campos de Switch (AGREGADOS)
            s.Item as switch_item,
            s.Cant as switch_cant,
            s.Ubicacion_Especifica as switch_ubicacion_especifica,
            s.Ubicacion as switch_ubicacion,
            s.IP as switch_ip,
            s.Placa as switch_placa,
            s.Placa_Homologada as switch_placa_homologada,
            s.Marca as switch_marca,
            s.Modelo as switch_modelo,
            s.Tipo_Equipo as switch_tipo_equipo,
            s.Sistema_Operativo as switch_sistema_operativo,
            s.Verificado as switch_verificado,
            s.Observaciones as switch_observaciones
            
        FROM Equipos e
        LEFT JOIN PC p ON e.Serie = p.Serie
        LEFT JOIN Radios r ON e.Serie = r.Serie
        LEFT JOIN Impresoras i ON e.Serie = i.Serie
        LEFT JOIN Monitor m ON e.Serie = m.Serie
        LEFT JOIN Tablets t ON e.Serie = t.Serie
        LEFT JOIN Ups u ON e.Serie = u.Serie
        LEFT JOIN Telefonos tel ON e.Serie = tel.Serie
        LEFT JOIN Camaras c ON e.Serie = c.Serie
        LEFT JOIN NV_DVR nv ON e.Serie = nv.Serie
        LEFT JOIN HUB h ON e.Serie = h.Serie
        LEFT JOIN Raicecom rc ON e.Serie = rc.Serie
        LEFT JOIN ROUTER_INTERNET ri ON e.Serie = ri.Serie
        LEFT JOIN Switch s ON e.Serie = s.Serie  -- ✅ JOIN con Switch
        LEFT JOIN Decodificadores d ON e.Serie = d.Serie
        LEFT JOIN Varios v ON e.Serie = v.Serie
        LEFT JOIN Radios_Seguridad rs ON e.Serie = rs.Serie
        LEFT JOIN Lector_Codigos lc ON e.Serie = lc.Serie
        WHERE e.Serie = %s
        """
        
        cursor.execute(query, (serie,))
        row = cursor.fetchone()
        
        if not row:
            return None

        # Procesar igual que en listar_equipos_activos
        equipo = {}
        
        # Copiar campos base
        for key, value in row.items():
            if not key.startswith(('pc_', 'radio_', 'impresora_', 'monitor_', 'tablet_', 
                                 'ups_', 'telefono_', 'camara_', 'nv_dvr_', 'hub_', 
                                 'raicecom_', 'router_', 'switch_', 'decodificador_', 
                                 'varios_', 'radio_seguridad_', 'lector_codigos_')):
                equipo[key.lower()] = value
        
        # Determinar tipo usando la función mejorada
        tipo_equipo = determinar_tipo_real(row)
        
        # Mapeo de prefijos
        mapeo_prefijos = {
            'PC': 'pc_',
            'RADIOS_SEGURIDAD': 'radio_seguridad_',
            'RADIO': 'radio_',
            'IMPRESORA': 'impresora_',
            'MONITOR': 'monitor_',
            'UPS': 'ups_',
            'DECODIFICADOR': 'decodificador_',
            'VARIOS': 'varios_',
            'CAMARA': 'camara_',
            'NV_DVR': 'nv_dvr_',
            'HUB_RECEPTOR_VIDEO': 'hub_',
            'RAICECOM': 'raicecom_',
            'ROUTER_INTERNET': 'router_',
            'SWITCH': 'switch_',
            'TELEFONO': 'telefono_',
            'TABLET': 'tablet_',
            'LECTOR_CODIGOS': 'lector_codigos_',
        }
        
        # Encontrar prefijo
        prefijo = None
        for key, value in mapeo_prefijos.items():
            if key in tipo_equipo.upper():
                prefijo = value
                break
        
        # Agregar campos específicos
        if prefijo:
            for key, value in row.items():
                if key.startswith(prefijo) and value is not None:
                    campo_sin_prefijo = key[len(prefijo):].lower()
                    equipo[campo_sin_prefijo] = value
        
        # Asegurar campos críticos
        equipo['serie'] = equipo.get('serie', '')
        equipo['tipo_equipo'] = tipo_equipo
        equipo['responsable'] = equipo.get('responsable', '')
        equipo['ubicacion'] = equipo.get('ubicacion', '')
        equipo['estado'] = equipo.get('estado', 'ACTIVO')
        
        return equipo
        
    except Exception as e:
        print(f"❌ Error en detalle_equipo_por_serie: {str(e)}")
        return None
    finally:
        try:
            cursor.close()
        except:
            pass
        try:
            conn.close()
        except:
            pass

# ---------------------------------------------------------------------------------------------------------------

# Funciones adicionales del segundo código que son útiles
# (Puedes agregarlas luego según necesidad)

def diagnosticar_monitores_camaras_detallado():
    """
    Diagnóstico DETALLADO que muestra EXACTAMENTE qué equipos se están contando como monitores y cámaras
    (Del segundo código - útil para diagnóstico)
    """
    print("\n" + "="*100)
    print("🔍 DIAGNÓSTICO DETALLADO - MONITORES Y CÁMARAS")
    print("="*100)
    
    # Usar la función listar_equipos_activos corregida
    equipos = listar_equipos_activos(mostrar_todos=True)
    
    monitores = [e for e in equipos if e.get('tipo_equipo', '').lower() in ['monitor', 'monitor industrial']]
    camaras = [e for e in equipos if e.get('tipo_equipo', '').lower() == 'camara']
    
    print(f"\n📊 RESULTADOS:")
    print(f"   • Monitores: {len(monitores)}")
    print(f"   • Cámaras: {len(camaras)}")
    
    return {
        "success": True,
        "monitores": len(monitores),
        "camaras": len(camaras)
    }

# ---------------------------------------------------------------------------------------------------------------

# Funciones utilitarias para validación (del primer código)

def validar_serie_unica(serie):
    """Valida si una serie ya existe en la base de datos"""
    conn = get_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        query = "SELECT COUNT(*) FROM Equipos WHERE Serie = %s"
        cursor.execute(query, (serie,))
        count = cursor.fetchone()[0]
        return count == 0
    except Exception as e:
        print(f"Error validando serie única: {e}")
        return False
    finally:
        if 'cursor' in locals():
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def validar_placa_unica(placa):
    """Valida si una placa ya existe en la base de datos"""
    if not placa:
        return True
        
    conn = get_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        query = "SELECT COUNT(*) FROM Equipos WHERE Placa = %s"
        cursor.execute(query, (placa,))
        count = cursor.fetchone()[0]
        return count == 0
    except Exception as e:
        print(f"Error validando placa única: {e}")
        return False
    finally:
        if 'cursor' in locals():
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# ---------------------------------------------------------------------------------------------------------------

# ✅ FUNCIÓN PARA BUSCAR EQUIPO(S) POR DISTINTOS PARÁMETROS
def buscar_equipo(serie=None, placa=None, placa_homologada=None, placa_2014=None):
    """Buscar equipo(s) por distintos parámetros - VERSIÓN DIRECTA"""
    conn = get_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM Equipos WHERE Estado = 'ACTIVO'"
        params = []
        
        conditions = []
        if serie:
            conditions.append("Serie = %s")
            params.append(serie)
        if placa:
            conditions.append("Placa = %s")
            params.append(placa)
        if placa_homologada:
            conditions.append("Placa_Homologa = %s")
            params.append(placa_homologada)
        if placa_2014:
            conditions.append("Placa_2014 = %s")
            params.append(placa_2014)
            
        if conditions:
            query += " AND " + " AND ".join(conditions)
            
        cursor.execute(query, params)
        resultados = cursor.fetchall()
        return resultados
        
    except Error as e:
        print(f"❌ Error en búsqueda de equipos: {e}")
        return []
    finally:
        if 'cursor' in locals():
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# ---------------------------------------------------------------------------------------------------------------

# ✅ FUNCIÓN PARA MOVER EQUIPO
def mover_equipo(serie, nueva_ubicacion, responsable):
    """Actualiza la ubicación y responsable de un equipo."""
    conn = get_connection()
    if not conn:
        return {"error": "No se pudo conectar a la base de datos"}
    
    try:
        cursor = conn.cursor()
        query = "UPDATE Equipos SET Ubicacion = %s, Responsable = %s WHERE Serie = %s"
        cursor.execute(query, (nueva_ubicacion, responsable, serie))
        conn.commit()
        
        if cursor.rowcount > 0:
            return {"message": "Equipo movido exitosamente"}
        else:
            return {"error": "No se encontró el equipo para actualizar"}
            
    except Error as e:
        print(f"❌ Error moviendo equipo: {e}")
        conn.rollback()
        return {"error": f"Error al mover equipo: {str(e)}"}
    finally:
        if 'cursor' in locals():
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

#---------------------------------------------------------------------------------------------------------------

# ✅ FUNCIÓN PARA REGISTRAR BAJA DE EQUIPO
def registrar_baja_equipo(serie, fecha_baja, equipo_reemplazo="", motivo_baja=""):
    """
    Registra la baja de un equipo y actualiza automáticamente:
    - Estado a 'BAJA' en tabla Equipos
    - Novedad a 'BAJA' en tabla específica
    - Observaciones en tabla específica (no en Equipos)
    """
    conn = get_connection()
    if not conn:
        return {"error": "No se pudo conectar a la base de datos"}
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        # 1. Obtener información actual del equipo
        cursor.execute("SELECT Tipo_Equipo FROM Equipos WHERE Serie = %s", (serie,))
        equipo = cursor.fetchone()
        
        if not equipo:
            return {"error": f"No se encontró el equipo con serie {serie}"}
        
        tipo_equipo = equipo['Tipo_Equipo']
        
        # 2. Preparar texto para observaciones
        motivo_texto = f"Motivo: {motivo_baja}" if motivo_baja else "Baja registrada"
        texto_baja = f"[BAJA {fecha_baja}] {motivo_texto}"
        
        if equipo_reemplazo:
            texto_baja += f" | Reemplazado por: {equipo_reemplazo}"
        
        print(f"📝 Actualizando equipo {serie} (Tipo: {tipo_equipo}):")
        print(f"   - Estado: BAJA")
        print(f"   - Fecha Baja: {fecha_baja}")
        print(f"   - Reemplazo: {equipo_reemplazo}")
        print(f"   - Texto baja: {texto_baja}")
        
        # 3. Actualizar tabla principal Equipos (SIN Observaciones)
        sql_equipos = """
        UPDATE Equipos 
        SET Estado = 'BAJA', 
            Fecha_Baja = %s,
            Equipo_Reemplazo = %s,
            Estado_Registro = 'BAJA'
        WHERE Serie = %s
        """
        
        cursor.execute(sql_equipos, (fecha_baja, equipo_reemplazo, serie))
        cambios_equipos = cursor.rowcount
        
        # 4. Actualizar tabla específica (si tiene campos Novedad y Observaciones)
        cambios_especificos = 0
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
        
        if tabla_especifica:
            try:
                # Verificar qué campos tiene la tabla específica
                cursor.execute(f"SHOW COLUMNS FROM {tabla_especifica}")
                columnas = [col['Field'] for col in cursor.fetchall()]
                
                print(f"📋 Columnas en {tabla_especifica}: {columnas}")
                
                # Preparar SET dinámicamente según las columnas disponibles
                set_parts = []
                valores = []
                
                # Solo actualizar Novedad si existe
                if 'Novedad' in columnas:
                    set_parts.append("Novedad = %s")
                    valores.append('BAJA')
                    print(f"   ✓ Actualizando Novedad a 'BAJA'")
                
                # Solo actualizar Observaciones si existe
                if 'Observaciones' in columnas:
                    # Primero obtener observaciones actuales
                    cursor.execute(f"SELECT Observaciones FROM {tabla_especifica} WHERE Serie = %s", (serie,))
                    resultado = cursor.fetchone()
                    observaciones_actuales = resultado['Observaciones'] if resultado and resultado['Observaciones'] else ""
                    
                    # Combinar con nueva observación
                    if observaciones_actuales:
                        observaciones_final = f"{observaciones_actuales} | {texto_baja}"
                    else:
                        observaciones_final = texto_baja
                    
                    set_parts.append("Observaciones = %s")
                    valores.append(observaciones_final)
                    print(f"   ✓ Actualizando Observaciones: {observaciones_final[:80]}...")
                
                # Solo actualizar Estado si existe (en tabla específica)
                if 'Estado' in columnas:
                    set_parts.append("Estado = %s")
                    valores.append('BAJA')
                    print(f"   ✓ Actualizando Estado a 'BAJA'")
                
                # Ejecutar actualización si hay campos para actualizar
                if set_parts:
                    valores.append(serie)  # Para el WHERE
                    sql_especifico = f"UPDATE {tabla_especifica} SET {', '.join(set_parts)} WHERE Serie = %s"
                    print(f"🔧 SQL específico: {sql_especifico}")
                    print(f"🔧 Valores: {valores}")
                    
                    cursor.execute(sql_especifico, tuple(valores))
                    cambios_especificos = cursor.rowcount
                    print(f"✅ Actualizada tabla específica {tabla_especifica} ({len(set_parts)} campos)")
                else:
                    print(f"ℹ️ No hay campos relevantes para actualizar en {tabla_especifica}")
                
            except Exception as e:
                print(f"⚠️ Error actualizando tabla específica {tabla_especifica}: {str(e)}")
                import traceback
                traceback.print_exc()
                # Continuar aunque falle la tabla específica
        
        # 5. Insertar en tabla de bajas (si existe)
        try:
            cursor.execute("""
                INSERT INTO Equipos_Bajas 
                (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Responsable, 
                 Fecha_Baja, Motivo_Baja, Equipo_Reemplazo)
                SELECT 
                    Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Responsable,
                    %s, %s, %s
                FROM Equipos 
                WHERE Serie = %s
            """, (fecha_baja, motivo_baja or "Baja registrada", equipo_reemplazo, serie))
            print(f"✅ Registrado en tabla de bajas")
        except Exception as e:
            print(f"ℹ️ Tabla de bajas no disponible o error: {str(e)}")
            # No es crítico si no existe
        
        conn.commit()
        
        return {
            "success": True,
            "message": f"Equipo {serie} dado de baja correctamente",
            "serie": serie,
            "tipo_equipo": tipo_equipo,
            "fecha_baja": fecha_baja,
            "estado": "BAJA",
            "novedad": "BAJA",  # Solo si se actualizó en tabla específica
            "equipo_reemplazo": equipo_reemplazo,
            "actualizaciones": {
                "equipos": cambios_equipos > 0,
                "tabla_especifica": cambios_especificos > 0,
                "tabla_especifica_nombre": tabla_especifica
            }
        }
            
    except Exception as e:
        print(f"❌ Error registrando baja: {e}")
        import traceback
        traceback.print_exc()
        
        if 'conn' in locals():
            conn.rollback()
        
        return {"error": f"Error al registrar baja: {str(e)}"}
    
    finally:
        try:
            if 'cursor' in locals():
                cursor.close()
        except:
            pass
        try:
            if conn and conn.is_connected():
                conn.close()
        except:
            pass

#---------------------------------------------------------------------------------------------------------------

def verificar_estructura_tabla(tabla_nombre):
    """Verifica qué campos tiene una tabla específica"""
    conn = get_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(f"DESCRIBE {tabla_nombre}")
        columnas = cursor.fetchall()
        
        print(f"\n🔍 ESTRUCTURA DE TABLA: {tabla_nombre}")
        print("-" * 50)
        for col in columnas:
            print(f"  • {col['Field']} ({col['Type']})")
        
        # Campos importantes para baja
        campos_importantes = ['Observaciones', 'Novedad', 'Estado']
        print(f"\n📌 CAMPOS IMPORTANTES PARA BAJA:")
        for campo in campos_importantes:
            tiene = any(c['Field'] == campo for c in columnas)
            print(f"  • {campo}: {'✅' if tiene else '❌'}")
        
        return columnas
        
    except Exception as e:
        print(f"❌ Error verificando tabla {tabla_nombre}: {e}")
        return None
    finally:
        try:
            cursor.close()
        except:
            pass
        try:
            conn.close()
        except:
            pass

# Puedes llamarla así:
# verificar_estructura_tabla('PC')
# verificar_estructura_tabla('Equipos')
 #---------------------------------------------------------------------------------------------------------------



# ✅ FUNCIONES FALTANTES PARA ELIMINACIÓN

def get_equipo_by_serie(serie):
    """Obtiene un equipo por su serie"""
    conn = get_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Equipos WHERE Serie = %s", (serie,))
        equipo = cursor.fetchone()
        return equipo
    except Exception as e:
        print(f"❌ Error obteniendo equipo {serie}: {str(e)}")
        return None
    finally:
        try:
            cursor.close()
        except:
            pass
        try:
            conn.close()
        except:
            pass

# ✅ FUNCIÓN PARA DAR DE BAJA (si no existe)
def dar_baja_equipo(serie, fecha_baja, motivo="", equipo_reemplazo=""):
    """Da de baja un equipo (marca como BAJA pero no elimina)"""
    conn = get_connection()
    if not conn:
        return {"error": "No se pudo conectar a la base de datos"}
    
    try:
        cursor = conn.cursor()
        
        # 1. Actualizar estado en tabla Equipos
        cursor.execute("""
            UPDATE Equipos 
            SET Estado = 'BAJA', 
                Fecha_Baja = %s,
                Observaciones = CONCAT(COALESCE(Observaciones, ''), ' | Baja: ', %s)
            WHERE Serie = %s
        """, (fecha_baja, motivo, serie))
        
        # 2. Opcional: Insertar en tabla de bajas si existe
        try:
            cursor.execute("""
                INSERT INTO Equipos_Bajas (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, 
                                          Responsable, Fecha_Baja, Motivo, Equipo_Reemplazo)
                SELECT Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, 
                       Responsable, %s, %s, %s
                FROM Equipos 
                WHERE Serie = %s
            """, (fecha_baja, motivo, equipo_reemplazo, serie))
        except:
            pass  # La tabla puede no existir
        
        conn.commit()
        
        if cursor.rowcount > 0:
            return {"success": True, "message": f"Equipo {serie} dado de baja"}
        else:
            return {"error": f"No se encontró el equipo {serie}"}
            
    except Exception as e:
        print(f"❌ Error dando de baja equipo: {str(e)}")
        conn.rollback()
        return {"error": f"Error al dar de baja: {str(e)}"}
    finally:
        try:
            cursor.close()
        except:
            pass
        try:
            conn.close()
        except:
            pass



 #---------------------------------------------------------------------------------------------------------------

def listar_equipos_baja():
    """Retorna la lista de equipos dados de baja."""
    conn = get_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Equipos WHERE Estado = 'BAJA'")
        equipos = cursor.fetchall()
        return equipos
    except Error as e:
        print(f"❌ Error obteniendo equipos de baja: {e}")
        return []
    finally:
        if 'cursor' in locals():
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def exportar_equipos_activos():
    """Exporta la lista de equipos activos."""
    return listar_equipos_activos(mostrar_todos=False)

def buscar_equipos_avanzado(tipo_equipo=None, marca=None, ubicacion=None, estado=None):
    """Realiza búsqueda avanzada de equipos con filtros opcionales."""
    conn = get_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM Equipos WHERE 1=1"
        params = []
        
        if tipo_equipo:
            query += " AND Tipo_Equipo = %s"
            params.append(tipo_equipo)
        if marca:
            query += " AND Marca = %s"
            params.append(marca)
        if ubicacion:
            query += " AND Ubicacion = %s"
            params.append(ubicacion)
        if estado:
            query += " AND Estado = %s"
            params.append(estado)
            
        cursor.execute(query, params)
        resultados = cursor.fetchall()
        return resultados
        
    except Error as e:
        print(f"❌ Error en búsqueda avanzada: {e}")
        return []
    finally:
        if 'cursor' in locals():
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# ---------------------------------------------------------------------------------------------------------------

def determinar_tipo_equipo(serie):
    """
    Determina el tipo de equipo basado en en qué tabla hija existe
    (Versión simple del primer código)
    """
    conn = get_connection()
    if not conn:
        return "EQUIPO"
    
    try:
        cursor = conn.cursor()
        
        # Verificar en qué tabla hija existe el equipo
        tablas = [
            ('PC', 'pc'),
            ('Radios', 'radio'), 
            ('Impresoras', 'impresora'),
            ('Monitor', 'monitor'),
            ('Tablets', 'tablet'),
            ('Telefonos', 'telefono'),
            ('Ups', 'ups'),
            ('Camaras', 'camara'),
            ('NV_DVR', 'nv_dvr'),
            ('HUB', 'hub'),
            ('Raicecom', 'raicecom'),
            ('ROUTER_INTERNET', 'router'),
            ('Switch', 'switch'),  # ✅ AGREGADO
            ('Decodificadores', 'decodificador'),
            ('Varios', 'varios'),
            ('Radios_Seguridad', 'radio_seguridad'),
            ('Lector_Codigos', 'lector_codigos')
        ]
        
        for tabla, tipo in tablas:
            cursor.execute(f"SELECT COUNT(*) FROM {tabla} WHERE Serie = %s", (serie,))
            if cursor.fetchone()[0] > 0:
                return tipo.upper()
        
        return "EQUIPO"  # Por defecto
        
    except Exception as e:
        print(f"❌ Error determinando tipo para {serie}: {str(e)}")
        return "EQUIPO"
    finally:
        try:
            cursor.close()
        except:
            pass
        try:
            conn.close()
        except:
            pass

# ---------------------------------------------------------------------------------------------------------------

# Función principal para prueba
if __name__ == "__main__":
    print("🔧 PRUEBA DE LA VERSIÓN FUSIONADA")
    print("="*50)
    
    # Probar la función corregida
    equipos = listar_equipos_activos(mostrar_todos=False)
    print(f"\n✅ Total equipos activos: {len(equipos)}")
    
    # Contar switches específicamente
    switches = [e for e in equipos if e.get('tipo_equipo') == 'switch']
    print(f"🔌 Switches encontrados: {len(switches)}")
    
    if switches:
        print("\n📋 Ejemplo de switches:")
        for i, switch in enumerate(switches[:5]):
            print(f"   {i+1}. {switch.get('serie')} - {switch.get('marca')} {switch.get('modelo')}")
            print(f"      IP: {switch.get('ip')}, Sistema Operativo: {switch.get('sistema_operativo')}")
    
    # Hacer diagnóstico de monitores y cámaras
    diagnostico = diagnosticar_monitores_camaras_detallado()