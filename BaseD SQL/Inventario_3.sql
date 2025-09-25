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

-- Tabla Principal Equipos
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
    Estado VARCHAR(20) DEFAULT 'ACTIVO',
    Fecha_Baja DATE DEFAULT NULL,
    Equipo_Reemplazo VARCHAR(50) DEFAULT NULL,
    Estado_Registro ENUM('BORRADOR', 'COMPLETO') DEFAULT 'BORRADOR',
    CONSTRAINT FK_Equipos_Ubicacion FOREIGN KEY (Ubicacion)
        REFERENCES Ubicaciones(Ubicacion)
        ON DELETE SET NULL ON UPDATE CASCADE
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

-- lo de usuario es mas que todo, por seguridad de la wed, para que pida usuario y contraseña para entrar

CREATE TABLE usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre_usuario VARCHAR(50) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    correo_recuperacion VARCHAR(255) UNIQUE,
    rol VARCHAR(20) NOT NULL DEFAULT 'normal'
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

-- Tabla PC
CREATE TABLE PC (
    Observaciones VARCHAR(500) DEFAULT NULL,
    Novedad VARCHAR(80) DEFAULT 'PENDIENTE',
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    Placa_2014 VARCHAR(60) DEFAULT NULL,
    Placa VARCHAR(50) DEFAULT NULL,
    Placa_Homologada VARCHAR(80) UNIQUE DEFAULT NULL,  
    Nombre_Equipo VARCHAR(50) DEFAULT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    IP VARCHAR(15) DEFAULT NULL,
    Formato_Entrega ENUM('SI','NO') DEFAULT NULL,
    Formato_Traslado ENUM('SI','NO') DEFAULT NULL,
    Correo VARCHAR(100) DEFAULT NULL,              -- CORREGIDO: era NOT NULL
    Usuario_Red VARCHAR(80) DEFAULT NULL,          -- CORREGIDO: era NOT NULL
    Usuario_Red3 VARCHAR(80) DEFAULT NULL,
    Office VARCHAR(50) DEFAULT NULL,               -- CORREGIDO: era NOT NULL
    Version VARCHAR(20) DEFAULT NULL,
    Ram VARCHAR(10) DEFAULT NULL,                  -- CORREGIDO: era NOT NULL
    Disco_Duro VARCHAR(20) DEFAULT NULL,           -- CORREGIDO: era NOT NULL
    Tipo_Disco VARCHAR(10) DEFAULT NULL,           -- CORREGIDO: era NOT NULL
    Procesador VARCHAR(50) DEFAULT NULL,           -- CORREGIDO: era NOT NULL
    Dominio VARCHAR(50) DEFAULT NULL,
    Software_Zeus VARCHAR(100) DEFAULT NULL,       -- CORREGIDO: era NOT NULL
    Antivirus VARCHAR(20) DEFAULT NULL,            -- CORREGIDO: era NOT NULL
    Version2 VARCHAR(20) DEFAULT NULL,
    Verificacion_AntiV VARCHAR(255) DEFAULT NULL,  -- CORREGIDO: era NOT NULL
    Activado ENUM('SI','NO') DEFAULT 'NO',
    Sistema_Operativo VARCHAR(50) DEFAULT NULL,
    Activo ENUM('SI','NO') DEFAULT 'SI',
    Licencia_Windows VARCHAR(80) DEFAULT NULL,
    Nombre_Quien_Entrega VARCHAR(100) DEFAULT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL,
    Ubicacion_General VARCHAR(150) DEFAULT NULL,
    Area_Dependiente VARCHAR(100) DEFAULT NULL,     -- CORREGIDO: era NOT NULL
    Estado VARCHAR(100) DEFAULT 'PENDIENTE',        -- CORREGIDO: era NOT NULL
    Verificado VARCHAR(50) DEFAULT 'PENDIENTE',     -- CORREGIDO: era NOT NULL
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
    Novedad VARCHAR(80) DEFAULT 'PENDIENTE',        -- CORREGIDO: era NOT NULL
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    Placa VARCHAR(50) DEFAULT NULL,                 -- CORREGIDO: era NOT NULL
    Para_Revisar_Placa VARCHAR(50) DEFAULT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'RADIO',
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Nombre VARCHAR(100) DEFAULT NULL,               -- CORREGIDO: era NOT NULL
    Acta_Entrega ENUM('SI','NO') DEFAULT 'NO',
    Traslado VARCHAR(50) DEFAULT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL,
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
    Novedad VARCHAR(80) DEFAULT 'PENDIENTE',        -- CORREGIDO: era NOT NULL
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    Placa_2014 VARCHAR(60) DEFAULT NULL,            -- CORREGIDO: era NOT NULL
    Placa VARCHAR(50) DEFAULT NULL,                 -- CORREGIDO: era NOT NULL
    Placa_Homologada VARCHAR(80) UNIQUE DEFAULT NULL, 
    Tipo_Equipo VARCHAR(50) DEFAULT 'IMPRESORA',
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Acta_Entrega ENUM('SI','NO') DEFAULT 'NO',
    Acta_Traslado ENUM('SI','NO') DEFAULT 'NO',
    Nombre VARCHAR(100) DEFAULT NULL,
    IP VARCHAR(15) DEFAULT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL,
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
    Item VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Novedad VARCHAR(80) DEFAULT 'PENDIENTE',        -- CORREGIDO: era NOT NULL
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    Placa_2014 VARCHAR(60) DEFAULT NULL,            -- CORREGIDO: era NOT NULL
    Placa VARCHAR(50) DEFAULT NULL,                 -- CORREGIDO: era NOT NULL
    Placa_Homologada VARCHAR(80) UNIQUE DEFAULT NULL, 
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'MONITOR',
    Serie VARCHAR(50) PRIMARY KEY,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL,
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
    Item VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Novedad VARCHAR(80) DEFAULT 'PENDIENTE',        -- CORREGIDO: era NOT NULL
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion_Anterior VARCHAR(150) DEFAULT NULL,
    Placa_2014 VARCHAR(60) DEFAULT NULL,            -- CORREGIDO: era NOT NULL
    Placa VARCHAR(50) DEFAULT NULL,                 -- CORREGIDO: era NOT NULL
    Placa_Homologada VARCHAR(80) UNIQUE DEFAULT NULL, 
    Tipo_Equipo VARCHAR(50) DEFAULT 'UPS',
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Cabidades VARCHAR(10) DEFAULT NULL,             -- CORREGIDO: era NOT NULL
    Nombre_Responsable VARCHAR(100) DEFAULT NULL,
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
    Item VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Tipo_Equipo VARCHAR(30) DEFAULT 'DECODIFICADORES',
    Numero_Tatjeta VARCHAR(20) DEFAULT NULL,        -- CORREGIDO: era NOT NULL
    ID VARCHAR(15) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Modelo VARCHAR(80) DEFAULT NULL,
    Suscripcion VARCHAR(20) DEFAULT NULL,           -- CORREGIDO: era NOT NULL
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
    Item VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Cant VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    IP VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) DEFAULT NULL,                 -- CORREGIDO: era NOT NULL
    Tipo_Equipo VARCHAR(50) DEFAULT 'VARIOS',
    Serie VARCHAR(50) PRIMARY KEY,
    Modelo VARCHAR(80) DEFAULT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL,
    Dependencia VARCHAR(11) DEFAULT NULL,           -- CORREGIDO: era NOT NULL
    Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_Varios_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Varios_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Camaras
CREATE TABLE Camaras (
    Item VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Cant VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    IP VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) DEFAULT NULL,                 -- CORREGIDO: era NOT NULL
    Tipo_Equipo VARCHAR(50) DEFAULT 'CAMARA',
    Serie VARCHAR(50) PRIMARY KEY,
    Modelo VARCHAR(80) DEFAULT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL,
    Novedad VARCHAR(50) DEFAULT 'PENDIENTE',        -- CORREGIDO: era NOT NULL
    Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_Camaras_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Camaras_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla NV_DVR
CREATE TABLE NV_DVR (
    Item VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Cant VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    IP VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) DEFAULT NULL,                 -- CORREGIDO: era NOT NULL
    Tipo_Equipo VARCHAR(50) DEFAULT 'NV_DVR',
    Serie VARCHAR(50) PRIMARY KEY,
    Modelo VARCHAR(80) DEFAULT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL,
    Dependencias VARCHAR(11) DEFAULT 'SEGURIDAD',
    Novedad VARCHAR(80) DEFAULT 'PENDIENTE',        -- CORREGIDO: era NOT NULL
    Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_NVDVR_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_NVDVR_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla HUB_RECEPTOR_VIDEO
CREATE TABLE HUB (
    Item VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Cant VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL,
    IP VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) DEFAULT NULL,                 -- CORREGIDO: era NOT NULL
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
    Item VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Cant VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL,
    IP VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) DEFAULT NULL,                 -- CORREGIDO: era NOT NULL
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
    Item VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Cant VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL,
    IP VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) DEFAULT NULL,                 -- CORREGIDO: era NOT NULL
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
    Item VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Cant VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL,
    IP VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) DEFAULT NULL,                 -- CORREGIDO: era NOT NULL
    Placa_Homologada VARCHAR(80) UNIQUE DEFAULT NULL, 
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Sistema_Operativo VARCHAR(20) DEFAULT NULL,     -- CORREGIDO: era NOT NULL
    Verificado VARCHAR(80) DEFAULT NULL,
    Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_Switch_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Switch_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Telefonos
