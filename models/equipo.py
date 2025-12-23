class Ubicacion:
    """ Modelo para la tabla Ubicaciones"""
    def __init__(self, ubicacion, ubicacion_especifica=None, ubicacion_anterior=None):
        self.ubicacion = ubicacion  # Clave primaria, nombre o código de la ubicación
        self.ubicacion_especifica = ubicacion_especifica  # Detalles adicionales opcionales
        self.ubicacion_anterior = ubicacion_anterior      # Registro histórico opcional

    def validar(self):
        if not self.ubicacion:
            raise ValueError("El campo 'ubicacion' es obligatorio")

#-------------------------------------------------------------------------------------------------------------------------

class Equipo:
    """ Modelo que representa la tabla Equipos.
        Cada atributo corresponde a una columna de la tabla."""

    def __init__(self, serie, tipo_equipo=None, placa=None, placa_homologada=None, placa_2014=None,
                 modelo=None, marca=None, nombre_equipo=None, ubicacion=None, responsable=None,
                 estado='ACTIVO', fecha_baja=None, equipo_reemplazo=None, estado_registro='BORRADOR',
                 foto_url=None):
        self.serie = serie                      # Llave primaria única del equipo
        self.tipo_equipo = tipo_equipo          # Tipo general, e.g., CPU, RADIO
        self.placa = placa                      # Placa única, posiblemente nula
        self.placa_homologada = placa_homologada
        self.placa_2014 = placa_2014
        self.modelo = modelo                    # Modelo del equipo (obligatorio)
        self.marca = marca                      # Marca fabricante
        self.nombre_equipo = nombre_equipo      # Nombre asignado al equipo
        self.ubicacion = ubicacion              # Ubicación general
        self.responsable = responsable          # Persona responsable del equipo
        self.estado = estado                    # Estado: ACTIVO, BAJA, etc.
        self.fecha_baja = fecha_baja            # Fecha en que fue dado de baja si aplica
        self.equipo_reemplazo = equipo_reemplazo # Serie de equipo que lo reemplaza si aplica
        self.estado_registro = estado_registro  # Estado del registro: BORRADOR o COMPLETO
        self.foto_url = foto_url     # <-- Asignación del nuevo campo

    def validar(self):
        """ Validaciones simples que pueden crecer conforme a tus reglas.
            Lanzará un ValueError si falta un dato obligatorio. """
        if not self.serie:
            raise ValueError("La serie es obligatoria")
        if not self.modelo:
            raise ValueError("El modelo es obligatorio")
        # Puedes agregar más validaciones que consideres necesarias

#-------------------------------------------------------------------------------------------------------------------------

# models/models.py

