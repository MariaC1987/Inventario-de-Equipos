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
        
        else:
            # Para otras tablas, intentamos solo con Observaciones que es común
            try:
                query = f"SELECT Observaciones FROM {tipo_upper} WHERE Serie = %s"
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


#---------------------------------------------------------------------------------------------------------------

# ✅ FUNCIONES MEJORADAS CON MANEJO CORRECTO DE CONEXIONES

def listar_equipos_activos():
    """
    Retorna lista de equipos activos con TODOS los campos
    VERSIÓN COMPLETA CON TODAS LAS TABLAS
    """
    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)
        
        # CONSULTA COMPLETA con TODAS las tablas y TODOS los campos importantes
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
            
            -- Campos de Radios
            r.Observaciones as radio_observaciones,
            r.Novedad as radio_novedad,
            r.Ubicacion_Especifica as radio_ubicacion_especifica,
            r.Ubicacion_Anterior as radio_ubicacion_anterior,
            r.Placa as radio_placa,
            r.Para_Revisar_Placa as radio_para_revisar_placa,
            r.Tipo_Equipo as radio_tipo_equipo,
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
            rs.Tipo_Equipo as radio_seguridad_tipo_equipo,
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
            i.Tipo_Equipo as impresora_tipo_equipo,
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
            m.Tipo_Equipo as monitor_tipo_equipo,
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
            u.Tipo_Equipo as ups_tipo_equipo,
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
            
            -- Campos de Decodificadores (NOTA: Campo es Numero_Tatjeta, no Numero_Tarjeta)
            d.Item as decodificador_item,
            d.Tipo_Equipo as decodificador_tipo_equipo,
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
            v.Tipo_Equipo as varios_tipo_equipo,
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
            c.Tipo_Equipo as camara_tipo_equipo,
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
            nv.Tipo_Equipo as nv_dvr_tipo_equipo,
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
            h.Tipo_Equipo as hub_tipo_equipo,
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
            rc.Tipo_Equipo as raicecom_tipo_equipo,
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
            ri.Tipo_Equipo as router_tipo_equipo,
            ri.Marca as router_marca,
            ri.Modelo as router_modelo,
            ri.Observaciones as router_observaciones,
            
            -- Campos de Switch
            s.Item as switch_item,
            s.Cant as switch_cant,
            s.Ubicacion_Especifica as switch_ubicacion_especifica,
            s.Ubicacion as switch_ubicacion,
            s.IP as switch_ip,
            s.Placa as switch_placa,
            s.Placa_Homologada as switch_placa_homologada,
            s.Marca as switch_marca,
            s.Modelo as switch_modelo,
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
            t.Tipo_Equipo as telefono_tipo_equipo,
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
            tb.Tipo_Equipo as tablet_tipo_equipo,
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
            lc.Tipo_Equipo as lector_codigos_tipo_equipo,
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
        LEFT JOIN Radios r ON e.Serie = r.Serie
        LEFT JOIN Radios_Seguridad rs ON e.Serie = rs.Serie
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
        LEFT JOIN Switch s ON e.Serie = s.Serie
        LEFT JOIN Telefonos t ON e.Serie = t.Serie
        LEFT JOIN Tablets tb ON e.Serie = tb.Serie
        LEFT JOIN Lector_Codigos lc ON e.Serie = lc.Serie
        
        WHERE e.Estado = 'ACTIVO'
        ORDER BY e.Tipo_Equipo, e.Serie
        """
        
        cursor.execute(query)
        rows = cursor.fetchall()

        print(f"✅ Se encontraron {len(rows)} equipos activos")
        
        resultados = []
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
            
            # 2. Determinar tipo y agregar campos específicos
            tipo_equipo = (row.get('Tipo_Equipo') or '').lower()
            
            # ========== PC ==========
            if ('cpu' in tipo_equipo or 'pc' in tipo_equipo or 
                'todo en uno' in tipo_equipo or 
                'portatil' in tipo_equipo or 
                'escritorio' in tipo_equipo or 
                'servidor' in tipo_equipo or
                'nuc' in tipo_equipo):
                
                for key, value in row.items():
                    if key.startswith('pc_') and value is not None:
                        campo_sin_prefijo = key[3:]  # Remover 'pc_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== RADIO ==========
            elif 'radio' in tipo_equipo and 'seguridad' not in tipo_equipo:
                for key, value in row.items():
                    if key.startswith('radio_') and value is not None:
                        campo_sin_prefijo = key[6:]  # Remover 'radio_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== RADIO SEGURIDAD ==========
            elif 'radio' in tipo_equipo and 'seguridad' in tipo_equipo:
                for key, value in row.items():
                    if key.startswith('radio_seguridad_') and value is not None:
                        campo_sin_prefijo = key[16:]  # Remover 'radio_seguridad_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== IMPRESORA ==========
            elif ('impresora' in tipo_equipo or 'printer' in tipo_equipo or
                  'multifuncional' in tipo_equipo or 'matricial' in tipo_equipo or
                  'termica' in tipo_equipo or 'fotografica' in tipo_equipo or
                  'ecotank' in tipo_equipo or 'etiquetas' in tipo_equipo):
                
                for key, value in row.items():
                    if key.startswith('impresora_') and value is not None:
                        campo_sin_prefijo = key[10:]  # Remover 'impresora_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== MONITOR ==========
            elif ('monitor' in tipo_equipo or 'televisor' in tipo_equipo or
                  'pantalla' in tipo_equipo):
                
                for key, value in row.items():
                    if key.startswith('monitor_') and value is not None:
                        campo_sin_prefijo = key[8:]  # Remover 'monitor_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== UPS ==========
            elif ('ups' in tipo_equipo or 'bateria' in tipo_equipo or
                  'batería' in tipo_equipo):
                
                for key, value in row.items():
                    if key.startswith('ups_') and value is not None:
                        campo_sin_prefijo = key[4:]  # Remover 'ups_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== DECODIFICADOR ==========
            elif 'decodificador' in tipo_equipo:
                for key, value in row.items():
                    if key.startswith('decodificador_') and value is not None:
                        campo_sin_prefijo = key[14:]  # Remover 'decodificador_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== VARIOS ==========
            elif ('antena' in tipo_equipo or 'bocina' in tipo_equipo or
                  'plastificadora' in tipo_equipo or 'reconocimiento facial' in tipo_equipo or
                  'sistema meteorologico' in tipo_equipo or 'teclado lcd' in tipo_equipo or
                  'varios' in tipo_equipo):
                
                for key, value in row.items():
                    if key.startswith('varios_') and value is not None:
                        campo_sin_prefijo = key[7:]  # Remover 'varios_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== CAMARA ==========
            elif ('camara' in tipo_equipo or 'cámara' in tipo_equipo or
                  'minidomo' in tipo_equipo):
                
                for key, value in row.items():
                    if key.startswith('camara_') and value is not None:
                        campo_sin_prefijo = key[7:]  # Remover 'camara_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== NV_DVR ==========
            elif ('nvr' in tipo_equipo or 'dvr' in tipo_equipo):
                for key, value in row.items():
                    if key.startswith('nv_dvr_') and value is not None:
                        campo_sin_prefijo = key[7:]  # Remover 'nv_dvr_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== HUB ==========
            elif ('hub' in tipo_equipo or 'receptor video' in tipo_equipo):
                for key, value in row.items():
                    if key.startswith('hub_') and value is not None:
                        campo_sin_prefijo = key[4:]  # Remover 'hub_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== RAICECOM ==========
            elif ('raicecom' in tipo_equipo or 'raisecom' in tipo_equipo):
                for key, value in row.items():
                    if key.startswith('raicecom_') and value is not None:
                        campo_sin_prefijo = key[9:]  # Remover 'raicecom_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== ROUTER/INTERNET ==========
            elif ('router' in tipo_equipo or 'access point' in tipo_equipo or
                  'firewall' in tipo_equipo):
                
                for key, value in row.items():
                    if key.startswith('router_') and value is not None:
                        campo_sin_prefijo = key[7:]  # Remover 'router_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== SWITCH ==========
            elif 'switch' in tipo_equipo:
                for key, value in row.items():
                    if key.startswith('switch_') and value is not None:
                        campo_sin_prefijo = key[7:]  # Remover 'switch_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== TELEFONO ==========
            elif ('telefono' in tipo_equipo or 'teléfono' in tipo_equipo):
                for key, value in row.items():
                    if key.startswith('telefono_') and value is not None:
                        campo_sin_prefijo = key[9:]  # Remover 'telefono_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== TABLET ==========
            elif ('tablet' in tipo_equipo):
                for key, value in row.items():
                    if key.startswith('tablet_') and value is not None:
                        campo_sin_prefijo = key[7:]  # Remover 'tablet_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== LECTOR DE CÓDIGOS ==========
            elif ('lector' in tipo_equipo and ('codigo' in tipo_equipo or 'código' in tipo_equipo)):
                for key, value in row.items():
                    if key.startswith('lector_codigos_') and value is not None:
                        campo_sin_prefijo = key[15:]  # Remover 'lector_codigos_'
                        equipo[campo_sin_prefijo.lower()] = value
            
            # ========== TIPO DESCONOCIDO ==========
            else:
                print(f"⚠️  Tipo no reconocido: {tipo_equipo} para serie: {row.get('Serie')}")
            
            # 3. Asegurar campos críticos
            equipo['serie'] = equipo.get('serie', row.get('Serie', ''))
            equipo['tipo_equipo'] = equipo.get('tipo_equipo', tipo_equipo or 'equipo')
            equipo['ubicacion'] = equipo.get('ubicacion', row.get('Ubicacion', ''))
            equipo['responsable'] = equipo.get('responsable', row.get('Responsable', ''))
            equipo['estado'] = equipo.get('estado', 'ACTIVO')
            
            # 4. Manejar campos especiales de ubicación
            # Para tablas que usan 'ubicacion' en lugar de 'ubicacion_general'
            if 'ubicacion' in equipo and 'ubicacion_general' not in equipo:
                equipo['ubicacion_general'] = equipo['ubicacion']
            
            resultados.append(equipo)
        
        # Estadísticas
        tipos_count = {}
        for e in resultados:
            tipo = e.get('tipo_equipo', 'SIN_TIPO')
            tipos_count[tipo] = tipos_count.get(tipo, 0) + 1
        
        print("\n📊 RESUMEN POR TIPO:")
        for tipo, cantidad in sorted(tipos_count.items()):
            print(f"   • {tipo}: {cantidad} equipos")
        
        # Debug: mostrar que campos se están trayendo
        print("\n🔍 VERIFICACIÓN DE CAMPOS:")
        tipos_procesados = set()
        for e in resultados[:10]:  # Solo primeros 10 para debug
            tipo = e.get('tipo_equipo', 'SIN_TIPO')
            if tipo not in tipos_procesados:
                tipos_procesados.add(tipo)
                campos = list(e.keys())
                print(f"\n   {tipo}:")
                print(f"   • Total campos: {len(campos)}")
                print(f"   • Campos importantes: ", end="")
                campos_importantes = ['serie', 'nombre_equipo', 'marca', 'modelo', 'ip', 'ubicacion', 'observaciones']
                for campo in campos_importantes:
                    if campo in e:
                        print(f"{campo} ✓ ", end="")
                print()
        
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
        todos = listar_equipos_activos()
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
            p.Backup_Claro as pc_backup_claro
            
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
        LEFT JOIN Switch s ON e.Serie = s.Serie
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
        
        # Determinar tipo y combinar campos específicos
        tipo_equipo = (row.get('Tipo_Equipo') or '').lower()
        
        if tipo_equipo and ('cpu' in tipo_equipo or 'pc' in tipo_equipo):
            for key, value in row.items():
                if key.startswith('pc_') and value is not None:
                    campo_sin_prefijo = key[3:]
                    equipo[campo_sin_prefijo.lower()] = value
        
        # Asegurar campos críticos
        if 'tipo_equipo' not in equipo:
            equipo['tipo_equipo'] = tipo_equipo or 'equipo'
            
        equipo['serie'] = equipo.get('serie', '')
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

# Funciones adicionales para manejo directo de la base de datos (cuando no hay SP)

def obtener_equipos_directo():
    """Obtiene todos los equipos activos directamente (fallback si no hay SP)"""
    conn = get_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor(dictionary=True)
        query = """
        SELECT e.*, u.Ubicacion_Especifica 
        FROM Equipos e 
        LEFT JOIN Ubicaciones u ON e.Ubicacion = u.Ubicacion 
        WHERE e.Estado = 'ACTIVO'
        """
        cursor.execute(query)
        equipos = cursor.fetchall()
        return equipos
    except Exception as e:
        print(f"Error al obtener equipos: {e}")
        return []
    finally:
        if 'cursor' in locals():
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def obtener_equipo_por_serie_directo(serie):
    """Obtiene un equipo por serie directamente (fallback si no hay SP)"""
    conn = get_connection()
    if not conn:
        return None
    
    try:
        cursor = conn.cursor(dictionary=True)
        query = "SELECT * FROM Equipos WHERE Serie = %s"
        cursor.execute(query, (serie,))
        equipo = cursor.fetchone()
        return equipo
    except Exception as e:
        print(f"Error al obtener equipo: {e}")
        return None
    finally:
        if 'cursor' in locals():
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

# ---------------------------------------------------------------------------------------------------------------

# Funciones utilitarias para validación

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

# ✅ ELIMINAR FUNCIONES QUE USAN PROCEDIMIENTOS ALMACENADOS PROBLEMÁTICOS
# (Mantener solo las funciones directas que sabemos que funcionan)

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
# ✅ FUNCIONES QUE FALTAN - AGREGAR AL FINAL DEL ARCHIVO
# ---------------------------------------------------------------------------------------------------------------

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

def registrar_baja_equipo(serie, fecha_baja, equipo_reemplazo):
    """Registra la baja de un equipo con fecha y posible equipo de reemplazo."""
    conn = get_connection()
    if not conn:
        return {"error": "No se pudo conectar a la base de datos"}
    
    try:
        cursor = conn.cursor()
        query = "UPDATE Equipos SET Estado = 'BAJA', Fecha_Baja = %s, Equipo_Reemplazo = %s WHERE Serie = %s"
        cursor.execute(query, (fecha_baja, equipo_reemplazo, serie))
        conn.commit()
        
        if cursor.rowcount > 0:
            return {"message": "Baja registrada correctamente"}
        else:
            return {"error": "No se encontró el equipo para dar de baja"}
            
    except Error as e:
        print(f"❌ Error registrando baja: {e}")
        conn.rollback()
        return {"error": f"Error al registrar baja: {str(e)}"}
    finally:
        if 'cursor' in locals():
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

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
    return listar_equipos_activos()  # Usamos la misma función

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


#---------------------------------------------------------------------------------------------------------------
def determinar_tipo_equipo(serie):
    """
    Determina el tipo de equipo basado en en qué tabla hija existe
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
            ('Switch', 'switch'),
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