CREATE TABLE Telefonos (
    Item VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Cant VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL, 
    IP VARCHAR(15) DEFAULT NULL,
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'TELEFONO',
    Serie VARCHAR(50) PRIMARY KEY,
    Placa_2014 VARCHAR(60) DEFAULT NULL,            -- CORREGIDO: era NOT NULL
    Placa VARCHAR(50) DEFAULT NULL,                 -- CORREGIDO: era NOT NULL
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
    Item VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Cant VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Nombre VARCHAR(15) DEFAULT NULL,
    Placa VARCHAR(50) DEFAULT NULL,                 -- CORREGIDO: era NOT NULL
    Placa_Homologada VARCHAR(80) UNIQUE DEFAULT NULL, 
    IP VARCHAR(15) DEFAULT NULL,
    Serie VARCHAR(50) PRIMARY KEY,
    Software VARCHAR(50) DEFAULT NULL,              -- CORREGIDO: era NOT NULL
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'TABLETS',
    Imei VARCHAR(50) DEFAULT NULL,                  -- CORREGIDO: era NOT NULL
    Ram VARCHAR(4) DEFAULT NULL,                    -- CORREGIDO: era NOT NULL
    Disco_Duro VARCHAR(6) DEFAULT NULL,
    Tipo_Disco VARCHAR(10) DEFAULT NULL,            -- CORREGIDO: era NOT NULL
    Sistema_Operativo VARCHAR(50) DEFAULT NULL,
    Licencia_Windows VARCHAR(80) DEFAULT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL,
    Office VARCHAR(30) DEFAULT NULL,                -- CORREGIDO: era NOT NULL
    Version VARCHAR(20) DEFAULT NULL,
    Antivirus VARCHAR(20) DEFAULT NULL,             -- CORREGIDO: era NOT NULL
    Ubicacion_General VARCHAR(150) DEFAULT NULL,
    Area_Dependiente VARCHAR(100) DEFAULT NULL,     -- CORREGIDO: era NOT NULL
    Estado VARCHAR(100) DEFAULT 'PENDIENTE',        -- CORREGIDO: era NOT NULL
    Verificado_Por_Activos VARCHAR(80) DEFAULT NULL,
    Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_Tablets_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_Tablets_Ubicacion FOREIGN KEY (Ubicacion_General) REFERENCES Ubicaciones(Ubicacion)
);

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ 

-- Tabla Lector de Codigos
CREATE TABLE Lector_Codigos (
    Item VARCHAR(5) DEFAULT NULL,                   -- CORREGIDO: era NOT NULL
    Ubicacion_Especifica VARCHAR(150) DEFAULT NULL,
    Ubicacion VARCHAR(100) DEFAULT NULL,
    Placa VARCHAR(50) DEFAULT NULL,                 -- CORREGIDO: era NOT NULL
    Marca VARCHAR(50) DEFAULT NULL,
    Modelo VARCHAR(80) DEFAULT NULL,
    Tipo_Equipo VARCHAR(50) DEFAULT 'LECTOR DE CODIGOS',
    Serie VARCHAR(50) PRIMARY KEY,
    Area_Dependiente VARCHAR(100) DEFAULT NULL,     -- CORREGIDO: era NOT NULL
    Estado VARCHAR(100) DEFAULT 'PENDIENTE',        -- CORREGIDO: era NOT NULL
    Verificado_Por_Activos VARCHAR(80) DEFAULT NULL,
    Nombre_Responsable VARCHAR(100) DEFAULT NULL,
    Acta_Entrega ENUM('SI','NO') DEFAULT 'NO',
    Traslado VARCHAR(50) DEFAULT NULL,              -- CORREGIDO: era NOT NULL
    Observaciones VARCHAR(500) DEFAULT NULL,
    CONSTRAINT FK_LectorCodigos_Equipos FOREIGN KEY (Serie) REFERENCES Equipos(Serie),
    CONSTRAINT FK_LectorCodigos_Ubicacion FOREIGN KEY (Ubicacion) REFERENCES Ubicaciones(Ubicacion)
);


-- =====================================================================================================================================================================================================
--                                                                             PROCEDIMIENTOS ALMACENADOS PARA LA TABLA 'Equipos'
-- =====================================================================================================================================================================================================

-- ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
--                                                (☞ﾟヮﾟ)☞   1. Procedimiento Universal: Registro Rápido en la tabla Equipos.   ☜(ﾟヮﾟ☜)
-- El estado inicial del registro es 'BORRADOR'.
-- Solo se requiere la informacion esencial. (o゜▽゜)o☆

DELIMITER $$
CREATE PROCEDURE SP_RegistroRapido 
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100))
BEGIN
    -- Verificar si el equipo ya existe para evitar duplicados.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de serie ya existe en la tabla Equipos. .·´¯`(>n<)´¯`·. ';
    END IF;

    -- Insertar el registro con el estado inicial 'BORRADOR'.
    INSERT INTO Equipos 
    (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Estado_Registro)
    VALUES (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, 'BORRADOR');
END$$
DELIMITER ;

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*


-- ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
--                                                (☞ﾟヮﾟ)☞   2. Procedimiento para Completar la Información   ☜(ﾟヮﾟ☜)
-- Este procedimiento se encarga de completar la informacion de un equipo que ya fue registrado
-- previamente en la tabla Equipos con el estado 'BORRADOR'.
-- Inserta la informacion detallada en la tabla PC, Radios, Impresoras, etc... y luego actualiza el estado en la tabla Equipos.

-- ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
--  2.1 Procedimientos para la tabla de PC
DELIMITER $$
CREATE PROCEDURE SP_CompletarPC 
(IN p_Serie VARCHAR(50), IN p_Observaciones VARCHAR(500), IN p_Novedad VARCHAR(80), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion_Anterior VARCHAR(150), IN p_Placa_2014 VARCHAR(60),
 IN p_Placa VARCHAR(50), IN p_Placa_Homologada VARCHAR(80), IN p_Nombre_Equipo VARCHAR(50), IN p_IP VARCHAR(15), IN p_Formato_Entrega ENUM('SI','NO'), IN p_Formato_Traslado ENUM('SI','NO'),
 IN p_Correo VARCHAR(100), IN p_Usuario_Red VARCHAR(80), IN p_Usuario_Red3 VARCHAR(80), IN p_Office VARCHAR(50), IN p_Version VARCHAR(20), IN p_Ram VARCHAR(10), IN p_Disco_Duro VARCHAR(20),
 IN p_Tipo_Disco VARCHAR(10), IN p_Procesador VARCHAR(50), IN p_Dominio VARCHAR(50), IN p_Software_Zeus VARCHAR(100), IN p_Antivirus VARCHAR(20), IN p_Version2 VARCHAR(20), IN p_Verificacion_AntiV VARCHAR(255),
 IN p_Activado ENUM('SI','NO'), IN p_Sistema_Operativo VARCHAR(50), IN p_Activo ENUM('SI','NO'), IN p_Licencia_Windows VARCHAR(80), IN p_Nombre_Quien_Entrega VARCHAR(100), IN p_Nombre_Responsable VARCHAR(100),
 IN p_Ubicacion_General VARCHAR(150), IN p_Area_Dependiente VARCHAR(100), IN p_Estado VARCHAR(100), IN p_Verificado VARCHAR(50), IN p_Limpieza_Temporales VARCHAR(10), IN p_Actualizacion_General VARCHAR(10),
 IN p_Actualizacion_Antivirus VARCHAR(10), IN p_Fecha_Inicio_Garantia VARCHAR(10), IN p_Tiempo_Garantia VARCHAR(20), IN p_Fin_Garantia VARCHAR(10), IN p_Backup_Claro ENUM('SI','NO'))