class PC:
    """
    Clase que representa la tabla PC en la base de datos.
    Sus atributos reflejan las columnas y los valores por defecto definidos ahí.
    """

    def __init__(self,
                 serie,                        # Llave primaria única
                 observaciones=None,           # Comentarios u observaciones generales
                 novedad='PENDIENTE',          # Estado inicial de novedades, por defecto 'PENDIENTE'
                 ubicacion_especifica=None,    # Ubicación específica dentro del lugar
                 ubicacion_anterior=None,      # Ubicación pasada previa
                 placa_2014=None,              # Número de placa del año 2014 (si aplica)
                 placa=None,                   # Número de placa actual
                 placa_homologada=None,        # Placa homologada única
                 nombre_equipo=None,            # Nombre asignado al equipo
                 tipo_equipo=None,             # Tipo de equipo (ejemplo: 'TODO EN UNO', 'CPU', etc.)
                 marca=None,                   # Marca de fabricante
                 modelo=None,                  # Modelo del equipo
                 ip=None,                     # Dirección IP asignada
                 formato_entrega=None,         # Formato de entrega (SI/NO)
                 formato_traslado=None,        # Formato de traslado (SI/NO)
                 correo=None,                  # Correo asociado
                 usuario_red=None,             # Usuario de red principal
                 usuario_red3=None,            # Usuario de red secundario
                 office=None,                  # Versión Office instalada
                 version=None,                 # Versión software
                 ram=None,                    # Cantidad de memoria RAM
                 disco_duro=None,              # Capacidad del disco duro
                 tipo_disco=None,              # Tipo de disco (HDD, SSD)
                 procesador=None,              # Procesador del equipo
                 dominio=None,                 # Dominio en red
                 software_zeus=None,           # Software Zeus instalado
                 antivirus=None,               # Antivirus instalado
                 version2=None,                # Otra versión de software o antivirus
                 verificacion_antiv=None,      # Resultado de verificación antivirus
                 activado='NO',                # Estado activado (SI/NO), por defecto NO
                 sistema_operativo=None,       # Sistema operativo instalado
                 activo='SI',                  # Estado activo (SI/NO), por defecto SI
                 licencia_windows=None,        # Clave/licencia de Windows
                 nombre_quien_entrega=None,    # Nombre de quien entregó el equipo
                 nombre_responsable=None,      # Nombre del responsable de uso
                 ubicacion_general=None,       # Ubicación general
                 area_dependiente=None,        # Área o departamento al que pertenece
                 estado='PENDIENTE',           # Estado general (por defecto 'PENDIENTE')
                 verificado='PENDIENTE',       # Estado de verificación (por defecto 'PENDIENTE')
                 limpieza_temporales=None,     # Flag limpieza temporales (SI/NO)
                 actualizacion_general=None,   # Flag actualización sistema (SI/NO)
                 actualizacion_antivirus=None, # Flag actualización antivirus (SI/NO)
                 fecha_inicio_garantia=None,   # Fecha de inicio garantía
                 tiempo_garantia=None,          # Duración de garantía
                 fin_garantia=None,             # Fecha fin garantía
                 backup_claro='NO'             # Backup activado (SI/NO), por defecto NO
                 ):
        self.serie = serie
        self.observaciones = observaciones
        self.novedad = novedad
        self.ubicacion_especifica = ubicacion_especifica
        self.ubicacion_anterior = ubicacion_anterior
        self.placa_2014 = placa_2014
        self.placa = placa
        self.placa_homologada = placa_homologada
        self.nombre_equipo = nombre_equipo
        self.tipo_equipo = tipo_equipo
        self.marca = marca
        self.modelo = modelo
        self.ip = ip
        self.formato_entrega = formato_entrega
        self.formato_traslado = formato_traslado
        self.correo = correo
        self.usuario_red = usuario_red
        self.usuario_red3 = usuario_red3
        self.office = office
        self.version = version
        self.ram = ram
        self.disco_duro = disco_duro
        self.tipo_disco = tipo_disco
        self.procesador = procesador
        self.dominio = dominio
        self.software_zeus = software_zeus
        self.antivirus = antivirus
        self.version2 = version2
        self.verificacion_antiv = verificacion_antiv
        self.activado = activado
        self.sistema_operativo = sistema_operativo
        self.activo = activo
        self.licencia_windows = licencia_windows
        self.nombre_quien_entrega = nombre_quien_entrega
        self.nombre_responsable = nombre_responsable
        self.ubicacion_general = ubicacion_general
        self.area_dependiente = area_dependiente
        self.estado = estado
        self.verificado = verificado
        self.limpieza_temporales = limpieza_temporales
        self.actualizacion_general = actualizacion_general
        self.actualizacion_antivirus = actualizacion_antivirus
        self.fecha_inicio_garantia = fecha_inicio_garantia
        self.tiempo_garantia = tiempo_garantia
        self.fin_garantia = fin_garantia
        self.backup_claro = backup_claro

    def validar(self):
        """
        Validaciones básicas para asegurar datos clave antes de usar/inserción.
        Lanza ValueError si falta algo obligatorio.
        """
        if not self.serie:
            raise ValueError("La serie es obligatoria")
        if not self.modelo:
            raise ValueError("El modelo es obligatorio")
        if not self.tipo_equipo:
            raise ValueError("El tipo de equipo es obligatorio")
        if not self.area_dependiente:
            raise ValueError("El área dependiente es obligatoria")
        # Puedes agregar más reglas según necesidad

