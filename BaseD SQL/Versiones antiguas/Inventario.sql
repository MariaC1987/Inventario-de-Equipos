-- =========================================
-- CREACIÓN DE BASE DE DATOS Y TABLAS COMPLETO
-- =========================================
CREATE DATABASE IF NOT EXISTS Inventario;
USE Inventario;

-- Tabla Ubicaciones
CREATE TABLE Ubicaciones (
    Ubicacion VARCHAR(100) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) NOT NULL DEFAULT '',
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    PRIMARY KEY (Ubicacion, Ubicacion_Especifica)
);

CREATE TABLE Equipos (
    Serie VARCHAR(50) PRIMARY KEY,
    Tipo_Equipo VARCHAR(50) NOT NULL,
    Placa VARCHAR(50) UNIQUE NOT NULL,
    Placa_Homologada VARCHAR(80) UNIQUE DEFAULT NULL,  -- Permitimos NULL para radios o equipos sin homologada
    Placa_2014 VARCHAR(60) UNIQUE DEFAULT NULL,        -- Igual que arriba
    Modelo VARCHAR(80) NOT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Nombre_Equipo VARCHAR(50) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL,
    Responsable VARCHAR(100) DEFAULT NULL,
    CONSTRAINT FK_Equipos_Ubicacion FOREIGN KEY (Ubicacion)
	REFERENCES Ubicaciones(Ubicacion)
	ON DELETE SET NULL ON UPDATE CASCADE
);


-- ----------------------------------------------------------------------------------------------------------------------------------------
-- Tabla PC
CREATE TABLE PC (
    Novedad VARCHAR(80) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    Placa_2014 VARCHAR(60) NOT NULL,
    Placa VARCHAR(50) NOT NULL,
    Placa_Homologa VARCHAR(80) NOT NULL,
    Nombre_Equipo VARCHAR(50) DEFAULT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    IP VARCHAR(15) DEFAULT NULL,
    Formato_Entrega ENUM('SI','NO') DEFAULT 'NO',
    Formato_Traslado ENUM('SI','NO') DEFAULT 'NO',
    Correo VARCHAR(100) UNIQUE NOT NULL,
    Usuario_Red VARCHAR(80) UNIQUE NOT NULL,
    Usuario_Red3 VARCHAR(80) UNIQUE DEFAULT NULL,
    Office VARCHAR(50) NOT NULL,
    Version VARCHAR(20) DEFAULT NULL,
    Ram VARCHAR(4) NOT NULL,
    Disco_Duro VARCHAR(11) NOT NULL,
    Tipo_Disco VARCHAR(10) NOT NULL,
    Procesador VARCHAR(50) NOT NULL,
    Dominio VARCHAR(50) DEFAULT NULL,
    Software_Zeus VARCHAR(100) NOT NULL,
    Antivirus VARCHAR(20) NOT NULL,
    Version2 VARCHAR(20) DEFAULT NULL,
    Verificacion_AntiV VARCHAR(20) NOT NULL,
    Activado ENUM('SI','NO') DEFAULT 'NO',
    Sistema_Operativo VARCHAR(50) DEFAULT NULL,
    Activo ENUM('SI','NO') DEFAULT 'SI',
    Licencia_Windows VARCHAR(80) UNIQUE NOT NULL,
    Nombre_Quien_Entrega VARCHAR(100) DEFAULT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL, -- sin FK
    Ubicacion_General VARCHAR(150) DEFAULT NULL,
    Area_Dependiente VARCHAR(100) NOT NULL,
    Estado VARCHAR(100) NOT NULL,
    Verificado VARCHAR(50) NOT NULL,
    Limpieza_Temporales DATE DEFAULT NULL,
    Actualizacion_General DATE DEFAULT NULL,
    Actualizacion_Antivirus DATE DEFAULT NULL,
    Fecha_Inicio_Garantia DATE DEFAULT NULL,
    Tiempo_Garantia VARCHAR(20) DEFAULT NULL,
    Fin_Garantia DATE DEFAULT NULL,
    Backup_Claro ENUM('SI','NO') DEFAULT 'NO',
    CONSTRAINT FK_PC_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_PC_Ubicacion FOREIGN KEY (Ubicacion_General) REFERENCES Ubicaciones(Ubicacion)
);