BEGIN
    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: La PC no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;

    -- 2. Insertar los datos completos del PC
    INSERT INTO PC 
    (Serie, Observaciones, Novedad, Ubicacion_Especifica, Ubicacion_Anterior, Placa_2014, Placa, Placa_Homologada, Nombre_Equipo, Tipo_Equipo, Marca, Modelo, IP, Formato_Entrega, Formato_Traslado,
    Correo, Usuario_Red, Usuario_Red3, Office, Version, Ram, Disco_Duro, Tipo_Disco, Procesador, Dominio, Software_Zeus, Antivirus, Version2, Verificacion_AntiV, Activado, Sistema_Operativo, Activo,
    Licencia_Windows, Nombre_Quien_Entrega, Nombre_Responsable, Ubicacion_General, Area_Dependiente, Estado, Verificado, Limpieza_Temporales, Actualizacion_General, Actualizacion_Antivirus,
    Fecha_Inicio_Garantia, Tiempo_Garantia, Fin_Garantia, Backup_Claro)
    VALUES 
    (p_Serie, p_Observaciones, p_Novedad, p_Ubicacion_Especifica, p_Ubicacion_Anterior, p_Placa_2014, p_Placa, p_Placa_Homologada, p_Nombre_Equipo,
    (SELECT Tipo_Equipo FROM Equipos WHERE Serie = p_Serie), (SELECT Marca FROM Equipos WHERE Serie = p_Serie), (SELECT Modelo FROM Equipos WHERE Serie = p_Serie),
    p_IP, p_Formato_Entrega, p_Formato_Traslado, p_Correo, p_Usuario_Red, p_Usuario_Red3, p_Office, p_Version, p_Ram, p_Disco_Duro, p_Tipo_Disco, p_Procesador, p_Dominio, p_Software_Zeus,
    p_Antivirus, p_Version2, p_Verificacion_AntiV, p_Activado, p_Sistema_Operativo, p_Activo, p_Licencia_Windows, p_Nombre_Quien_Entrega, p_Nombre_Responsable, p_Ubicacion_General, p_Area_Dependiente,
    p_Estado, p_Verificado, p_Limpieza_Temporales, p_Actualizacion_General, p_Actualizacion_Antivirus, p_Fecha_Inicio_Garantia, p_Tiempo_Garantia, p_Fin_Garantia, p_Backup_Claro);

    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.2 Procedimientos para la tabla de Radios Generales
DELIMITER $$
CREATE PROCEDURE SP_CompletarRadios 
(IN p_Serie VARCHAR(50), IN p_Observaciones VARCHAR(500), IN p_Novedad VARCHAR(80), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion_Anterior VARCHAR(150), IN p_Placa VARCHAR(50),
    IN p_Para_Revisar_Placa VARCHAR(50), IN p_Nombre VARCHAR(100), IN p_Acta_Entrega ENUM('SI','NO'), IN p_Traslado VARCHAR(50), IN p_Nombre_Responsable VARCHAR(100),
    IN p_Ubicacion_General VARCHAR(150), IN p_Area_Dependiente VARCHAR(100), IN p_Verificado_Por_Activos VARCHAR(80))
BEGIN
    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: El Radio General no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar los datos completos del Radio
    INSERT INTO Radios (Observaciones, Novedad, Ubicacion_Especifica, Ubicacion_Anterior, Placa, Para_Revisar_Placa, Tipo_Equipo, Marca, Modelo,
    Serie, Nombre, Acta_Entrega, Traslado, Nombre_Responsable, Ubicacion_General, Area_Dependiente, Verificado_Por_Activos)
    VALUES 
    (p_Observaciones, p_Novedad, p_Ubicacion_Especifica, p_Ubicacion_Anterior, p_Placa, p_Para_Revisar_Placa, 'RADIO', (SELECT Marca FROM Equipos WHERE Serie = p_Serie),
    (SELECT Modelo FROM Equipos WHERE Serie = p_Serie), p_Serie, p_Nombre, p_Acta_Entrega, p_Traslado, p_Nombre_Responsable, p_Ubicacion_General, p_Area_Dependiente, p_Verificado_Por_Activos);


    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;
 
-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.3 Procedimientos para la tabla de Radios Seguridad  
DELIMITER $$
CREATE PROCEDURE SP_CompletarRadiosSeguridad 
(IN p_Serie VARCHAR(50), IN p_Observaciones VARCHAR(500), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Tipo_Equipo VARCHAR(50),
 IN p_Placa VARCHAR(50), IN p_Ubicacion_General VARCHAR(150), IN p_Area_Dependiente VARCHAR(100), IN p_Estado VARCHAR(80))
BEGIN

    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: El Radio de Seguridad no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar los datos completos del Radio de Seguridad
    INSERT INTO Radios_Seguridad (Observaciones, Ubicacion_Especifica, Marca, Modelo, Tipo_Equipo, Serie, Placa, Ubicacion_General, Area_Dependiente, Estado)
    VALUES 
    (p_Observaciones, p_Ubicacion_Especifica, p_Marca, p_Modelo, p_Tipo_Equipo, p_Serie, p_Placa, p_Ubicacion_General, p_Area_Dependiente, p_Estado);


    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.4 Procedimientos para la tabla de Impresoras
DELIMITER $$
CREATE PROCEDURE SP_CompletarImpresoras 
(IN p_Serie VARCHAR(50), IN p_Observaciones VARCHAR(500), IN p_Novedad VARCHAR(80), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion_Anterior VARCHAR(150), IN p_Placa_2014 VARCHAR(60),
 IN p_Placa VARCHAR(50), IN p_Placa_Homologada VARCHAR(80), IN p_Acta_Entrega ENUM('SI','NO'), IN p_Acta_Traslado ENUM('SI','NO'), IN p_Nombre VARCHAR(100), IN p_IP VARCHAR(15),
 IN p_Nombre_Responsable VARCHAR(100), IN p_Ubicacion_General VARCHAR(150), IN p_Area_Dependiente VARCHAR(100), IN p_Estado VARCHAR(80), IN p_Verificado_Por_Activos VARCHAR(80))
BEGIN

    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: La Impresora no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar los datos completos de la Impresora
    INSERT INTO Impresoras (Observaciones, Novedad, Ubicacion_Especifica, Ubicacion_Anterior, Placa_2014, Placa, Placa_Homologada, Tipo_Equipo, Marca, Modelo, Serie,
    Acta_Entrega, Acta_Traslado, Nombre, IP, Nombre_Responsable, Ubicacion_General, Area_Dependiente, Estado, Verificado_Por_Activos    )
    VALUES 
    ( p_Observaciones, p_Novedad, p_Ubicacion_Especifica, p_Ubicacion_Anterior, p_Placa_2014, p_Placa, p_Placa_Homologada, 'IMPRESORA',
    (SELECT Marca FROM Equipos WHERE Serie = p_Serie), (SELECT Modelo FROM Equipos WHERE Serie = p_Serie), p_Serie, p_Acta_Entrega, p_Acta_Traslado,
    p_Nombre, p_IP, p_Nombre_Responsable, p_Ubicacion_General, p_Area_Dependiente, p_Estado, p_Verificado_Por_Activos);


    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.5 Procedimientos para la tabla de Monitores
DELIMITER $$
CREATE PROCEDURE SP_CompletarMonitor 
(IN p_Serie VARCHAR(50), IN p_Observaciones VARCHAR(500), IN p_Item VARCHAR(5), IN p_Novedad VARCHAR(80), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion_Anterior VARCHAR(150),
 IN p_Placa_2014 VARCHAR(60), IN p_Placa VARCHAR(50), IN p_Placa_Homologada VARCHAR(80), IN p_Nombre_Responsable VARCHAR(100), IN p_Ubicacion_General VARCHAR(150),
 IN p_Area_Dependiente VARCHAR(100), IN p_Estado VARCHAR(80), IN p_Verificado VARCHAR(80))
BEGIN

    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: El Monitor no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar los datos completos del Monitor
    INSERT INTO Monitor (Observaciones, Item, Novedad, Ubicacion_Especifica, Ubicacion_Anterior, Placa_2014, Placa, Placa_Homologada, Marca, Modelo, Tipo_Equipo, Serie,
    Nombre_Responsable, Ubicacion_General, Area_Dependiente, Estado, Verificado)
    VALUES 
    (p_Observaciones, p_Item, p_Novedad, p_Ubicacion_Especifica, p_Ubicacion_Anterior, p_Placa_2014, p_Placa, p_Placa_Homologada,
    (SELECT Marca FROM Equipos WHERE Serie = p_Serie), (SELECT Modelo FROM Equipos WHERE Serie = p_Serie), 'MONITOR', p_Serie,
    p_Nombre_Responsable, p_Ubicacion_General, p_Area_Dependiente, p_Estado, p_Verificado);


    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.6 Procedimientos para la tabla de UPS
DELIMITER $$
CREATE PROCEDURE SP_CompletarUps 
(IN p_Serie VARCHAR(50), IN p_Item VARCHAR(5), IN p_Novedad VARCHAR(80), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion_Anterior VARCHAR(150), IN p_Placa_2014 VARCHAR(60),
 IN p_Placa VARCHAR(50), IN p_Placa_Homologada VARCHAR(80), IN p_Cabidades VARCHAR(10), IN p_Nombre_Responsable VARCHAR(100), IN p_Ubicacion_General VARCHAR(150),
 IN p_Area_Dependiente VARCHAR(100), IN p_Observaciones VARCHAR(500), IN p_Estado VARCHAR(80), IN p_Verificado VARCHAR(80), IN p_Acta_Entrega ENUM('SI','NO'))
BEGIN

    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: La UPS no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar los datos completos del UPS
    INSERT INTO Ups (Item, Novedad, Ubicacion_Especifica, Ubicacion_Anterior, Placa_2014, Placa, Placa_Homologada, Tipo_Equipo, Marca, Modelo, Serie, Cabidades,
    Nombre_Responsable, Ubicacion_General, Area_Dependiente, Observaciones, Estado, Verificado, Acta_Entrega)
    VALUES 
    (p_Item, p_Novedad, p_Ubicacion_Especifica, p_Ubicacion_Anterior, p_Placa_2014, p_Placa, p_Placa_Homologada, 'UPS',
    (SELECT Marca FROM Equipos WHERE Serie = p_Serie), (SELECT Modelo FROM Equipos WHERE Serie = p_Serie),
    p_Serie, p_Cabidades, p_Nombre_Responsable, p_Ubicacion_General, p_Area_Dependiente, p_Observaciones, p_Estado, p_Verificado, p_Acta_Entrega);


    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.7 Procedimientos para la tabla de Decodificadores