#-------------------------------------------------------------------------------------------------------------------------

class Radio:
    """ Modelo para equipos tipo Radio. """
    def __init__(self, 
                 serie, 
                 observaciones=None,
                 novedad='PENDIENTE',
                 ubicacion_especifica=None,
                 ubicacion_anterior=None,
                 placa=None,
                 para_revisar_placa=None,
                 tipo_equipo='RADIO',
                 marca=None,
                 modelo=None,
                 nombre=None, 
                 acta_entrega=None,
                 traslado=None,
                 nombre_responsable=None,
                 ubicacion_general=None,
                 area_dependiente=None,
                 verificado_por_activos=None):
        
        self.serie = serie
        self.observaciones = observaciones
        self.novedad = novedad
        self.ubicacion_especifica = ubicacion_especifica
        self.ubicacion_anterior = ubicacion_anterior
        self.placa = placa
        self.para_revisar_placa = para_revisar_placa
        self.tipo_equipo = tipo_equipo
        self.marca = marca
        self.modelo = modelo
        self.nombre = nombre
        self.acta_entrega = acta_entrega
        self.traslado = traslado
        self.nombre_responsable = nombre_responsable
        self.ubicacion_general = ubicacion_general
        self.area_dependiente = area_dependiente
        self.verificado_por_activos = verificado_por_activos


    def validar(self):
        if not self.serie:
            raise ValueError("La serie del Radio es obligatoria")

#-------------------------------------------------------------------------------------------------------------------------

class Radios_Seguridad:
    """ Modelo para equipos tipo Radios de Seguridad. """
    def __init__(self, 
                 serie, 
                 observaciones=None,
                 ubicacion_especifica=None,
                 marca=None,
                 modelo=None,
                 tipo_equipo='RADIO SEGURIDAD',
                 placa=None,
                 ubicacion_general=None,
                 area_dependiente=None,
                ):
        
        self.serie = serie
        self.observaciones = observaciones
        self.ubicacion_especifica = ubicacion_especifica
        self.marca = marca
        self.modelo = modelo
        self.tipo_equipo = tipo_equipo
        self.placa = placa
        self.ubicacion_general = ubicacion_general
        self.area_dependiente = area_dependiente

    def validar(self):
        if not self.serie:
            raise ValueError("La serie del Radio de Seguridad es obligatoria")

#-------------------------------------------------------------------------------------------------------------------------

class Impresoras:
    """ Modelo para equipos tipo Impresoras. """
    def __init__(self, 
                 serie, 
                 observaciones=None,
                 novedad='PENDIENTE',
                 ubicacion_especifica=None,
                 ubicacion_anterior=None,
                 placa_2014=None,
                 placa=None,
                 placa_homologada=None,
                 tipo_equipo='IMPRESORA',
                 marca=None,
                 modelo=None,
                 acta_entrega=None,
                 acta_traslado=None,
                 nombre=None,
                 ip=None,
                 nombre_responsable=None,
                 ubicacion_general=None,
                 area_dependiente=None,
                 estado=None,
                 verificado_por_activos=None):
        
        self.serie = serie
        self.observaciones = observaciones
        self.novedad = novedad
        self.ubicacion_especifica = ubicacion_especifica
        self.ubicacion_anterior = ubicacion_anterior
        self.placa_2014 = placa_2014
        self.placa = placa
        self.placa_homologada = placa_homologada
        self.tipo_equipo = tipo_equipo
        self.marca = marca
        self.modelo = modelo
        self.acta_entrega = acta_entrega
        self.acta_traslado = acta_traslado
        self.nombre = nombre
        self.ip = ip
        self.nombre_responsable = nombre_responsable
        self.ubicacion_general = ubicacion_general
        self.area_dependiente = area_dependiente
        self.estado = estado
        self.verificado_por_activos = verificado_por_activos


    def validar(self):
        if not self.serie:
            raise ValueError("La serie de la Impresora es obligatoria")
# Puedes continuar agregando más clases (Impresora, Monitor, etc.) siguiendo este patrón

#-------------------------------------------------------------------------------------------------------------------------