-- Tabla Radios (general)
CREATE TABLE Radios (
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


-- Tabla Radios Seguridad
CREATE TABLE Radios_Seguridad (
    Observaciones VARCHAR(255) DEFAULT NULL,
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


-- Tabla Impresoras
CREATE TABLE Impresoras (
    Novedad VARCHAR(80) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    Placa_2014 VARCHAR(60) NOT NULL,
    Placa VARCHAR(50) NOT NULL,
    Placa_Homologa VARCHAR(80) NOT NULL,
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


-- Tabla Monitor
CREATE TABLE Monitor (
    Item VARCHAR(5) NOT NULL,
    Novedad VARCHAR(80) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    Placa_2014 VARCHAR(60) NOT NULL,
    Placa VARCHAR(50) NOT NULL,
    Placa_Homologa VARCHAR(80) NOT NULL,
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


-- Tabla Ups
CREATE TABLE Ups (
    Item VARCHAR(5) NOT NULL,
    Novedad VARCHAR(80) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    Placa_2014 VARCHAR(60) NOT NULL,
    Placa VARCHAR(50) NOT NULL,
    Placa_Homologa VARCHAR(80) NOT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'UPS',
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Cabidades VARCHAR(10) NOT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL, -- sin FK
    Ubicacion_General VARCHAR(150) DEFAULT NULL,
    Area_Dependiente VARCHAR(100) DEFAULT NULL,
    Observacion VARCHAR(255) DEFAULT NULL,
    Estado VARCHAR(80) DEFAULT NULL,
    Verificado VARCHAR(80) DEFAULT NULL,
    Acta_Entrega ENUM('SI','NO') DEFAULT 'NO',
    CONSTRAINT FK_Ups_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Ups_Ubicacion FOREIGN KEY (Ubicacion_General) REFERENCES Ubicaciones(Ubicacion)
);

-- Tabla Decodificadores
CREATE TABLE Decodificadores (
    Item VARCHAR(5) NOT NULL,
    Tipo2 VARCHAR(30) DEFAULT 'DECODIFICADORES',
    Numero_Tatjeta VARCHAR(20) NOT NULL,
    ID VARCHAR(15) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Modelo VARCHAR(80) DEFAULT NULL,
    Suscripcion VARCHAR(10) NOT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL, 
    Observaciones VARCHAR(255) DEFAULT NULL,
    CONSTRAINT FK_Decodificadores_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Decodificadores_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);



-- Tabla Varios
CREATE TABLE Varios (
    Item VARCHAR(5) NOT NULL,
    Cant VARCHAR(5) NOT NULL,
    Placa VARCHAR(50) NOT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'VARIOS',
    Serie VARCHAR(50) PRIMARY KEY,
    Modelo VARCHAR(80) DEFAULT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL,
    Dependencia VARCHAR(11) NOT NULL,
    Observaciones VARCHAR(30) NOT NULL,
    CONSTRAINT FK_Varios_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Varios_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

-- Tabla Camaras
CREATE TABLE Camaras (
    Item VARCHAR(5) NOT NULL,
    Cant VARCHAR(5) NOT NULL,
    Placa VARCHAR(50) NOT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'VARIOS',
    Serie VARCHAR(50) PRIMARY KEY,
    Modelo VARCHAR(80) DEFAULT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL,
    Novedad VARCHAR(50) NOT NULL,
    CONSTRAINT FK_Camaras_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Camaras_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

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
    Ubicacion VARCHAR(100) DEFAULT NULL,
    Dependencias VARCHAR(11) DEFAULT 'SEGURIDAD',
    Novedad VARCHAR(80) NOT NULL,
    CONSTRAINT FK_NVDVR_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_NVDVR_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);


-- Tabla HUB_RECEPTOR_VIDEO
CREATE TABLE HUB_RECEPTOR_VIDEO (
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
    CONSTRAINT FK_HUB_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_HUB_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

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
    CONSTRAINT FK_Raicecom_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Raicecom_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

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
    CONSTRAINT FK_ROUTER_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_ROUTER_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

-- Tabla Swicth
CREATE TABLE Switch (
    Item VARCHAR(5) NOT NULL,
    Cant VARCHAR(5) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL, -- nueva columna para FK
    IP VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) NOT NULL,
    Columnal VARCHAR(15) DEFAULT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Sistema_Operativo VARCHAR(15) NOT NULL,
    Verificado VARCHAR(80) DEFAULT NULL,
    CONSTRAINT FK_Swicth_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Swicth_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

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
    Placa_Actual VARCHAR(80) NOT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL,
    Area_Dependiente VARCHAR(100) DEFAULT NULL,
    Estado VARCHAR(80) DEFAULT NULL,
    CONSTRAINT FK_Telefonos_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Telefonos_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);


-- Tabla Tablets
CREATE TABLE Tablets (
    Item VARCHAR(5) NOT NULL,
    Cant VARCHAR(5) NOT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Nombre VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) NOT NULL,
    Placa_Homologada VARCHAR(80) NOT NULL,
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
    Licencia_Windows VARCHAR(80) UNIQUE NOT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL,
    Office VARCHAR(30) NOT NULL,
    Version VARCHAR(20) DEFAULT NULL,
    Antivirus VARCHAR(20) NOT NULL,
    Ubicacion_General VARCHAR(150) DEFAULT NULL,
    Area_Dependiente VARCHAR(100) NOT NULL,
    Estado VARCHAR(100) NOT NULL,
    Verificado_Por_Activos VARCHAR(80) DEFAULT NULL,
    CONSTRAINT FK_Tablets_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Tablets_Ubicacion FOREIGN KEY (Ubicacion_General) REFERENCES Ubicaciones(Ubicacion)
);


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
    CONSTRAINT FK_LectorCodigos_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_LectorCodigos_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);