DELIMITER $$
CREATE PROCEDURE SP_CompletarDecodificadores 
(IN p_Serie VARCHAR(50), IN p_Item VARCHAR(5), IN p_Numero_Tatjeta VARCHAR(20), IN p_ID VARCHAR(15), IN p_Suscripcion VARCHAR(20), IN p_Ubicacion_Especifica VARCHAR(150),
 IN p_Ubicacion VARCHAR(100), IN p_Observaciones VARCHAR(500))
BEGIN
    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: El Decodificador no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar los datos completos del Decodificador
    INSERT INTO Decodificadores (Item, Tipo_Equipo, Numero_Tatjeta, ID, Serie, Modelo, Suscripcion, Marca, Ubicacion_Especifica, Ubicacion, Observaciones)
    VALUES 
    (p_Item, 'DECODIFICADORES', p_Numero_Tatjeta, p_ID, p_Serie, (SELECT Modelo FROM Equipos WHERE Serie = p_Serie),
    p_Suscripcion, (SELECT Marca FROM Equipos WHERE Serie = p_Serie), p_Ubicacion_Especifica, p_Ubicacion, p_Observaciones);


    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.8 Procedimientos para la tabla de Varios
DELIMITER $$
CREATE PROCEDURE SP_CompletarVarios 
(IN p_Serie VARCHAR(50), IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_IP VARCHAR(15), IN p_Placa VARCHAR(50), IN p_Ubicacion_Especifica VARCHAR(150),
 IN p_Ubicacion VARCHAR(100), IN p_Dependencia VARCHAR(11), IN p_Observaciones VARCHAR(500) )
BEGIN

    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error:Los Varios Equipo no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar los datos completos del equipo Vario
    INSERT INTO Varios (Item, Cant, IP, Placa, Tipo_Equipo, Serie, Modelo, Marca, Ubicacion_Especifica, Ubicacion, Dependencia, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_IP, p_Placa, 'VARIOS', p_Serie, (SELECT Modelo FROM Equipos WHERE Serie = p_Serie),
    (SELECT Marca FROM Equipos WHERE Serie = p_Serie), p_Ubicacion_Especifica, p_Ubicacion, p_Dependencia, p_Observaciones);


    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.9 Procedimientos para la tabla de Camaras