class Monitor:
    """ Modelo para equipos tipo Monitor. """
    def __init__(self, 
                 serie, 
                 observaciones=None,
                 item=None,
                 novedad='PENDIENTE',
                 ubicacion_especifica=None,
                 ubicacion_anterior=None,
                 placa_2014=None,
                 placa=None,
                 placa_homologada=None,
                 marca=None,
                 modelo=None,
                 tipo_equipo='MONITOR',
                 nombre_responsable=None,
                 ubicacion_general=None,
                 area_dependiente=None,
                 estado=None,
                 verificado_por_activos=None):
        
        self.serie = serie
        self.observaciones = observaciones
        self.item = item
        self.novedad = novedad
        self.ubicacion_especifica = ubicacion_especifica
        self.ubicacion_anterior = ubicacion_anterior
        self.placa_2014 = placa_2014
        self.placa = placa
        self.placa_homologada = placa_homologada
        self.marca = marca
        self.modelo = modelo
        self.tipo_equipo = tipo_equipo
        self.nombre_responsable = nombre_responsable
        self.ubicacion_general = ubicacion_general
        self.area_dependiente = area_dependiente
        self.estado = estado
        self.verificado_por_activos = verificado_por_activos


    def validar(self):
        if not self.serie:
            raise ValueError("La serie del Monitor es obligatoria")

#-------------------------------------------------------------------------------------------------------------------------

class ups:
    """ Modelo para equipos tipo UPS. """
    def __init__(self, 
                 serie, 
                 item=None,
                 novedad='PENDIENTE',
                 ubicacion_especifica=None,
                 ubicacion_anterior=None,
                 placa_2014=None,
                 placa=None,
                 placa_homologada=None,
                 tipo_equipo='UPS',
                 marca=None,
                 modelo=None,
                 cabidades=None, 
                 nombre_responsable=None,
                 ubicacion_general=None,
                 area_dependiente=None,
                 observaciones=None,
                 estado=None,
                 verificado=None, 
                 acta_entrega=None
                 ):
        
        self.serie = serie
        self.item = item
        self.novedad = novedad
        self.ubicacion_especifica = ubicacion_especifica
        self.ubicacion_anterior = ubicacion_anterior
        self.placa_2014 = placa_2014
        self.placa = placa
        self.placa_homologada = placa_homologada    
        self.tipo_equipo = tipo_equipo
        self.marca = marca
        self.modelo = modelo
        self.cabidades = cabidades
        self.nombre_responsable = nombre_responsable
        self.ubicacion_general = ubicacion_general
        self.area_dependiente = area_dependiente
        self.observaciones = observaciones
        self.estado = estado
        self.verificado = verificado
        self.acta_entrega = acta_entrega


    def validar(self):
        if not self.serie:
            raise ValueError("La serie del UPS es obligatoria")
        
#-------------------------------------------------------------------------------------------------------------------------

class Decodificadores:
    """ Modelo para equipos tipo Decodificadores. """
    def __init__(self, 
                 serie, 
                 item=None,
                 tipo_equipo='DECODIFICADOR',
                 numero_tarjeta=None,
                 id=None,
                 modelo=None,
                 suscripcion=None,
                 marca=None,
                 ubicacion_especifica=None,
                 ubicacion=None,
                 novedad='PENDIENTE',
                 observaciones=None,
                 ):
        
        self.serie = serie
        self.item = item
        self.tipo_equipo = tipo_equipo
        self.numero_tarjeta = numero_tarjeta
        self.id = id
        self.modelo = modelo
        self.suscripcion = suscripcion            
        self.marca = marca
        self.ubicacion_especifica = ubicacion_especifica
        self.ubicacion = ubicacion
        self.novedad = novedad
        self.observaciones = observaciones  


    def validar(self):
        if not self.serie:
            raise ValueError("La serie del Decodificador es obligatoria")
        

#-------------------------------------------------------------------------------------------------------------------------

