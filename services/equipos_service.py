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
    Retorna lista de equipos activos con TODOS los campos de las tablas específicas
    """
    conn = get_connection()
    if not conn:
        return []

    try:
        cursor = conn.cursor(dictionary=True)

        # CONSULTA COMPLETA con TODOS los campos de todas las tablas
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
            
            -- Campos de otras tablas (para otros tipos de equipos)
            r.Observaciones as radio_observaciones,
            r.Novedad as radio_novedad,
            i.Observaciones as impresora_observaciones,
            i.Novedad as impresora_novedad,
            m.Observaciones as monitor_observaciones,
            m.Novedad as monitor_novedad,
            t.Observaciones as tablet_observaciones,
            u.Observaciones as ups_observaciones,
            u.Novedad as ups_novedad,
            tel.Observaciones as telefono_observaciones,
            c.Observaciones as camara_observaciones,
            nv.Observaciones as nv_dvr_observaciones,
            h.Observaciones as hub_observaciones,
            rc.Observaciones as raicecom_observaciones,
            ri.Observaciones as router_observaciones,
            s.Observaciones as switch_observaciones,
            d.Observaciones as decodificador_observaciones,
            v.Observaciones as varios_observaciones,
            rs.Observaciones as radio_seguridad_observaciones,
            lc.Observaciones as lector_codigos_observaciones
            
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
        WHERE e.Estado = 'ACTIVO'
        ORDER BY e.Tipo_Equipo, e.Serie
        """
        
        cursor.execute(query)
        rows = cursor.fetchall()

        print(f"✅ Se encontraron {len(rows)} equipos activos con TODOS los campos")
        
        # Procesamiento para combinar campos de tablas específicas
        resultados = []
        for row in rows:
            equipo = {}
            
            # Primero, copiar todos los campos base de Equipos
            for key, value in row.items():
                if not key.startswith(('pc_', 'radio_', 'impresora_', 'monitor_', 'tablet_', 
                                     'ups_', 'telefono_', 'camara_', 'nv_dvr_', 'hub_', 
                                     'raicecom_', 'router_', 'switch_', 'decodificador_', 
                                     'varios_', 'radio_seguridad_', 'lector_codigos_')):
                    equipo[key.lower()] = value  # Convertir a minúsculas para frontend
            
            # Determinar el tipo de equipo para saber qué campos específicos usar
            tipo_equipo = (row.get('Tipo_Equipo') or '').lower()
            
            # Combinar campos específicos según el tipo de equipo
            if tipo_equipo and ('cpu' in tipo_equipo or 'pc' in tipo_equipo):
                # Para PC, usar campos de la tabla PC
                for key, value in row.items():
                    if key.startswith('pc_') and value is not None:
                        campo_sin_prefijo = key[3:]  # Remover 'pc_'
                        equipo[campo_sin_prefijo.lower()] = value
            else:
                # Para otros tipos, usar campos específicos de sus tablas
                prefijo_map = {
                    'radio': 'radio_',
                    'impresora': 'impresora_', 
                    'monitor': 'monitor_',
                    'tablet': 'tablet_',
                    'ups': 'ups_',
                    'telefono': 'telefono_',
                    'camara': 'camara_',
                    'nv_dvr': 'nv_dvr_',
                    'hub': 'hub_',
                    'raicecom': 'raicecom_',
                    'router': 'router_',
                    'switch': 'switch_',
                    'decodificador': 'decodificador_',
                    'varios': 'varios_',
                    'radio_seguridad': 'radio_seguridad_',
                    'lector_codigos': 'lector_codigos_'
                }
                
                for tipo, prefijo in prefijo_map.items():
                    if tipo_equipo and tipo in tipo_equipo:
                        for key, value in row.items():
                            if key.startswith(prefijo) and value is not None:
                                campo_sin_prefijo = key[len(prefijo):]
                                equipo[campo_sin_prefijo.lower()] = value
                        break
            
            # Asegurar campos críticos
            if 'tipo_equipo' not in equipo:
                equipo['tipo_equipo'] = tipo_equipo or 'equipo'
            
            # Normalizar nombres de campos para consistencia
            equipo['serie'] = equipo.get('serie', '')
            equipo['responsable'] = equipo.get('responsable', '')
            equipo['ubicacion'] = equipo.get('ubicacion', '')
            equipo['estado'] = equipo.get('estado', 'ACTIVO')
            
            resultados.append(equipo)

        print(f"🚀 Equipos procesados con TODOS los campos: {len(resultados)}")
        
        # Debug: mostrar campos del primer equipo PC (CON VERIFICACIÓN DE NONE)
        if resultados:
            primer_pc = None
            for e in resultados:
                tipo_equipo = e.get('tipo_equipo')
                if tipo_equipo and ('cpu' in tipo_equipo or 'pc' in tipo_equipo):
                    primer_pc = e
                    break
            
            if primer_pc:
                print(f"🔍 Primer equipo PC campos: {len(primer_pc)} campos")
                campos_pc = [k for k in primer_pc.keys() if not k.startswith('_')]
                print(f"📋 Campos disponibles: {campos_pc[:20]}...")  # Mostrar primeros 20 campos
                
                # Debug específico: verificar campos de PC
                campos_importantes = ['nombre_equipo', 'tipo_equipo', 'ip', 'ubicacion_especifica', 
                                    'area_dependiente', 'sistema_operativo', 'ram', 'disco_duro']
                print("🔍 Campos importantes de PC:")
                for campo in campos_importantes:
                    valor = primer_pc.get(campo, 'NO EXISTE')
                    print(f"   {campo}: {valor}")
        
        return resultados

    except Exception as e:
        print(f"❌ Error en listar_equipos_activos: {str(e)}")
        import traceback
        print(f"🔍 Traceback: {traceback.format_exc()}")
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