DELIMITER $$
CREATE PROCEDURE SP_CompletarCamaras 
(IN p_Serie VARCHAR(50), IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_IP VARCHAR(15), IN p_Placa VARCHAR(50), IN p_Ubicacion_Especifica VARCHAR(150),
 IN p_Ubicacion VARCHAR(100), IN p_Novedad VARCHAR(50), IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Las Camaras no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar los datos completos de la camara
    INSERT INTO Camaras (Item, Cant, IP, Placa, Tipo_Equipo, Serie, Modelo, Marca, Ubicacion_Especifica, Ubicacion, Novedad, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_IP, p_Placa, 'CAMARA', p_Serie, (SELECT Modelo FROM Equipos WHERE Serie = p_Serie),
    (SELECT Marca FROM Equipos WHERE Serie = p_Serie), p_Ubicacion_Especifica, p_Ubicacion, p_Novedad, p_Observaciones);


    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.10 Procedimientos para la tabla de NV_DVR
DELIMITER $$
CREATE PROCEDURE SP_CompletarNVDVR 
(IN p_Serie VARCHAR(50), IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_IP VARCHAR(15), IN p_Placa VARCHAR(50), IN p_Ubicacion_Especifica VARCHAR(150),
 IN p_Ubicacion VARCHAR(100), IN p_Dependencias VARCHAR(11), IN p_Novedad VARCHAR(80), IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: El NV DVR no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar los datos completos del NV_DVR
    INSERT INTO NV_DVR (Item, Cant, IP, Placa, Tipo_Equipo, Serie, Modelo, Marca, Ubicacion_Especifica, Ubicacion, Dependencias, Novedad, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_IP, p_Placa, 'NV_DVR', p_Serie, (SELECT Modelo FROM Equipos WHERE Serie = p_Serie),
    (SELECT Marca FROM Equipos WHERE Serie = p_Serie), p_Ubicacion_Especifica, p_Ubicacion, p_Dependencias,
    p_Novedad, p_Observaciones);


    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.11 Procedimientos para la tabla de HUB_RECEPTOR_VIDEO
DELIMITER $$
CREATE PROCEDURE SP_CompletarHUB 
(IN p_Serie VARCHAR(50), IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion VARCHAR(100), IN p_IP VARCHAR(15), IN p_Placa VARCHAR(50),
 IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: El HUB_RECEPTOR_VIDEO no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar los datos completos del HUB
    INSERT INTO HUB (Item, Cant, Ubicacion_Especifica, Ubicacion, IP, Placa, Tipo_Equipo, Serie, Modelo, Marca, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_Ubicacion_Especifica, p_Ubicacion, p_IP, p_Placa, 'HUB RECEPTOR VIDEO', p_Serie,
    (SELECT Modelo FROM Equipos WHERE Serie = p_Serie), (SELECT Marca FROM Equipos WHERE Serie = p_Serie), p_Observaciones);


    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.12 Procedimientos para la tabla de Raicecom
DELIMITER $$
CREATE PROCEDURE SP_CompletarRaicecom (
    IN p_Serie VARCHAR(50),
    IN p_Item VARCHAR(5),
    IN p_Cant VARCHAR(5),
    IN p_Ubicacion_Especifica VARCHAR(150),
    IN p_Ubicacion VARCHAR(100),
    IN p_IP VARCHAR(15),
    IN p_Placa VARCHAR(50),
    IN p_Observaciones VARCHAR(500)
)
BEGIN
    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: El Raicecom no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;

    -- 2. Insertar los datos completos del equipo
    INSERT INTO Raicecom (Item, Cant, Ubicacion_Especifica, Ubicacion, IP, Placa, Tipo_Equipo, Serie, Modelo, Marca, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_Ubicacion_Especifica, p_Ubicacion, p_IP, p_Placa, 'RAICECOM',
    p_Serie, (SELECT Modelo FROM Equipos WHERE Serie = p_Serie), (SELECT Marca FROM Equipos WHERE Serie = p_Serie), p_Observaciones);

    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.13 Procedimientos para la tabla de ROUTER_INTERNET
DELIMITER $$
CREATE PROCEDURE SP_CompletarROUTER_INTERNET 
(IN p_Serie VARCHAR(50), IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion VARCHAR(100), 
IN p_IP VARCHAR(15), IN p_Placa VARCHAR(50), IN p_Observaciones VARCHAR(500))

BEGIN
    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: El ROUTER_INTERNET no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar los datos completos del router
    INSERT INTO ROUTER_INTERNET (Item, Cant, Ubicacion_Especifica, Ubicacion, IP, Placa, Tipo_Equipo, Serie, Modelo, Marca, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_Ubicacion_Especifica, p_Ubicacion, p_IP, p_Placa, 'ROUTER', p_Serie,
    (SELECT Modelo FROM Equipos WHERE Serie = p_Serie), (SELECT Marca FROM Equipos WHERE Serie = p_Serie), p_Observaciones);


    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.14 Procedimientos para la tabla de Swicth
DELIMITER $$
CREATE PROCEDURE SP_CompletarSwitch 
(IN p_Serie VARCHAR(50), IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion VARCHAR(100), IN p_IP VARCHAR(15),
 IN p_Placa VARCHAR(50), IN p_Observaciones VARCHAR(500), IN p_Sistema_Operativo VARCHAR(20), IN p_Verificado VARCHAR(80))
BEGIN

    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: El Swicth no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar los datos completos del Switch
    INSERT INTO Switch (Item, Cant, Ubicacion_Especifica, Ubicacion, IP, Placa, Placa_Homologada, Marca, Modelo, Serie, Sistema_Operativo, Verificado, Observaciones, Tipo_Equipo)
    VALUES 
    (p_Item, p_Cant, p_Ubicacion_Especifica, p_Ubicacion, p_IP, p_Placa, (SELECT Placa_Homologada FROM Equipos WHERE Serie = p_Serie),
    (SELECT Marca FROM Equipos WHERE Serie = p_Serie), (SELECT Modelo FROM Equipos WHERE Serie = p_Serie), p_Serie, p_Sistema_Operativo,
    p_Verificado, p_Observaciones, 'SWITCH');


    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.15 Procedimientos para la tabla de Telefonos
DELIMITER $$
CREATE PROCEDURE SP_CompletarTelefonos 
(IN p_Serie VARCHAR(50), IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion VARCHAR(100), IN p_IP VARCHAR(15),
 IN p_Observaciones VARCHAR(500), IN p_Placa_2014 VARCHAR(60), IN p_Placa VARCHAR(50), IN p_Nombre_Responsable VARCHAR(100), IN p_Area_Dependiente VARCHAR(100),
 IN p_Estado VARCHAR(80))
BEGIN

    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: El Telefonos no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar los datos completos del telefono
    INSERT INTO Telefonos (Item, Cant, Ubicacion_Especifica, Ubicacion, IP, Marca, Modelo, Tipo_Equipo, Serie, Placa_2014, Placa, Nombre_Responsable,
    Area_Dependiente, Estado, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_Ubicacion_Especifica, p_Ubicacion, p_IP, (SELECT Marca FROM Equipos WHERE Serie = p_Serie), 
    (SELECT Modelo FROM Equipos WHERE Serie = p_Serie), 'TELEFONO', p_Serie, p_Placa_2014, p_Placa, p_Nombre_Responsable,
    p_Area_Dependiente, p_Estado, p_Observaciones);


    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.16 Procedimientos para la tabla de Tablets
DELIMITER $$
CREATE PROCEDURE SP_CompletarTablets 
(IN p_Serie VARCHAR(50), IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Nombre VARCHAR(15), IN p_Placa VARCHAR(50), IN p_IP VARCHAR(15),
IN p_Software VARCHAR(50), IN p_Imei VARCHAR(50), IN p_Ram VARCHAR(4), IN p_Disco_Duro VARCHAR(6), IN p_Tipo_Disco VARCHAR(10), IN p_Sistema_Operativo VARCHAR(50),
IN p_Licencia_Windows VARCHAR(80), IN p_Nombre_Responsable VARCHAR(100), IN p_Office VARCHAR(30), IN p_Version VARCHAR(20), IN p_Antivirus VARCHAR(20), 
IN p_Ubicacion_General VARCHAR(150), IN p_Area_Dependiente VARCHAR(100), IN p_Estado VARCHAR(100), IN p_Verificado_Por_Activos VARCHAR(80), IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: La Tablet no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar los datos completos de la tablet
    INSERT INTO Tablets (Item, Cant, Ubicacion_Especifica, Nombre, Placa, Placa_Homologada, IP, Serie, Software, Marca, Modelo, Tipo_Equipo,
    Imei, Ram, Disco_Duro, Tipo_Disco, Sistema_Operativo, Licencia_Windows, Nombre_Responsable, Office, Version, Antivirus, Ubicacion_General,
    Area_Dependiente, Estado, Verificado_Por_Activos, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_Ubicacion_Especifica, p_Nombre, p_Placa, (SELECT Placa_Homologada FROM Equipos WHERE Serie = p_Serie),
    p_IP, p_Serie, p_Software, (SELECT Marca FROM Equipos WHERE Serie = p_Serie), (SELECT Modelo FROM Equipos WHERE Serie = p_Serie),
    'TABLETS', p_Imei, p_Ram, p_Disco_Duro, p_Tipo_Disco, p_Sistema_Operativo, p_Licencia_Windows, p_Nombre_Responsable, p_Office, p_Version,
    p_Antivirus, p_Ubicacion_General, p_Area_Dependiente, p_Estado, p_Verificado_Por_Activos, p_Observaciones);


    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.17 Procedimientos para la tabla de Lector de Codigos
DELIMITER $$
CREATE PROCEDURE SP_CompletarLectorCodigos 
(IN p_Serie VARCHAR(50), IN p_Item VARCHAR(5), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion VARCHAR(100), IN p_Placa VARCHAR(50), IN p_Area_Dependiente VARCHAR(100),
 IN p_Estado VARCHAR(100), IN p_Verificado_Por_Activos VARCHAR(80), IN p_Nombre_Responsable VARCHAR(100), IN p_Acta_Entrega ENUM('SI','NO'), IN p_Traslado VARCHAR(50),
 IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Verificar si el equipo existe en la tabla Equipos
    IF NOT EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: El Lector de Codigos no existe en el registro principal. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar los datos completos del Lector_Codigos
    INSERT INTO Lector_Codigos (Item, Ubicacion_Especifica, Ubicacion, Placa, Marca, Modelo, Tipo_Equipo, Serie, Area_Dependiente, Estado,
    Verificado_Por_Activos, Nombre_Responsable, Acta_Entrega, Traslado, Observaciones)
    VALUES 
    (p_Item, p_Ubicacion_Especifica, p_Ubicacion, p_Placa, (SELECT Marca FROM Equipos WHERE Serie = p_Serie),
    (SELECT Modelo FROM Equipos WHERE Serie = p_Serie), 'LECTOR DE CODIGOS', p_Serie, p_Area_Dependiente,
    p_Estado, p_Verificado_Por_Activos, p_Nombre_Responsable, p_Acta_Entrega, p_Traslado, p_Observaciones);


    -- 3. Actualizar el estado en la tabla Equipos a 'COMPLETO'
-- Actualizamos la tabla Equipos con los campos clave
    UPDATE Equipos
    SET 
        Placa_2014 = p_Placa_2014,
        Placa = p_Placa,
        Placa_Homologada = p_Placa_Homologada,
        Nombre_Equipo = p_Nombre_Equipo,
        Responsable = p_Nombre_Responsable,
        Estado = p_Estado,
        Estado_Registro = 'COMPLETO'
    WHERE Serie = p_Serie;
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

-- ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
--                                                (☞ﾟヮﾟ)☞   2. Procedimiento para Registrar un equipo completo en un solo paso.   ☜(ﾟヮﾟ☜)
-- Este procedimiento se encarga de registrar un Equipo completo en un solo paso.
-- Inserta la informacion en la tabla Equipos y a su tabla correspondiente.
-- ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
--  2.1.1 Procedimientos para la tabla de PC
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoPC
-- Parametros para la tabla Equipos
 (IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100), IN p_Placa VARCHAR(50), IN p_Placa_Homologada VARCHAR(80), IN p_Placa_2014 VARCHAR(60),
    -- Parametros adicionales para la tabla PC
    IN p_Observaciones VARCHAR(500), IN p_Novedad VARCHAR(80), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion_Anterior VARCHAR(150), IN p_Nombre_Equipo VARCHAR(50),
    IN p_IP VARCHAR(15), IN p_Formato_Entrega ENUM('SI','NO'), IN p_Formato_Traslado ENUM('SI','NO'), IN p_Correo VARCHAR(100), IN p_Usuario_Red VARCHAR(80), IN p_Usuario_Red3 VARCHAR(80),
    IN p_Office VARCHAR(50), IN p_Version VARCHAR(20), IN p_Ram VARCHAR(10), IN p_Disco_Duro VARCHAR(20), IN p_Tipo_Disco VARCHAR(10), IN p_Procesador VARCHAR(50), IN p_Dominio VARCHAR(50),
    IN p_Software_Zeus VARCHAR(100), IN p_Antivirus VARCHAR(20), IN p_Version2 VARCHAR(20), IN p_Verificacion_AntiV VARCHAR(255), IN p_Activado ENUM('SI','NO'), IN p_Sistema_Operativo VARCHAR(50),
    IN p_Activo ENUM('SI','NO'), IN p_Licencia_Windows VARCHAR(80), IN p_Nombre_Quien_Entrega VARCHAR(100), IN p_Nombre_Responsable VARCHAR(100), IN p_Ubicacion_General VARCHAR(150), IN p_Area_Dependiente VARCHAR(100),
    IN p_Estado VARCHAR(100), IN p_Verificado VARCHAR(50), IN p_Limpieza_Temporales VARCHAR(10), IN p_Actualizacion_General VARCHAR(10), IN p_Actualizacion_Antivirus VARCHAR(10),
    IN p_Fecha_Inicio_Garantia VARCHAR(10), IN p_Tiempo_Garantia VARCHAR(20), IN p_Fin_Garantia VARCHAR(10), IN p_Backup_Claro ENUM('SI','NO'))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie en Pc ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Placa_Homologada, Placa_2014, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, p_Placa_Homologada, p_Placa_2014, 'COMPLETO');
    
    
    -- 3. Insertar la informacion detallada del PC en la tabla PC.
    INSERT INTO PC (Serie, Observaciones, Novedad, Ubicacion_Especifica, Ubicacion_Anterior, Placa_2014, Placa, Placa_Homologada, Nombre_Equipo, Tipo_Equipo, Marca, Modelo,
    IP, Formato_Entrega, Formato_Traslado, Correo, Usuario_Red, Usuario_Red3, Office, Version, Ram, Disco_Duro, Tipo_Disco, Procesador, Dominio, Software_Zeus, Antivirus, 
    Version2, Verificacion_AntiV, Activado, Sistema_Operativo, Activo, Licencia_Windows, Nombre_Quien_Entrega, Nombre_Responsable, Ubicacion_General, Area_Dependiente, Estado,
    Verificado, Limpieza_Temporales, Actualizacion_General, Actualizacion_Antivirus, Fecha_Inicio_Garantia, Tiempo_Garantia, Fin_Garantia, Backup_Claro)
    VALUES 
    (p_Serie, p_Observaciones, p_Novedad, p_Ubicacion_Especifica, p_Ubicacion_Anterior, p_Placa_2014, p_Placa, p_Placa_Homologada,
    p_Nombre_Equipo, p_Tipo_Equipo, p_Marca, p_Modelo, p_IP, p_Formato_Entrega, p_Formato_Traslado, p_Correo, p_Usuario_Red, p_Usuario_Red3,
    p_Office, p_Version, p_Ram, p_Disco_Duro, p_Tipo_Disco, p_Procesador, p_Dominio, p_Software_Zeus, p_Antivirus, p_Version2, p_Verificacion_AntiV,
    p_Activado, p_Sistema_Operativo, p_Activo, p_Licencia_Windows, p_Nombre_Quien_Entrega, p_Nombre_Responsable, p_Ubicacion_General, p_Area_Dependiente,
    p_Estado, p_Verificado, p_Limpieza_Temporales, p_Actualizacion_General, p_Actualizacion_Antivirus, p_Fecha_Inicio_Garantia, p_Tiempo_Garantia, p_Fin_Garantia, p_Backup_Claro);
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.2.1 Procedimientos para la tabla de Radios Generales
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoRadios 
-- Parametros para la tabla Equipos
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100), IN p_Placa VARCHAR(50), 
    -- Parametros adicionales para la tabla Radios
    IN p_Observaciones VARCHAR(500), IN p_Novedad VARCHAR(80), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion_Anterior VARCHAR(150),
    IN p_Para_Revisar_Placa VARCHAR(50), IN p_Nombre VARCHAR(100), IN p_Acta_Entrega ENUM('SI','NO'), IN p_Traslado VARCHAR(50), IN p_Nombre_Responsable VARCHAR(100),
    IN p_Ubicacion_General VARCHAR(150), IN p_Area_Dependiente VARCHAR(100), IN p_Verificado_Por_Activos VARCHAR(80))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie en Radios (General) ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, 'COMPLETO');


    -- 3. Insertar la informacion detallada del Radio en la tabla Radios.
    INSERT INTO Radios (Observaciones, Novedad, Ubicacion_Especifica, Ubicacion_Anterior, Placa, Para_Revisar_Placa, Tipo_Equipo, Marca, Modelo, Serie,
    Nombre, Acta_Entrega, Traslado, Nombre_Responsable, Ubicacion_General, Area_Dependiente, Verificado_Por_Activos)
    VALUES 
    (p_Observaciones, p_Novedad, p_Ubicacion_Especifica, p_Ubicacion_Anterior, p_Placa, p_Para_Revisar_Placa, p_Tipo_Equipo, p_Marca,
    p_Modelo, p_Serie, p_Nombre, p_Acta_Entrega, p_Traslado, p_Nombre_Responsable, p_Ubicacion_General, p_Area_Dependiente, p_Verificado_Por_Activos);