class Varios:
    """ Modelo para equipos tipo Varios. """
    def __init__(self, 
                 serie, 
                 item=None,
                 cant=None,
                 ip=None,
                 placa=None,
                 tipo_equipo='VARIOS',
                 modelo=None,
                 marca=None,
                 ubicacion_especifica=None,
                 ubicacion=None,
                 dependencia=None,
                 novedad='PENDIENTE',
                 observaciones=None,
):
        
        self.serie = serie
        self.item = item
        self.cant = cant
        self.ip = ip
        self.placa = placa
        self.tipo_equipo = tipo_equipo
        self.modelo = modelo
        self.marca = marca
        self.ubicacion_especifica = ubicacion_especifica
        self.ubicacion = ubicacion
        self.dependencia = dependencia
        self.novedad = novedad
        self.observaciones = observaciones
        
    def validar(self):
        if not self.serie:
            raise ValueError("La serie del equipo Varios es obligatoria")
        
#-------------------------------------------------------------------------------------------------------------------------

class camaras:
    """ Modelo para equipos tipo Camaras. """
    def __init__(self, 
                 serie, 
                 item=None,
                 cant=None,
                 ip=None,
                 placa=None,
                 tipo_equipo='CAMARA',
                 modelo=None,
                 marca=None,
                 ubicacion_especifica=None,
                 ubicacion=None,
                 novedad='PENDIENTE',
                 observaciones=None,
):
        
        self.serie = serie
        self.item = item
        self.cant = cant
        self.ip = ip
        self.placa = placa
        self.tipo_equipo = tipo_equipo
        self.modelo = modelo
        self.marca = marca
        self.ubicacion_especifica = ubicacion_especifica
        self.ubicacion = ubicacion
        self.novedad = novedad
        self.observaciones = observaciones
        
    def validar(self):
        if not self.serie:
            raise ValueError("La serie del equipo Camaras es obligatoria")

#-------------------------------------------------------------------------------------------------------------------------

class NV_DVR:
    """ Modelo para equipos tipo NV_DVR. """
    def __init__(self, 
                 serie, 
                 item=None,
                 cant=None,
                 ip=None,
                 placa=None,
                 tipo_equipo='NV_DVR',
                 modelo=None,
                 marca=None,
                 ubicacion_especifica=None,
                 ubicacion=None,
                 dependencia='SEGURIDAD',
                 novedad='PENDIENTE',
                 observaciones=None,
):
        
        self.serie = serie
        self.item = item
        self.cant = cant
        self.ip = ip
        self.placa = placa
        self.tipo_equipo = tipo_equipo
        self.modelo = modelo
        self.marca = marca
        self.ubicacion_especifica = ubicacion_especifica
        self.ubicacion = ubicacion
        self.dependencia = dependencia
        self.novedad = novedad
        self.observaciones = observaciones
        
    def validar(self):
        if not self.serie:
            raise ValueError("La serie del equipo NV_DVR es obligatoria")

#-------------------------------------------------------------------------------------------------------------------------

class HUB:
    """ Modelo para equipos tipo HUB_RECEPTOR_VIDEO """
    def __init__(self, 
                 serie, 
                 item=None,
                 cant=None,
                 ubicacion_especifica=None,
                 ubicacion=None,
                 ip=None,
                 placa=None,
                 tipo_equipo='HUB_RECEPTOR_VIDEO',
                 marca=None,
                 modelo=None,
                 novedad='PENDIENTE',
                 observaciones=None,
                 ):
        
        self.serie = serie
        self.item = item
        self.cant = cant
        self.ubicacion_especifica = ubicacion_especifica
        self.ubicacion = ubicacion
        self.ip = ip
        self.placa = placa
        self.tipo_equipo = tipo_equipo
        self.marca = marca
        self.modelo = modelo
        self.novedad='PENDIENTE',          # Estado inicial de novedades, por defecto 'PENDIENTE'
        self.observaciones = observaciones

    def validar(self):
        if not self.serie:
            raise ValueError("La serie del equipo HUB_RECEPTOR_VIDEO es obligatoria")

#-------------------------------------------------------------------------------------------------------------------------

