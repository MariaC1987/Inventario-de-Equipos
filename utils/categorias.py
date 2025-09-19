# Este archivo centraliza todas las categorías y subtipos de equipos para
# mantener la lógica de validación separada de los servicios.

CATEGORIAS_Y_SUBTIPOS = {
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

# Puedes agregar más diccionarios o listas si los necesitas
# Por ejemplo, para los procedimientos almacenados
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