END$$
DELIMITER ;
 
-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.3.1 Procedimientos para la tabla de Radios Seguridad  
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoRadiosSeguridad 
 -- Parametros para la tabla Equipos
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100), IN p_Placa VARCHAR(50),
    -- Parametros adicionales para la tabla Radios_Seguridad
    IN p_Observaciones VARCHAR(500), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion_General VARCHAR(150), IN p_Area_Dependiente VARCHAR(100),
    IN p_Estado VARCHAR(80))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie de Radios de Seguridad ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Estado_Registro)
    VALUES
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, 'COMPLETO');


    -- 3. Insertar la informacion detallada del Radio de Seguridad en la tabla Radios_Seguridad.
    INSERT INTO Radios_Seguridad (Observaciones, Ubicacion_Especifica, Marca, Modelo, Tipo_Equipo, Serie, Placa, Ubicacion_General, Area_Dependiente, Estado)
    VALUES
    (p_Observaciones, p_Ubicacion_Especifica, p_Marca, p_Modelo, p_Tipo_Equipo, p_Serie, p_Placa, p_Ubicacion_General, p_Area_Dependiente, p_Estado);
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.4.1 Procedimientos para la tabla de Impresoras
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoImpresoras 
-- Parametros para la tabla Equipos
 (IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100), IN p_Placa VARCHAR(50),
  IN p_Placa_Homologada VARCHAR(80), IN p_Placa_2014 VARCHAR(60),
  -- Parametros adicionales para la tabla Impresoras
    IN p_Observaciones VARCHAR(500), IN p_Novedad VARCHAR(80), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion_Anterior VARCHAR(150),
    IN p_Acta_Entrega ENUM('SI','NO'), IN p_Acta_Traslado ENUM('SI','NO'), IN p_Nombre VARCHAR(100), IN p_IP VARCHAR(15), IN p_Nombre_Responsable VARCHAR(100),
    IN p_Ubicacion_General VARCHAR(150), IN p_Area_Dependiente VARCHAR(100), IN p_Estado VARCHAR(80), IN p_Verificado_Por_Activos VARCHAR(80))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie de Impresoras ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Placa_Homologada, Placa_2014, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, p_Placa_Homologada, p_Placa_2014, 'COMPLETO');


    -- 3. Insertar la informacion detallada de la Impresora en la tabla Impresoras.
    INSERT INTO Impresoras (Observaciones, Novedad, Ubicacion_Especifica, Ubicacion_Anterior, Placa_2014, Placa, Placa_Homologada,
    Tipo_Equipo, Marca, Modelo, Serie, Acta_Entrega, Acta_Traslado, Nombre, IP, Nombre_Responsable, Ubicacion_General, Area_Dependiente, Estado, Verificado_Por_Activos)
    VALUES 
    (p_Observaciones, p_Novedad, p_Ubicacion_Especifica, p_Ubicacion_Anterior, p_Placa_2014, p_Placa, p_Placa_Homologada,
    p_Tipo_Equipo, p_Marca, p_Modelo, p_Serie, p_Acta_Entrega, p_Acta_Traslado, p_Nombre, p_IP, p_Nombre_Responsable, p_Ubicacion_General,
    p_Area_Dependiente, p_Estado, p_Verificado_Por_Activos);
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.5.1 Procedimientos para la tabla de Monitores
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoMonitor 
    -- Parametros para la tabla Equipos
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100), IN p_Placa VARCHAR(50),
 IN p_Placa_Homologada VARCHAR(80), IN p_Placa_2014 VARCHAR(60),
 -- Parametros adicionales para la tabla Monitor
  IN p_Observaciones VARCHAR(500), IN p_Item VARCHAR(5), IN p_Novedad VARCHAR(80), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion_Anterior VARCHAR(150),
  IN p_Nombre_Responsable VARCHAR(100), IN p_Ubicacion_General VARCHAR(150), IN p_Area_Dependiente VARCHAR(100), IN p_Estado VARCHAR(80), IN p_Verificado VARCHAR(80))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie del Monitor ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Placa_Homologada, Placa_2014, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, p_Placa_Homologada, p_Placa_2014, 'COMPLETO');


    -- 3. Insertar la informacion detallada del Monitor en la tabla Monitor.
    INSERT INTO Monitor (Observaciones, Item, Novedad, Ubicacion_Especifica, Ubicacion_Anterior, Placa_2014, Placa, Placa_Homologada, Marca, Modelo, Tipo_Equipo,
    Serie, Nombre_Responsable, Ubicacion_General, Area_Dependiente, Estado, Verificado)
    VALUES 
    (p_Observaciones, p_Item, p_Novedad, p_Ubicacion_Especifica, p_Ubicacion_Anterior, p_Placa_2014, p_Placa, p_Placa_Homologada,
    p_Marca, p_Modelo, p_Tipo_Equipo, p_Serie, p_Nombre_Responsable, p_Ubicacion_General, p_Area_Dependiente, p_Estado, p_Verificado);
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.6.1 Procedimientos para la tabla de UPS
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoUps 
-- Parametros para la tabla Equipos
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100), IN p_Placa VARCHAR(50),
 IN p_Placa_Homologada VARCHAR(80), IN p_Placa_2014 VARCHAR(60),