class raicecom:
    """ Modelo para equipos tipo RAICECOM """
    def __init__(self, 
                 serie, 
                 item=None,
                 cant=None,
                 ubicacion_especifica=None,
                 ubicacion=None,
                 ip=None,
                 placa=None,
                 tipo_equipo='RAICECOM',
                 marca=None,
                 modelo=None,
                 novedad='PENDIENTE',
                 observaciones=None,
                 ):
        
        self.serie = serie
        self.item = item
        self.cant = cant
        self.ubicacion_especifica = ubicacion_especifica
        self.ubicacion = ubicacion
        self.ip = ip
        self.placa = placa
        self.tipo_equipo = tipo_equipo
        self.marca = marca
        self.modelo = modelo
        self.novedad='PENDIENTE',          # Estado inicial de novedades, por defecto 'PENDIENTE'
        self.observaciones = observaciones    
    
    def validar(self):
        if not self.serie:
            raise ValueError("La serie del equipo RAICECOM es obligatoria")

#-------------------------------------------------------------------------------------------------------------------------

class router_internet:
    """ Modelo para equipos tipo ROUTER_INTERNET """
    def __init__(self, 
                 serie, 
                 item=None,
                 cant=None,
                 ubicacion_especifica=None,
                 ubicacion=None,
                 ip=None,
                 placa=None,
                 tipo_equipo='ROUTER_INTERNET',
                 marca=None,
                 modelo=None,
                 novedad='PENDIENTE',
                 observaciones=None,
                 ):
        
        self.serie = serie
        self.item = item
        self.cant = cant
        self.ubicacion_especifica = ubicacion_especifica
        self.ubicacion = ubicacion
        self.ip = ip
        self.placa = placa
        self.tipo_equipo = tipo_equipo
        self.marca = marca
        self.modelo = modelo
        self.novedad='PENDIENTE',          # Estado inicial de novedades, por defecto 'PENDIENTE'
        self.observaciones = observaciones

    def validar(self):
        if not self.serie:
            raise ValueError("La serie del equipo ROUTER_INTERNET es obligatoria")
        
#-------------------------------------------------------------------------------------------------------------------------

class switch:
    """ Modelo para equipos tipo SWITCH """
    def __init__(self, 
                 serie, 
                 item=None,
                 cant=None,
                 ubicacion_especifica=None,
                 ubicacion=None,
                 ip=None,
                 placa=None,
                 placa_homologada=None,
                 tipo_equipo='SWITCH',
                 marca=None,
                 modelo=None,
                 sistema_operativo=None,
                 verificado=None,
                 novedad='PENDIENTE',          # Estado inicial de novedades, por defecto 'PENDIENTE'
                 observaciones=None,
                 ):
        
        self.serie = serie
        self.item = item
        self.cant = cant
        self.ubicacion_especifica = ubicacion_especifica
        self.ubicacion = ubicacion
        self.ip = ip
        self.placa = placa
        self.placa_homologada = placa_homologada
        self.tipo_equipo='SWITCH',
        self.marca = marca
        self.modelo = modelo
        self.sistema_operativo = sistema_operativo
        self.verificado = verificado
        self.novedad='PENDIENTE',          # Estado inicial de novedades, por defecto 'PENDIENTE'
        self.observaciones = observaciones

    def validar(self):
        if not self.serie:
            raise ValueError("La serie del equipo SWITCH es obligatoria")

#-------------------------------------------------------------------------------------------------------------------------

class telefonos:
    """ Modelo para equipos tipo TELEFONOS """
    def __init__(self, 
                 serie, 
                 item=None,
                 cant=None,
                 ubicacion_especifica=None,
                 ubicacion=None,
                 ip=None,
                 marca=None,
                 modelo=None,
                 tipo_equipo='TELEFONO',
                 placa_2014=None,
                 placa=None,
                 nombre_responsable=None,
                 area_dependiente=None,
                 estado=None,
                 novedad='PENDIENTE',          # Estado inicial de novedades, por defecto 'PENDIENTE'
                 observaciones=None,
                 ):
        
        self.serie = serie
        self.item = item
        self.cant = cant
        self.ubicacion_especifica = ubicacion_especifica
        self.ubicacion = ubicacion
        self.ip = ip
        self.marca = marca
        self.modelo = modelo
        self.tipo_equipo = tipo_equipo
        self.placa_2014 = placa_2014
        self.placa = placa
        self.nombre_responsable = nombre_responsable
        self.area_dependiente = area_dependiente
        self.estado = estado
        self.novedad='PENDIENTE',          # Estado inicial de novedades, por defecto 'PENDIENTE'
        self.observaciones = observaciones

    def validar(self):      
        if not self.serie:
            raise ValueError("La serie del equipo TELEFONOS es obligatoria")

