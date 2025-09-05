-- =========================================
-- CREACIÓN DE BASE DE DATOS Y TABLAS COMPLETO
-- =========================================
CREATE DATABASE IF NOT EXISTS Inventario;
USE Inventario;

-- Tabla Ubicaciones
CREATE TABLE Ubicaciones (
    Ubicacion VARCHAR(100) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    PRIMARY KEY (Ubicacion)
);

CREATE TABLE Equipos (
    Serie VARCHAR(50) PRIMARY KEY,
    Tipo_Equipo VARCHAR(50) DEFAULT NULL,
    Placa VARCHAR(50) UNIQUE DEFAULT NULL,
    Placa_Homologada VARCHAR(80) UNIQUE DEFAULT NULL,
    Placa_2014 VARCHAR(60) UNIQUE DEFAULT NULL,
    Modelo VARCHAR(80) NOT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Nombre_Equipo VARCHAR(50) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL,
    Responsable VARCHAR(100) DEFAULT NULL,
    Estado VARCHAR(20) DEFAULT 'ACTIVO',         -- Nuevo campo para estado del equipo
    Fecha_Baja DATE DEFAULT NULL,                 -- Nuevo campo para fecha de baja
    Equipo_Reemplazo VARCHAR(50) DEFAULT NULL,   -- Nuevo campo para equipo que reemplaza
    CONSTRAINT FK_Equipos_Ubicacion FOREIGN KEY (Ubicacion)
        REFERENCES Ubicaciones(Ubicacion)
        ON DELETE SET NULL ON UPDATE CASCADE
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

-- Tabla PC
CREATE TABLE PC (
    Observaciones VARCHAR(500) DEFAULT NULL,
    Novedad VARCHAR(80) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    Placa_2014 VARCHAR(60) NOT NULL,
    Placa VARCHAR(50) NOT NULL,
    Placa_Homologada VARCHAR(80) UNIQUE DEFAULT NULL,  
    Nombre_Equipo VARCHAR(50) DEFAULT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    IP VARCHAR(15) DEFAULT NULL,
    Formato_Entrega ENUM('SI','NO') DEFAULT NULL,
    Formato_Traslado ENUM('SI','NO') DEFAULT NULL,
    Correo VARCHAR(100) NOT NULL,
    Usuario_Red VARCHAR(80) NOT NULL,
    Usuario_Red3 VARCHAR(80) DEFAULT NULL,
    Office VARCHAR(50) NOT NULL,
    Version VARCHAR(20) DEFAULT NULL,
    Ram VARCHAR(10) NOT NULL,
    Disco_Duro VARCHAR(20) NOT NULL,
    Tipo_Disco VARCHAR(10) NOT NULL,
    Procesador VARCHAR(50) NOT NULL,
    Dominio VARCHAR(50) DEFAULT NULL,
    Software_Zeus VARCHAR(100) NOT NULL,
    Antivirus VARCHAR(20) NOT NULL,
    Version2 VARCHAR(20) DEFAULT NULL,
    Verificacion_AntiV VARCHAR(255) NOT NULL,
    Activado ENUM('SI','NO') DEFAULT 'NO',
    Sistema_Operativo VARCHAR(50) DEFAULT NULL,
    Activo ENUM('SI','NO') DEFAULT 'SI',
    Licencia_Windows VARCHAR(80) DEFAULT NULL,
    Nombre_Quien_Entrega VARCHAR(100) DEFAULT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL,
    Ubicacion_General VARCHAR(150) DEFAULT NULL,
    Area_Dependiente VARCHAR(100) NOT NULL,
    Estado VARCHAR(100) NOT NULL,
    Verificado VARCHAR(50) NOT NULL,
    Limpieza_Temporales VARCHAR(10) DEFAULT NULL,
    Actualizacion_General VARCHAR(10) DEFAULT NULL,
    Actualizacion_Antivirus VARCHAR(10) DEFAULT NULL,
    Fecha_Inicio_Garantia VARCHAR(10) DEFAULT NULL,
    Tiempo_Garantia VARCHAR(20) DEFAULT NULL,
    Fin_Garantia VARCHAR(10) DEFAULT NULL,
    Backup_Claro ENUM('SI','NO') DEFAULT 'NO',
    CONSTRAINT FK_PC_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_PC_Ubicacion FOREIGN KEY (Ubicacion_General) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Radios (general)
CREATE TABLE Radios (
    Observaciones VARCHAR(500) DEFAULT NULL,
    Novedad VARCHAR(80) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    Placa VARCHAR(50) NOT NULL,
    Para_Revisar_Placa VARCHAR(50) DEFAULT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'RADIO',
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Nombre VARCHAR(100) NOT NULL,
    Acta_Entrega ENUM('SI','NO') DEFAULT 'NO',
    Traslado VARCHAR(50) DEFAULT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL, -- sin FK
    Ubicacion_General VARCHAR(150) DEFAULT NULL,
    Area_Dependiente VARCHAR(100) DEFAULT NULL,
    Verificado_Por_Activos VARCHAR(80) DEFAULT NULL,
    CONSTRAINT FK_Radios_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Radios_Ubicacion FOREIGN KEY (Ubicacion_General) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Radios Seguridad
CREATE TABLE Radios_Seguridad (
    Observaciones VARCHAR(500) DEFAULT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'RADIO SEGURIDAD',
    Serie VARCHAR(50) PRIMARY KEY,
    Placa VARCHAR(50) DEFAULT NULL,
    Ubicacion_General VARCHAR(150) DEFAULT NULL,
    Area_Dependiente VARCHAR(100) DEFAULT NULL,
    Estado VARCHAR(80) DEFAULT NULL,
    CONSTRAINT FK_RadiosSeguridad_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_RadiosSeguridad_Ubicacion FOREIGN KEY (Ubicacion_General) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Impresoras
CREATE TABLE Impresoras (
    Observaciones VARCHAR(500) DEFAULT NULL,
    Novedad VARCHAR(80) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    Placa_2014 VARCHAR(60) NOT NULL,
    Placa VARCHAR(50) NOT NULL,
    Placa_Homologada VARCHAR(80) UNIQUE DEFAULT NULL, 
    Tipo_Equipo VARCHAR(50) DEFAULT 'IMPRESORA',
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Acta_Entrega ENUM('SI','NO') DEFAULT 'NO',
    Acta_Traslado ENUM('SI','NO') DEFAULT 'NO',
    Nombre VARCHAR(100) DEFAULT NULL,
    IP VARCHAR(15) DEFAULT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL, -- sin FK
    Ubicacion_General VARCHAR(150) DEFAULT NULL,
    Area_Dependiente VARCHAR(100) DEFAULT NULL,
    Estado VARCHAR(80) DEFAULT NULL,
    Verificado_Por_Activos VARCHAR(80) DEFAULT NULL,
    CONSTRAINT FK_Impresoras_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Impresoras_Ubicacion FOREIGN KEY (Ubicacion_General) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Monitor
CREATE TABLE Monitor (
    Observaciones VARCHAR(500) DEFAULT NULL,
    Item VARCHAR(5) NOT NULL,
    Novedad VARCHAR(80) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    Placa_2014 VARCHAR(60) NOT NULL,
    Placa VARCHAR(50) NOT NULL,
    Placa_Homologada VARCHAR(80) UNIQUE DEFAULT NULL, 
	Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'MONITOR',
    Serie VARCHAR(50) PRIMARY KEY,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL, -- sin FK
    Ubicacion_General VARCHAR(150) DEFAULT NULL,
    Area_Dependiente VARCHAR(100) DEFAULT NULL,
    Estado VARCHAR(80) DEFAULT NULL,
    Verificado VARCHAR(80) DEFAULT NULL,
    CONSTRAINT FK_Monitor_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Monitor_Ubicacion FOREIGN KEY (Ubicacion_General) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Ups
CREATE TABLE Ups (
    Item VARCHAR(5) NOT NULL,
    Novedad VARCHAR(80) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    Placa_2014 VARCHAR(60) NOT NULL,
    Placa VARCHAR(50) NOT NULL,
    Placa_Homologada VARCHAR(80) UNIQUE DEFAULT NULL, 
    Tipo_Equipo VARCHAR(50) DEFAULT 'UPS',
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Cabidades VARCHAR(10) NOT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL, -- sin FK
    Ubicacion_General VARCHAR(150) DEFAULT NULL,
    Area_Dependiente VARCHAR(100) DEFAULT NULL,
    Observaciones VARCHAR(500) DEFAULT NULL,
    Estado VARCHAR(80) DEFAULT NULL,
    Verificado VARCHAR(80) DEFAULT NULL,
    Acta_Entrega ENUM('SI','NO') DEFAULT 'NO',
    CONSTRAINT FK_Ups_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Ups_Ubicacion FOREIGN KEY (Ubicacion_General) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Decodificadores
CREATE TABLE Decodificadores (
    Item VARCHAR(5) NOT NULL,
    Tipo_Equipo VARCHAR(30) DEFAULT 'DECODIFICADORES',
    Numero_Tatjeta VARCHAR(20) NOT NULL,
    ID VARCHAR(15) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Modelo VARCHAR(80) DEFAULT NULL,
    Suscripcion VARCHAR(20) NOT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL, 
    Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_Decodificadores_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Decodificadores_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Varios
CREATE TABLE Varios (
    Item VARCHAR(5) NOT NULL,
    Cant VARCHAR(5) NOT NULL,
    IP VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) NOT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'VARIOS',
    Serie VARCHAR(50) PRIMARY KEY,
    Modelo VARCHAR(80) DEFAULT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL,
    Dependencia VARCHAR(11) NOT NULL,
    Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_Varios_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Varios_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Camaras
CREATE TABLE Camaras (
    Item VARCHAR(5) NOT NULL,
    Cant VARCHAR(5) NOT NULL,
    IP VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) NOT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'CAMARA',
    Serie VARCHAR(50) PRIMARY KEY,
    Modelo VARCHAR(80) DEFAULT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL,
    Novedad VARCHAR(50) NOT NULL,
	Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_Camaras_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Camaras_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla NV_DVR
CREATE TABLE NV_DVR (
    Item VARCHAR(5) NOT NULL,
    Cant VARCHAR(5) NOT NULL,
    IP VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) NOT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'NV_DVR',
    Serie VARCHAR(50) PRIMARY KEY,
    Modelo VARCHAR(80) DEFAULT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL,
    Dependencias VARCHAR(11) DEFAULT 'SEGURIDAD',
    Novedad VARCHAR(80) NOT NULL,
    Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_NVDVR_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_NVDVR_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla HUB_RECEPTOR_VIDEO
CREATE TABLE HUB (
    Item VARCHAR(5) NOT NULL,
    Cant VARCHAR(5) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL, -- nueva columna para FK
    IP VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) NOT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'HUB RECEPTOR VIDEO',
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_HUB_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_HUB_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Raicecom
CREATE TABLE Raicecom (
    Item VARCHAR(5) NOT NULL,
    Cant VARCHAR(5) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL, -- nueva columna para FK
    IP VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) NOT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'RAICECOM',
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_Raicecom_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Raicecom_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla ROUTER_INTERNET
CREATE TABLE ROUTER_INTERNET(
    Item VARCHAR(5) NOT NULL,
    Cant VARCHAR(5) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL, -- nueva columna para FK
    IP VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) NOT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'ROUTER',
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_ROUTER_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_ROUTER_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Swicth
CREATE TABLE Switch (
    Item VARCHAR(5) NOT NULL,
    Cant VARCHAR(5) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL, -- nueva columna para FK
    IP VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) NOT NULL,
    Placa_Homologada VARCHAR(80) UNIQUE DEFAULT NULL, 
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Sistema_Operativo VARCHAR(20) NOT NULL,
    Verificado VARCHAR(80) DEFAULT NULL,
    Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_Swicth_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Swicth_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Telefonos
CREATE TABLE Telefonos (
    Item VARCHAR(5) NOT NULL,
    Cant VARCHAR(5) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL, 
    IP VARCHAR(15) DEFAULT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'TELEFONO',
    Serie VARCHAR(50) PRIMARY KEY,
    Placa_2014 VARCHAR(60) NOT NULL,
    Placa VARCHAR(50) NOT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL,
    Area_Dependiente VARCHAR(100) DEFAULT NULL,
    Estado VARCHAR(80) DEFAULT NULL,
    Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_Telefonos_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Telefonos_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Tablets
CREATE TABLE Tablets (
    Item VARCHAR(5) NOT NULL,
    Cant VARCHAR(5) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Nombre VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) NOT NULL,
    Placa_Homologada VARCHAR(80) UNIQUE DEFAULT NULL, 
    IP VARCHAR(15) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Software VARCHAR(50) NOT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'TABLETS',
    Imei VARCHAR(50) NOT NULL,
    Ram VARCHAR(4) NOT NULL,
    Disco_Duro VARCHAR(6),
    Tipo_Disco VARCHAR(10) NOT NULL,
    Sistema_Operativo VARCHAR(50) DEFAULT NULL,
    Licencia_Windows VARCHAR(80) DEFAULT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL,
    Office VARCHAR(30) NOT NULL,
    Version VARCHAR(20) DEFAULT NULL,
    Antivirus VARCHAR(20) NOT NULL,
    Ubicacion_General VARCHAR(150) DEFAULT NULL,
    Area_Dependiente VARCHAR(100) NOT NULL,
    Estado VARCHAR(100) NOT NULL,
    Verificado_Por_Activos VARCHAR(80) DEFAULT NULL,
    Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_Tablets_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Tablets_Ubicacion FOREIGN KEY (Ubicacion_General) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Lector de Codigos
CREATE TABLE Lector_Codigos (
    Item VARCHAR(5) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL, -- nueva columna para FK
    Placa VARCHAR(50) NOT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'LECTOR DE CODIGOS',
    Serie VARCHAR(50) PRIMARY KEY,
    Area_Dependiente VARCHAR(100) NOT NULL,
    Estado VARCHAR(100) NOT NULL,
    Verificado_Por_Activos VARCHAR(80) DEFAULT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL,
    Acta_Entrega ENUM('SI','NO') DEFAULT 'NO',
    Traslado VARCHAR(50) NOT NULL,
	Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_LectorCodigos_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_LectorCodigos_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);


-- =====================================================================================================================================================================================================
--                                                                             PROCEDIMIENTOS ALMACENADOS PARA LA TABLA 'Equipos'
-- =====================================================================================================================================================================================================

-- 1. Procedimiento para Insertar un Nuevo Equipo
DELIMITER $$
CREATE PROCEDURE SP_InsertarEquipo (
    IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Placa VARCHAR(50), IN p_Placa_Homologada VARCHAR(80),
    IN p_Placa_2014 VARCHAR(60), IN p_Modelo VARCHAR(80), IN p_Marca VARCHAR(50), IN p_Nombre_Equipo VARCHAR(50),
    IN p_Ubicacion VARCHAR(100), IN p_Responsable VARCHAR(100))
BEGIN
    -- Validar existencia de ubicación
    IF NOT EXISTS (SELECT 1 FROM Ubicaciones WHERE Ubicacion = p_Ubicacion) THEN
	SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Esta Ubicación no existe ผ(•̀_•́ผ)';
    END IF;

    -- Validar unicidad Serie
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
	SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Serie ya existe <(＿　＿)>';
    END IF;

    -- Validar unicidad Placa si no es NULL o vacío
    IF p_Placa IS NOT NULL AND p_Placa <> '' THEN
	IF EXISTS (SELECT 1 FROM Equipos WHERE Placa = p_Placa) THEN
	SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Esta Placa ya existe ༼ つ ◕_◕ ༽つ';
    END IF;
        END IF;

    -- Validar unicidad Placa_Homologada similarmente
    IF p_Placa_Homologada IS NOT NULL AND p_Placa_Homologada <> '' THEN
	IF EXISTS (SELECT 1 FROM Equipos WHERE Placa_Homologada = p_Placa_Homologada) THEN
	SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Esta Placa_Homologada ya existe ( *^-^)ρ(*╯^╰)';
        END IF;
    END IF;

    -- Validar unicidad Placa_2014 similarmente
    IF p_Placa_2014 IS NOT NULL AND p_Placa_2014 <> '' THEN
	IF EXISTS (SELECT 1 FROM Equipos WHERE Placa_2014 = p_Placa_2014) THEN
	SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Esta Placa_2014 ya existe （＞人＜；）';
        END IF;
    END IF;

    -- Finalmente insertar si pasa validaciones
    INSERT INTO Equipos (
        Serie, Tipo_Equipo, Placa, Placa_Homologada, Placa_2014, Modelo, Marca, Nombre_Equipo, Ubicacion, Responsable, Estado) 
        VALUES (p_Serie, p_Tipo_Equipo, p_Placa, p_Placa_Homologada, p_Placa_2014, p_Modelo, p_Marca, p_Nombre_Equipo, 
        p_Ubicacion, p_Responsable, 'ACTIVO');
END$$
DELIMITER ;

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

-- 2. Procedimiento para Actualizar la Información a un Equipo que ya Existe
DELIMITER $$
CREATE PROCEDURE SP_ActualizarEquipo (
    IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Placa VARCHAR(50), IN p_Placa_Homologada VARCHAR(80),
    IN p_Placa_2014 VARCHAR(60), IN p_Modelo VARCHAR(80), IN p_Marca VARCHAR(50), IN p_Nombre_Equipo VARCHAR(50),
    IN p_Ubicacion VARCHAR(100), IN p_Responsable VARCHAR(100))
BEGIN
    -- Verificar existencia del Equipo a actualizar
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
	SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error:El  Equipo no existe .·´¯`(>n<)´¯`·. ';
    END IF;

    -- Validar existencia de ubicación
    IF NOT EXISTS (SELECT 1 FROM Ubicaciones WHERE Ubicacion = p_Ubicacion) THEN
	SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Ubicación no existe ผ(•̀_•́ผ)';
    END IF;

    -- Validar unicidad Placa en otros registros
    IF p_Placa IS NOT NULL AND p_Placa <> '' THEN
        IF EXISTS (SELECT 1 FROM Equipos WHERE Placa = p_Placa AND Serie <> p_Serie) THEN
		SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Placa ya existe ༼ つ ◕_◕ ༽つ';
        END IF;
    END IF;

    -- Validar unicidad Placa_Homologada en otros registros
    IF p_Placa_Homologada IS NOT NULL AND p_Placa_Homologada <> '' THEN
        IF EXISTS (SELECT 1 FROM Equipos WHERE Placa_Homologada = p_Placa_Homologada AND Serie <> p_Serie) THEN
		SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Placa_Homologada ya existe U•ェ•*U';
        END IF;
    END IF;

    -- Validar unicidad Placa_2014 en otros registros
    IF p_Placa_2014 IS NOT NULL AND p_Placa_2014 <> '' THEN
        IF EXISTS (SELECT 1 FROM Equipos WHERE Placa_2014 = p_Placa_2014 AND Serie <> p_Serie) THEN
		SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Placa_2014 ya existe (°°)～';
        END IF;
    END IF;

    -- Finalmente actualizar el Equipo si pasa todas las validaciones
    UPDATE Equipos
    SET
        Tipo_Equipo = p_Tipo_Equipo, Placa = p_Placa, Placa_Homologada = p_Placa_Homologada,
        Placa_2014 = p_Placa_2014, Modelo = p_Modelo, Marca = p_Marca, Nombre_Equipo = p_Nombre_Equipo,
        Ubicacion = p_Ubicacion, Responsable = p_Responsable
    WHERE
        Serie = p_Serie;
END$$
DELIMITER ;

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

-- 3. Procedimiento Almacenado para Buscar un Equipo
DELIMITER $$
CREATE PROCEDURE SP_BuscarEquipo (
    IN p_Serie VARCHAR(50), IN p_Placa VARCHAR(50), IN p_Placa_Homologada VARCHAR(80), IN p_Placa_2014 VARCHAR(60)
)
BEGIN
    SELECT E.*, U.Ubicacion_Especifica FROM Equipos AS E LEFT JOIN Ubicaciones AS U ON E.Ubicacion = U.Ubicacion
    WHERE (p_Serie IS NOT NULL AND E.Serie = p_Serie) OR (p_Placa IS NOT NULL AND E.Placa = p_Placa) OR
	(p_Placa_Homologada IS NOT NULL AND E.Placa_Homologada = p_Placa_Homologada) OR (p_Placa_2014 IS NOT NULL AND E.Placa_2014 = p_Placa_2014);
END$$
DELIMITER ;

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

-- 4. Procedimiento Almacenado para Registrar la Baja de un Equipo
DELIMITER $$
CREATE PROCEDURE SP_RegistrarBajaEquipo (IN p_Serie VARCHAR(50), IN p_Fecha_Baja DATE, IN p_Equipo_Reemplazo VARCHAR(50))
BEGIN
    UPDATE Equipos
    SET Estado = 'BAJA', Fecha_Baja = p_Fecha_Baja, Equipo_Reemplazo = p_Equipo_Reemplazo
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

--        ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
--                                                  2. PROCEDIMIENTOS ALMACENADOS ADICIONALES
--        ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

-- (☞ﾟヮﾟ)☞ Cuando menciono "Tablas Especificas" me refiero a las tablas: PC, Radios, Radios_Seguridad, Impresoras, Monitor, Ups, Decodificadores, 
--        Varios, Camaras, NV_DVR, HUB, Raicecom ROUTER_INTERNET, Switch, Telefonos, Tablets, Lector de Códigos, ese tipo de tablas             ☜(ﾟヮﾟ☜)

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

-- 5. Procedimiento Almacenado para mover un Equipo a una nueva Ubicación y Actualizar Responsable
DELIMITER $$
CREATE PROCEDURE SP_MoverEquipo (IN p_Serie VARCHAR(50), IN p_NuevaUbicacion VARCHAR(100), IN p_Responsable VARCHAR(100))
BEGIN
    UPDATE Equipos
    SET
        Ubicacion = p_NuevaUbicacion, Responsable = p_Responsable
    WHERE
        Serie = p_Serie;
END$$
DELIMITER ;

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

-- 6. Procedimiento Almacenado para Obtener Inventario por Ubicación
DELIMITER $$
CREATE PROCEDURE SP_ObtenerInventarioPorUbicacion (
    IN p_Ubicacion VARCHAR(100)
)
BEGIN
    SELECT
        E.*, U.Ubicacion_Especifica FROM Equipos AS E LEFT JOIN Ubicaciones AS U ON E.Ubicacion = U.Ubicacion
    WHERE
        E.Ubicacion = p_Ubicacion;
END$$
DELIMITER ;

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

-- 7. Obtiene un Lista de Equipos Activos Ordenados
DELIMITER $$
CREATE PROCEDURE SP_EquiposActivos()
BEGIN
    SELECT E.*, U.Ubicacion_Especifica FROM Equipos E LEFT JOIN Ubicaciones U ON E.Ubicacion = U.Ubicacion
    WHERE E.Estado = 'ACTIVO' ORDER BY E.Serie;
END$$
DELIMITER ;

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

-- 8. Obtener Lista de Equipos dados de Baja Ordenados por Fecha
DELIMITER $$
CREATE PROCEDURE SP_EquiposBaja()
BEGIN
    SELECT E.*, U.Ubicacion_Especifica FROM Equipos E LEFT JOIN Ubicaciones U ON E.Ubicacion = U.Ubicacion
    WHERE E.Estado = 'BAJA' ORDER BY E.Fecha_Baja DESC;
END$$
DELIMITER ;

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

-- 9. Obtiene un Inventario por Responsable
DELIMITER $$
CREATE PROCEDURE SP_EquiposPorResponsable(IN p_Responsable VARCHAR(100))
BEGIN
    SELECT E.*, U.Ubicacion_Especifica FROM Equipos E LEFT JOIN Ubicaciones U ON E.Ubicacion = U.Ubicacion
    WHERE E.Responsable = p_Responsable ORDER BY E.Serie;
END$$
DELIMITER ;

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

-- 10. Procedimiento para Exportar Datos Ordenados (Puede ser el mismo que Listar Activos o por Estado)
-- Un ejemplo para exportar Equipos Activos con solo campos esenciales:
DELIMITER $$
CREATE PROCEDURE SP_ExportarEquiposActivos()
BEGIN
    SELECT Serie, Tipo_Equipo, Modelo, Marca, Nombre_Equipo, Ubicacion, Responsable
    FROM Equipos WHERE Estado = 'ACTIVO' ORDER BY Serie;
END$$
DELIMITER ;

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

-- 11. Búsqueda Avanzada con filtros múltiples (si el backend lo requiere)
DELIMITER $$
CREATE PROCEDURE SP_BuscarEquiposAvanzado (
    IN p_TipoEquipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Ubicacion VARCHAR(100), IN p_Estado VARCHAR(20))
BEGIN
    SELECT E.*, U.Ubicacion_Especifica FROM Equipos E LEFT JOIN Ubicaciones U ON E.Ubicacion = U.Ubicacion
    WHERE (p_TipoEquipo IS NULL OR E.Tipo_Equipo = p_TipoEquipo) AND (p_Marca IS NULL OR E.Marca = p_Marca)
	AND (p_Ubicacion IS NULL OR E.Ubicacion = p_Ubicacion) AND (p_Estado IS NULL OR E.Estado = p_Estado)
    ORDER BY E.Serie;
END$$
DELIMITER ;

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

-- 12. Obtiene un detalle completo de un Equipo por Serie (incluye tabla específica según tipo)
DELIMITER $$
CREATE PROCEDURE SP_EquipoDetallePorSerie(IN p_Serie VARCHAR(50))
BEGIN
    DECLARE v_TipoEquipo VARCHAR(50);
    
    -- Obtiene un el tipo del Equipo
    SELECT Tipo_Equipo INTO v_TipoEquipo FROM Equipos WHERE Serie = p_Serie;
    
    -- Según el tipo de Equipo, se hizo un JOIN para tabla específica correspondiente y que se devuelva el detalle
    IF v_TipoEquipo IN ('TODO EN UNO', 'CPU', 'CPU MINI PC', 'PORTATIL', 'ESCRITORIO', 'CPU NUC', 'SERVIDOR', 'PENDIENTE') THEN
        SELECT E.*, P.* FROM Equipos E LEFT JOIN PC P ON E.Serie = P.Serie WHERE E.Serie = p_Serie;
    
    ELSEIF v_TipoEquipo = 'RADIO' THEN
        SELECT E.*, R.* FROM Equipos E LEFT JOIN Radios R ON E.Serie = R.Serie WHERE E.Serie = p_Serie;

    ELSEIF v_TipoEquipo = 'RADIO SEGURIDAD' THEN
        SELECT E.*, RS.* FROM Equipos E LEFT JOIN Radios_Seguridad RS ON E.Serie = RS.Serie WHERE E.Serie = p_Serie;

    ELSEIF v_TipoEquipo IN ('IMPRESORA TERMICA', 'IMPRESORA MATRICIAL', 'IMPRESORA MULTIFUNCIONAL', 'IMPRESORA DE ETIQUETAS',
    'IMPRESORA FOTOGRAFICA ECO TANK') THEN
        SELECT E.*, I.* FROM Equipos E LEFT JOIN Impresoras I ON E.Serie = I.Serie WHERE E.Serie = p_Serie;

    ELSEIF v_TipoEquipo IN ('MONITOR', 'MONITOR / TELEVISOR', 'MONITOR INDUSTRIAL') THEN
        SELECT E.*, M.* FROM Equipos E LEFT JOIN Monitor M ON E.Serie = M.Serie WHERE E.Serie = p_Serie;

    ELSEIF v_TipoEquipo IN ('UPS', 'BANCO DE BATERIAS UPS') THEN
        SELECT E.*, U.* FROM Equipos E LEFT JOIN Ups U ON E.Serie = U.Serie WHERE E.Serie = p_Serie;

    ELSEIF v_TipoEquipo = 'DECODIFICADOR' THEN
        SELECT E.*, D.* FROM Equipos E LEFT JOIN Decodificadores D ON E.Serie = D.Serie WHERE E.Serie = p_Serie;

    ELSEIF v_TipoEquipo IN ('ANTENA', 'BOCINA', 'RECONOCIMIENTO FACIAL', 'TECLADO LCD WIRED', 'SISTEMA METEOROLOGICO',
    'MAQUINA PLASTIFICADORA', 'VARIOS')THEN
        SELECT E.*, V.* FROM Equipos E LEFT JOIN Varios V ON E.Serie = V.Serie WHERE E.Serie = p_Serie;
    
    ELSEIF v_TipoEquipo IN ('CAMARA', 'CAMARA / MINIDOMO') THEN
        SELECT E.*, C.* FROM Equipos E LEFT JOIN Camaras C ON E.Serie = C.Serie WHERE E.Serie = p_Serie;

    ELSEIF v_TipoEquipo IN ('DVR', 'NVR') THEN
        SELECT E.*, ND.* FROM Equipos E LEFT JOIN NV_DVR ND ON E.Serie = ND.Serie WHERE E.Serie = p_Serie;

    ELSEIF v_TipoEquipo = 'HUB RECEPTOR VIDEO' THEN
        SELECT E.*, H.* FROM Equipos E LEFT JOIN HUB H ON E.Serie = H.Serie WHERE E.Serie = p_Serie;

    ELSEIF v_TipoEquipo = 'RAICECOM' THEN
        SELECT E.*, R.* FROM Equipos E LEFT JOIN Raicecom R ON E.Serie = R.Serie WHERE E.Serie = p_Serie;

    ELSEIF v_TipoEquipo IN ('FIREWALL', 'ROUTER', 'ACCESS POINT') THEN
        SELECT E.*, RI.* FROM Equipos E LEFT JOIN ROUTER_INTERNET RI ON E.Serie = RI.Serie WHERE E.Serie = p_Serie;

    ELSEIF v_TipoEquipo IS NULL OR v_TipoEquipo = '' THEN
        SELECT E.*, S.* FROM Equipos E LEFT JOIN Switch S ON E.Serie = S.Serie WHERE E.Serie = p_Serie;

    ELSEIF v_TipoEquipo = 'TELEFONO' THEN
        SELECT E.*, T.* FROM Equipos E LEFT JOIN Telefonos T ON E.Serie = T.Serie WHERE E.Serie = p_Serie;

    ELSEIF v_TipoEquipo = 'TABLET' THEN
        SELECT E.*, TAB.* FROM Equipos E LEFT JOIN Tablets TAB ON E.Serie = TAB.Serie WHERE E.Serie = p_Serie;
        
    ELSEIF v_TipoEquipo = 'LECTOR DE CODIGOS' THEN
        SELECT E.*, LC.* FROM Equipos E LEFT JOIN Lector_Codigos LC ON E.Serie = LC.Serie WHERE E.Serie = p_Serie;
    ELSE
        -- Si no coincide en ningún tipo se busca por el Serial
        SELECT * FROM Equipos WHERE Serie = p_Serie;
    END IF;
END$$
DELIMITER ;

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*