-- Parametros adicionales para la tabla Ups 
   IN p_Item VARCHAR(5), IN p_Novedad VARCHAR(80), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Ubicacion_Anterior VARCHAR(150), IN p_Cabidades VARCHAR(10),
   IN p_Nombre_Responsable VARCHAR(100), IN p_Ubicacion_General VARCHAR(150), IN p_Area_Dependiente VARCHAR(100), IN p_Observaciones VARCHAR(500), IN p_Estado VARCHAR(80),
   IN p_Verificado VARCHAR(80), IN p_Acta_Entrega ENUM('SI','NO'))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie de UPS ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Placa_Homologada, Placa_2014, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, p_Placa_Homologada, p_Placa_2014, 'COMPLETO');


    -- 3. Insertar la informacion detallada del UPS en la tabla Ups.
    INSERT INTO Ups (Item, Novedad, Ubicacion_Especifica, Ubicacion_Anterior, Placa_2014, Placa, Placa_Homologada, Tipo_Equipo, Marca, Modelo, Serie, Cabidades,
    Nombre_Responsable, Ubicacion_General, Area_Dependiente, Observaciones, Estado, Verificado, Acta_Entrega)
    VALUES 
    (p_Item, p_Novedad, p_Ubicacion_Especifica, p_Ubicacion_Anterior, p_Placa_2014, p_Placa,
    p_Placa_Homologada, p_Tipo_Equipo, p_Marca, p_Modelo, p_Serie, p_Cabidades, p_Nombre_Responsable,
    p_Ubicacion_General, p_Area_Dependiente, p_Observaciones, p_Estado, p_Verificado, p_Acta_Entrega    );
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.7.1 Procedimientos para la tabla de Decodificadores
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoDecodificadores 
    -- Parametros para la tabla Equipos
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100), IN p_Placa VARCHAR(50),
IN p_Placa_Homologada VARCHAR(80), IN p_Placa_2014 VARCHAR(60),
-- Parametros adicionales para la tabla Decodificadores
   IN p_Item VARCHAR(5), IN p_Numero_Tatjeta VARCHAR(20), IN p_ID VARCHAR(15), IN p_Suscripcion VARCHAR(20), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie de Decodificadores ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Placa_Homologada, Placa_2014, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, p_Placa_Homologada, p_Placa_2014, 'COMPLETO');


    -- 3. Insertar la informacion detallada del Decodificador en la tabla Decodificadores.
    INSERT INTO Decodificadores (Item, Tipo_Equipo, Numero_Tatjeta, ID, Serie, Modelo, Suscripcion, Marca, Ubicacion_Especifica, Ubicacion, Observaciones)
    VALUES 
    (p_Item, p_Tipo_Equipo, p_Numero_Tatjeta, p_ID, p_Serie, p_Modelo, p_Suscripcion, p_Marca, p_Ubicacion_Especifica, p_Ubicacion, p_Observaciones);
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.8.1 Procedimientos para la tabla de Varios
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoVarios 
    -- Parametros para la tabla Equipos
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100),
 IN p_Placa_Homologada VARCHAR(80), IN p_Placa_2014 VARCHAR(60),
-- Parametros adicionales para la tabla Varios
   IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_IP VARCHAR(15), IN p_Placa VARCHAR(50), IN p_Ubicacion_Especifica VARCHAR(150),
   IN p_Dependencia VARCHAR(11), IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie de Varios ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Placa_Homologada, Placa_2014, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, p_Placa_Homologada, p_Placa_2014, 'COMPLETO');


    -- 3. Insertar la informacion detallada del equipo Vario en la tabla Varios.
    INSERT INTO Varios (Item, Cant, IP, Placa, Tipo_Equipo, Serie, Modelo, Marca, Ubicacion_Especifica, Ubicacion, Dependencia, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_IP, p_Placa, p_Tipo_Equipo, p_Serie, p_Modelo, p_Marca, p_Ubicacion_Especifica, p_Ubicacion, p_Dependencia, p_Observaciones);
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.9.1 Procedimientos para la tabla de Camaras
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoCamaras 
    -- Parametros para la tabla Equipos
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100), 
 IN p_Placa_Homologada VARCHAR(80), IN p_Placa_2014 VARCHAR(60),
 -- Parametros adicionales para la tabla Camaras
    IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_IP VARCHAR(15), IN p_Placa VARCHAR(50), IN p_Ubicacion_Especifica VARCHAR(150),
    IN p_Novedad VARCHAR(50), IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie de Camaras ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Placa_Homologada, Placa_2014, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, p_Placa_Homologada, p_Placa_2014, 'COMPLETO');


    -- 3. Insertar la informacion detallada de la camara en la tabla Camaras.
    INSERT INTO Camaras (Item, Cant, IP, Placa, Tipo_Equipo, Serie, Modelo, Marca, Ubicacion_Especifica, Ubicacion, Novedad, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_IP, p_Placa, p_Tipo_Equipo, p_Serie, p_Modelo, p_Marca, p_Ubicacion_Especifica,
     p_Ubicacion, p_Novedad, p_Observaciones);
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.10.1 Procedimientos para la tabla de NV_DVR
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoNVDVR 
    -- Parametros para la tabla Equipos
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100), 
 IN p_Placa_Homologada VARCHAR(80),IN p_Placa_2014 VARCHAR(60),
  -- Parametros adicionales para la tabla NV_DVR
   IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_IP VARCHAR(15), IN p_Placa VARCHAR(50), IN p_Ubicacion_Especifica VARCHAR(150), 
   IN p_Dependencias VARCHAR(11), IN p_Novedad VARCHAR(80), IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie de NV DVR ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;

    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Placa_Homologada, Placa_2014, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, p_Placa_Homologada, p_Placa_2014, 'COMPLETO');


    -- 3. Insertar la informacion detallada del NV_DVR en la tabla NV_DVR.
    INSERT INTO NV_DVR (Item, Cant, IP, Placa, Tipo_Equipo, Serie, Modelo, Marca, Ubicacion_Especifica, Ubicacion, Dependencias, Novedad, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_IP, p_Placa, p_Tipo_Equipo, p_Serie, p_Modelo, p_Marca, p_Ubicacion_Especifica, p_Ubicacion, p_Dependencias, p_Novedad, p_Observaciones);
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.11.1 Procedimientos para la tabla de HUB_RECEPTOR_VIDEO
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoHUB 
    -- Parametros para la tabla Equipos
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100), 
 IN p_Placa_Homologada VARCHAR(80), IN p_Placa_2014 VARCHAR(60),
-- Parametros adicionales para la tabla HUB
   IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_Ubicacion_Especifica VARCHAR(150), IN p_IP VARCHAR(15), IN p_Placa VARCHAR(50),
   IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie de Hub Receptor de Video ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Placa_Homologada, Placa_2014, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, p_Placa_Homologada, p_Placa_2014, 'COMPLETO');


    -- 3. Insertar la informacion detallada del HUB en la tabla HUB.
    INSERT INTO HUB (Item, Cant, Ubicacion_Especifica, Ubicacion, IP, Placa, Tipo_Equipo, Serie, Modelo, Marca, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_Ubicacion_Especifica, p_Ubicacion, p_IP, p_Placa, p_Tipo_Equipo, p_Serie, p_Modelo, p_Marca, p_Observaciones);
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.12.1 Procedimientos para la tabla de Raicecom
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoRaicecom 
    -- Parametros para la tabla Equipos
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50),IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100), IN p_Placa_Homologada VARCHAR(80),
 IN p_Placa_2014 VARCHAR(60),
-- Parametros adicionales para la tabla Raicecom
   IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_Ubicacion_Especifica VARCHAR(150), IN p_IP VARCHAR(15),
   IN p_Placa VARCHAR(50), IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie de Raicecom ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Placa_Homologada, Placa_2014, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, p_Placa_Homologada, p_Placa_2014, 'COMPLETO');


    -- 3. Insertar la informacion detallada del equipo en la tabla Raicecom.
    INSERT INTO Raicecom (Item, Cant, Ubicacion_Especifica, Ubicacion, IP, Placa, Tipo_Equipo, Serie, Modelo, Marca, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_Ubicacion_Especifica, p_Ubicacion, p_IP, p_Placa, p_Tipo_Equipo, p_Serie, p_Modelo, p_Marca, p_Observaciones);
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.13.1 Procedimientos para la tabla de ROUTER_INTERNET
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoROUTER_INTERNET 
    -- Parametros para la tabla Equipos
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100), IN p_Placa_Homologada VARCHAR(80),
 IN p_Placa_2014 VARCHAR(60),
 -- Parametros adicionales para la tabla ROUTER_INTERNET
   IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_Ubicacion_Especifica VARCHAR(150), IN p_IP VARCHAR(15), IN p_Placa VARCHAR(50),
   IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie de Router Internet ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Placa_Homologada, Placa_2014, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, p_Placa_Homologada, p_Placa_2014, 'COMPLETO');


    -- 3. Insertar la informacion detallada del router en la tabla ROUTER_INTERNET.
    INSERT INTO ROUTER_INTERNET (Item, Cant, Ubicacion_Especifica, Ubicacion, IP, Placa, Tipo_Equipo, Serie, Modelo, Marca, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_Ubicacion_Especifica, p_Ubicacion, p_IP, p_Placa, p_Tipo_Equipo, p_Serie, p_Modelo, p_Marca, p_Observaciones);
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.14.1 Procedimientos para la tabla de Swicth
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoSwitch 
    -- Parametros para la tabla Equipos
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100),
 IN p_Placa_Homologada VARCHAR(80), IN p_Placa_2014 VARCHAR(60),
-- Parametros adicionales para la tabla Switch
  IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_Ubicacion_Especifica VARCHAR(150), IN p_IP VARCHAR(15), IN p_Placa VARCHAR(50), IN p_Sistema_Operativo VARCHAR(20),
 IN p_Verificado VARCHAR(80), IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie de Switch ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos ( Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Placa_Homologada, Placa_2014, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, p_Placa_Homologada, p_Placa_2014, 'COMPLETO');


    -- 3. Insertar la informacion detallada del Switch en la tabla Switch.
    INSERT INTO Switch (Item, Cant, Ubicacion_Especifica, Ubicacion, IP, Placa, Placa_Homologada, Marca, Modelo, Serie, Sistema_Operativo,
    Verificado, Observaciones, Tipo_Equipo)
    VALUES 
    (p_Item, p_Cant, p_Ubicacion_Especifica, p_Ubicacion, p_IP, p_Placa, p_Placa_Homologada, p_Marca, p_Modelo, p_Serie,
    p_Sistema_Operativo, p_Verificado, p_Observaciones, p_Tipo_Equipo);
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.15.1 Procedimientos para la tabla de Telefonos
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoTelefonos 
    -- Parametros para la tabla Equipos
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100),
 IN p_Placa_Homologada VARCHAR(80), IN p_Placa_2014 VARCHAR(60),