#-------------------------------------------------------------------------------------------------------------------------

class tablets: 
    """ Modelo para equipos tipo TABLETS """
    def __init__(self, 
                 serie, 
                 item=None,
                 cant=None,
                 ubicacion_especifica=None,
                 nombre=None,
                 placa=None,
                 placa_homologada=None,
                 ip=None,
                 software=None,
                 marca=None,
                 modelo=None,
                 tipo_equipo='TABLET',
                 imei=None,
                 ram=None,
                 disco_duro=None,
                 tipo_disco=None,
                 sistema_operativo=None,
                 licencia_windows=None,
                 nombre_responsable=None,
                 observaciones=None,
                 novedad='PENDIENTE',
                 office=None,
                 version=None,
                 antivirus=None,
                 ubicacion_general=None,
                 area_dependiente=None,
                 estado=None,
                 verificado_por_activos=None,
                 obsservaciones=None 
                ):
        
        self.serie = serie
        self.item = item
        self.cant = cant
        self.ubicacion_especifica = ubicacion_especifica
        self.nombre = nombre
        self.placa = placa
        self.placa_homologada = placa_homologada   
        self.ip = ip
        self.software = software
        self.marca = marca
        self.modelo = modelo
        self.tipo_equipo = tipo_equipo
        self.imei = imei
        self.ram = ram
        self.disco_duro = disco_duro
        self.tipo_disco = tipo_disco
        self.sistema_operativo = sistema_operativo
        self.licencia_windows = licencia_windows
        self.nombre_responsable = nombre_responsable
        self.office = office
        self.version = version
        self.antivirus = antivirus
        self.ubicacion_general = ubicacion_general
        self.area_dependiente = area_dependiente
        self.estado = estado
        self.verificado_por_activos = verificado_por_activos
        self.novedad='PENDIENTE',          # Estado inicial de novedades, por defecto 'PENDIENTE'
        self.observaciones = observaciones
    
    def validar(self):
        if not self.serie:
            raise ValueError("La serie del equipo TABLETS es obligatoria")

#-------------------------------------------------------------------------------------------------------------------------

class lector_codigos:
    """ Modelo para equipos tipo LECTOR_CODIGOS """
    def __init__(self, 
                 serie, 
                 item=None,
                 cant=None,
                 ubicacion_especifica=None,
                 ubicacion=None,
                 placa=None,
                 marca=None,
                 modelo=None,
                 tipo_equipo='LECTOR_CODIGOS',
                 area_dependiente=None,
                 estado=None,
                 verificado_por_activos=None, 
                 nombre_responsable=None,
                 acta_entrega=None,   # <-- aquí va la coma
                 traslado=None,
                 novedad='PENDIENTE',          # Estado inicial de novedades, por defecto 'PENDIENTE'
                 observaciones=None,
                 ):
        self.serie = serie
        self.item = item
        self.cant = cant
        self.ubicacion_especifica = ubicacion_especifica
        self.ubicacion = ubicacion
        self.placa = placa
        self.marca = marca
        self.modelo = modelo        
        self.tipo_equipo = tipo_equipo
        self.area_dependiente = area_dependiente
        self.estado = estado
        self.verificado_por_activos = verificado_por_activos
        self.nombre_responsable = nombre_responsable
        self.acta_entrega = acta_entrega
        self.traslado = traslado
        self.novedad='PENDIENTE',          # Estado inicial de novedades, por defecto 'PENDIENTE'
        self.observaciones = observaciones