-- Parametros adicionales para la tabla Telefonos
   IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_Ubicacion_Especifica VARCHAR(150), IN p_IP VARCHAR(15), IN p_Placa VARCHAR(50),
   IN p_Nombre_Responsable VARCHAR(100), IN p_Area_Dependiente VARCHAR(100), IN p_Estado VARCHAR(80), IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie de Telefonos ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Placa_Homologada, Placa_2014, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, p_Placa_Homologada, p_Placa_2014, 'COMPLETO');


    -- 3. Insertar la informacion detallada del telefono en la tabla Telefonos.
    INSERT INTO Telefonos (Item, Cant, Ubicacion_Especifica, Ubicacion, IP, Marca, Modelo, Tipo_Equipo, Serie, Placa_2014, Placa, Nombre_Responsable,
    Area_Dependiente, Estado, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_Ubicacion_Especifica, p_Ubicacion, p_IP, p_Marca, p_Modelo, p_Tipo_Equipo, p_Serie, p_Placa_2014,
    p_Placa, p_Nombre_Responsable, p_Area_Dependiente, p_Estado, p_Observaciones);
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.16.1 Procedimientos para la tabla de Tablets
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoTablets 
    -- Parametros para la tabla Equipos
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100), IN p_Placa_Homologada VARCHAR(80), 
 IN p_Placa_2014 VARCHAR(60),  
 -- Parametros adicionales para la tabla Tablets
   IN p_Item VARCHAR(5), IN p_Cant VARCHAR(5), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Nombre VARCHAR(15),  IN p_Placa VARCHAR(50), IN p_IP VARCHAR(15),
   IN p_Software VARCHAR(50), IN p_Imei VARCHAR(50), IN p_Ram VARCHAR(4), IN p_Disco_Duro VARCHAR(6), IN p_Tipo_Disco VARCHAR(10), IN p_Sistema_Operativo VARCHAR(50),
   IN p_Licencia_Windows VARCHAR(80), IN p_Nombre_Responsable VARCHAR(100), IN p_Office VARCHAR(30), IN p_Version VARCHAR(20), IN p_Antivirus VARCHAR(20),
   IN p_Ubicacion_General VARCHAR(150), IN p_Area_Dependiente VARCHAR(100), IN p_Estado VARCHAR(100), IN p_Verificado_Por_Activos VARCHAR(80),
   IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie de la Tablet ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Placa_Homologada, Placa_2014, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, p_Placa_Homologada, p_Placa_2014, 'COMPLETO');


    -- 3. Insertar la informacion detallada de la tablet en la tabla Tablets.
    INSERT INTO Tablets (Item, Cant, Ubicacion_Especifica, Nombre, Placa, Placa_Homologada, IP, Serie, Software, Marca, Modelo, Tipo_Equipo, Imei,
    Ram, Disco_Duro, Tipo_Disco, Sistema_Operativo, Licencia_Windows, Nombre_Responsable, Office, Version, Antivirus, Ubicacion_General, 
    Area_Dependiente, Estado, Verificado_Por_Activos, Observaciones)
    VALUES 
    (p_Item, p_Cant, p_Ubicacion_Especifica, p_Nombre, p_Placa, p_Placa_Homologada, p_IP, p_Serie, p_Software, p_Marca,
    p_Modelo, p_Tipo_Equipo, p_Imei, p_Ram, p_Disco_Duro, p_Tipo_Disco, p_Sistema_Operativo, p_Licencia_Windows,
    p_Nombre_Responsable, p_Office, p_Version, p_Antivirus, p_Ubicacion_General, p_Area_Dependiente, p_Estado,
    p_Verificado_Por_Activos, p_Observaciones);
END$$
DELIMITER ;

-- ☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆｡.  .｡☆*: .｡.  o(*￣▽￣*)ブ   ☆*: .｡. o(≧▽≦)o .｡.:*☆    \(￣︶￣*\))  .｡.:*☆

--  2.17.1 Procedimientos para la tabla de Lector de Codigos
DELIMITER $$
CREATE PROCEDURE SP_RegistroCompletoLectorCodigos 
    -- Parametros para la tabla Equipos
(IN p_Serie VARCHAR(50), IN p_Tipo_Equipo VARCHAR(50), IN p_Marca VARCHAR(50), IN p_Modelo VARCHAR(80), IN p_Ubicacion VARCHAR(100), IN p_Placa_Homologada VARCHAR(80),
 IN p_Placa_2014 VARCHAR(60),
-- Parametros adicionales para la tabla Lector_Codigos
  IN p_Item VARCHAR(5), IN p_Ubicacion_Especifica VARCHAR(150), IN p_Placa VARCHAR(50), IN p_Area_Dependiente VARCHAR(100), IN p_Estado VARCHAR(100),
  IN p_Verificado_Por_Activos VARCHAR(80), IN p_Nombre_Responsable VARCHAR(100), IN p_Acta_Entrega ENUM('SI','NO'), IN p_Traslado VARCHAR(50),
  IN p_Observaciones VARCHAR(500))
BEGIN

    -- 1. Validar que el numero de serie no exista ya en la tabla principal.
    IF EXISTS (SELECT 1 FROM Equipos WHERE Serie = p_Serie) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Error: Este numero de Serie de Lector de Codigos ya se encuentra registrado. .·´¯`(>n<)´¯`·. ';
    END IF;


    -- 2. Insertar el nuevo registro en la tabla Equipos con el estado 'COMPLETO'.
    INSERT INTO Equipos (Serie, Tipo_Equipo, Marca, Modelo, Ubicacion, Placa, Placa_Homologada, Placa_2014, Estado_Registro)
    VALUES 
    (p_Serie, p_Tipo_Equipo, p_Marca, p_Modelo, p_Ubicacion, p_Placa, p_Placa_Homologada, p_Placa_2014, 'COMPLETO');


    -- 3. Insertar la informacion detallada del Lector_Codigos en la tabla Lector_Codigos.
    INSERT INTO Lector_Codigos (Item, Ubicacion_Especifica, Ubicacion, Placa, Marca, Modelo, Tipo_Equipo, Serie, Area_Dependiente,
    Estado, Verificado_Por_Activos, Nombre_Responsable, Acta_Entrega, Traslado, Observaciones)
    VALUES 
    (p_Item, p_Ubicacion_Especifica, p_Ubicacion, p_Placa, p_Marca, p_Modelo, p_Tipo_Equipo, p_Serie, p_Area_Dependiente, p_Estado,
    p_Verificado_Por_Activos, p_Nombre_Responsable, p_Acta_Entrega, p_Traslado, p_Observaciones);
END$$
DELIMITER ;

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

--                                 3. Procedimiento Almacenado para Buscar un Equipo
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

--                                4. Procedimiento Almacenado para Registrar la Baja de un Equipo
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

--                              5. Procedimiento Almacenado para mover un Equipo a una nueva Ubicación y Actualizar Responsable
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

--                                                  6. Obtiene un Lista de Equipos Activos Ordenados
DELIMITER $$
CREATE PROCEDURE SP_EquiposActivos()
BEGIN
    SELECT E.*, U.Ubicacion_Especifica FROM Equipos E LEFT JOIN Ubicaciones U ON E.Ubicacion = U.Ubicacion
    WHERE E.Estado = 'ACTIVO' ORDER BY E.Serie;
END$$
DELIMITER ;

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

--                                           7. Obtener Lista de Equipos dados de Baja Ordenados por Fecha
DELIMITER $$
CREATE PROCEDURE SP_EquiposBaja()
BEGIN
    SELECT E.*, U.Ubicacion_Especifica FROM Equipos E LEFT JOIN Ubicaciones U ON E.Ubicacion = U.Ubicacion
    WHERE E.Estado = 'BAJA' ORDER BY E.Fecha_Baja DESC;
END$$
DELIMITER ;


-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

--                              8. Procedimiento para Exportar Datos Ordenados (Puede ser el mismo que Listar Activos o por Estado)
-- Un ejemplo para exportar Equipos Activos con solo campos esenciales:
DELIMITER $$
CREATE PROCEDURE SP_ExportarEquiposActivos()
BEGIN
    SELECT Serie, Tipo_Equipo, Modelo, Marca, Nombre_Equipo, Ubicacion, Responsable
    FROM Equipos WHERE Estado = 'ACTIVO' ORDER BY Serie;
END$$
DELIMITER ;

-- ★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆ *★,°*:.☆(￣▽￣)/$:*.°★* 。 (∩^o^)⊃━☆*

--                                             9. Búsqueda Avanzada con filtros múltiples (si el backend lo requiere)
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

--                                     10. Obtiene un detalle completo de un Equipo por Serie (incluye tabla específica según tipo)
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

