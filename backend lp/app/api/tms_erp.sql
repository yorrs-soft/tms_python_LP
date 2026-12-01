-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: tmserp
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `catalogo_estados_programacion`
--

DROP TABLE IF EXISTS `catalogo_estados_programacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `catalogo_estados_programacion` (
  `id_estados` int NOT NULL,
  `nombre` varchar(45) NOT NULL,
  PRIMARY KEY (`id_estados`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `catalogo_estados_programacion`
--

LOCK TABLES `catalogo_estados_programacion` WRITE;
/*!40000 ALTER TABLE `catalogo_estados_programacion` DISABLE KEYS */;
INSERT INTO `catalogo_estados_programacion` VALUES (1,'PROGRAMADO'),(2,'EN RUTA'),(3,'FINALIZADO'),(4,'CANCELADO');
/*!40000 ALTER TABLE `catalogo_estados_programacion` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `clientes`
--

DROP TABLE IF EXISTS `clientes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `clientes` (
  `ruc` varchar(15) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `razon_social` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `direccion` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `dias_credito` int NOT NULL,
  PRIMARY KEY (`ruc`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `clientes`
--

LOCK TABLES `clientes` WRITE;
/*!40000 ALTER TABLE `clientes` DISABLE KEYS */;
INSERT INTO `clientes` VALUES ('20500985322','QUIMPAC SAC','AV. NESTOR GAMBETTA 8583',15);
/*!40000 ALTER TABLE `clientes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `conductores`
--

DROP TABLE IF EXISTS `conductores`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `conductores` (
  `dni_conductor` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `tipo_documento` varchar(2) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `nombres` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `apellidos` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `licencia` varchar(15) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `categoria_licencia` varchar(15) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `vcto_licencia` date NOT NULL,
  `estado_disponibilidad` varchar(45) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  PRIMARY KEY (`dni_conductor`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `conductores`
--

LOCK TABLES `conductores` WRITE;
/*!40000 ALTER TABLE `conductores` DISABLE KEYS */;
INSERT INTO `conductores` VALUES ('41462120','01','HILARIO','ESTRELLA PEREZ','Q41462120','AIIIC','2020-09-01','DISPONIBLE'),('42555475','01','JAVIER','MONTIVEROS SANTOS','Q42555475','AIIIC','2020-09-01','DISPONIBLE'),('80140753','01','JAVIER','SANTAMARIA ESPIRITU','M80140753','AIIIC','2020-09-01','DISPONIBLE');
/*!40000 ALTER TABLE `conductores` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `facturas`
--

DROP TABLE IF EXISTS `facturas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `facturas` (
  `id_factura` int NOT NULL AUTO_INCREMENT,
  `fecha_emision` date NOT NULL,
  `fecha_vcto` date NOT NULL,
  `numero_factura` varchar(15) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `ruc` varchar(11) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `monto_total` decimal(10,2) NOT NULL,
  `detraccion` varchar(2) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL DEFAULT 'NO',
  `id_usuario` int NOT NULL,
  `fecha_registro` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`id_factura`),
  UNIQUE KEY `numero_factura_UNIQUE` (`numero_factura`),
  KEY `fk_facturas_usuarios_idx` (`id_usuario`),
  KEY `fk_facturas_ruc` (`ruc`),
  CONSTRAINT `fk_facturas_ruc` FOREIGN KEY (`ruc`) REFERENCES `clientes` (`ruc`),
  CONSTRAINT `fk_facturas_usuarios` FOREIGN KEY (`id_usuario`) REFERENCES `usuarios` (`id_usuario`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `facturas`
--

LOCK TABLES `facturas` WRITE;
/*!40000 ALTER TABLE `facturas` DISABLE KEYS */;
/*!40000 ALTER TABLE `facturas` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `facturas_programacion`
--

DROP TABLE IF EXISTS `facturas_programacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `facturas_programacion` (
  `id_factura` int NOT NULL,
  `codigo_viaje` int NOT NULL,
  `importe` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id_factura`,`codigo_viaje`),
  KEY `fk_programacion_idx` (`codigo_viaje`),
  CONSTRAINT `fk_facturas` FOREIGN KEY (`id_factura`) REFERENCES `facturas` (`id_factura`) ON UPDATE CASCADE,
  CONSTRAINT `fk_programacion` FOREIGN KEY (`codigo_viaje`) REFERENCES `programacion_unidades` (`codigo_viaje`) ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `facturas_programacion`
--

LOCK TABLES `facturas_programacion` WRITE;
/*!40000 ALTER TABLE `facturas_programacion` DISABLE KEYS */;
/*!40000 ALTER TABLE `facturas_programacion` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `finanzas`
--

DROP TABLE IF EXISTS `finanzas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `finanzas` (
  `id_finanzas` int NOT NULL AUTO_INCREMENT,
  `id_factura` int NOT NULL,
  `fecha_abono` date NOT NULL,
  `monto_cobrado` decimal(10,2) NOT NULL,
  `estado_cobro` enum('COBRADO','PARCIAL','PENDIENTE') CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `id_usuario` int NOT NULL,
  `fecha_registro` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_finanzas`),
  KEY `fk_finanzas_facturas_idx` (`id_factura`),
  KEY `fk_finanzas_usuario_idx` (`id_usuario`),
  CONSTRAINT `fk_finanzas_facturas` FOREIGN KEY (`id_factura`) REFERENCES `facturas` (`id_factura`) ON UPDATE CASCADE,
  CONSTRAINT `fk_finanzas_usuario` FOREIGN KEY (`id_usuario`) REFERENCES `usuarios` (`id_usuario`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `finanzas`
--

LOCK TABLES `finanzas` WRITE;
/*!40000 ALTER TABLE `finanzas` DISABLE KEYS */;
/*!40000 ALTER TABLE `finanzas` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `guias`
--

DROP TABLE IF EXISTS `guias`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `guias` (
  `id_guia` int NOT NULL AUTO_INCREMENT,
  `codigo_viaje` int NOT NULL,
  `tipo_guia` enum('09','31') CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `serie` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `correlativa` varchar(15) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `ruta_imagen` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci DEFAULT NULL,
  `recibida` varchar(2) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL DEFAULT 'NO',
  `fecha_recibida` datetime NOT NULL,
  `usuario` int NOT NULL,
  PRIMARY KEY (`id_guia`),
  KEY `fk_id_programacion_idx` (`codigo_viaje`),
  KEY `fk_usuario_guia_idx` (`usuario`),
  CONSTRAINT `fk_id_programacion` FOREIGN KEY (`codigo_viaje`) REFERENCES `programacion_unidades` (`codigo_viaje`) ON UPDATE CASCADE,
  CONSTRAINT `fk_usuario_guia` FOREIGN KEY (`usuario`) REFERENCES `usuarios` (`id_usuario`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `guias`
--

LOCK TABLES `guias` WRITE;
/*!40000 ALTER TABLE `guias` DISABLE KEYS */;
/*!40000 ALTER TABLE `guias` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `historial_programacion`
--

DROP TABLE IF EXISTS `historial_programacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `historial_programacion` (
  `id_historial` int NOT NULL AUTO_INCREMENT,
  `codigo_viaje` int NOT NULL,
  `estado` varchar(45) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `incidencias` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `fecha_hora` datetime NOT NULL,
  `id_usuario` int NOT NULL,
  PRIMARY KEY (`id_historial`),
  KEY `fk_id_programacion_idx` (`codigo_viaje`),
  KEY `fk_usuario_historial_idx` (`id_usuario`),
  CONSTRAINT `fk_historial_id_prog` FOREIGN KEY (`codigo_viaje`) REFERENCES `programacion_unidades` (`codigo_viaje`),
  CONSTRAINT `fk_usuario_historial` FOREIGN KEY (`id_usuario`) REFERENCES `usuarios` (`id_usuario`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `historial_programacion`
--

LOCK TABLES `historial_programacion` WRITE;
/*!40000 ALTER TABLE `historial_programacion` DISABLE KEYS */;
INSERT INTO `historial_programacion` VALUES (1,4,'2','PARO','2026-11-01 00:00:00',43665349);
/*!40000 ALTER TABLE `historial_programacion` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `programacion_unidades`
--

DROP TABLE IF EXISTS `programacion_unidades`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `programacion_unidades` (
  `codigo_viaje` int NOT NULL AUTO_INCREMENT,
  `ruc` varchar(11) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `fecha_programacion` date NOT NULL,
  `tracto` varchar(15) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `acoplado` varchar(15) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `id_conductor` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `origen` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `destino` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `detalle` varchar(155) COLLATE utf8mb4_general_ci NOT NULL,
  `monto_flete` decimal(10,2) NOT NULL,
  `estado_programacion` int NOT NULL DEFAULT '1',
  `cantidad_incidencias` int DEFAULT '0',
  `fecha_registro` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `id_usuario` int NOT NULL,
  PRIMARY KEY (`codigo_viaje`),
  KEY `fk_placa_idx` (`tracto`,`acoplado`),
  KEY `fk_placa_acoplado_idx` (`acoplado`) /*!80000 INVISIBLE */,
  KEY `fk_prog_usuarios_idx` (`id_usuario`),
  KEY `fk_ruc` (`ruc`),
  KEY `fk_id_conductor_idx` (`id_conductor`),
  CONSTRAINT `fk_dni_conductor` FOREIGN KEY (`id_conductor`) REFERENCES `conductores` (`dni_conductor`),
  CONSTRAINT `fk_placa_acoplado` FOREIGN KEY (`acoplado`) REFERENCES `unidades` (`placa`) ON UPDATE CASCADE,
  CONSTRAINT `fk_placa_tracto` FOREIGN KEY (`tracto`) REFERENCES `unidades` (`placa`) ON UPDATE CASCADE,
  CONSTRAINT `fk_prog_usuarios` FOREIGN KEY (`id_usuario`) REFERENCES `usuarios` (`id_usuario`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_ruc` FOREIGN KEY (`ruc`) REFERENCES `clientes` (`ruc`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `programacion_unidades`
--

LOCK TABLES `programacion_unidades` WRITE;
/*!40000 ALTER TABLE `programacion_unidades` DISABLE KEYS */;
INSERT INTO `programacion_unidades` VALUES (4,'20500985322','2026-11-15','AXP739','ALP973','80140753','LIMA','AREQUIPA','SODA CAUSTICA',10500.00,1,0,'2026-11-29 22:17:32',43665349),(5,'20500985322','2026-11-15','AXP739','ALP973','80140753','LIMA','AREQUIPA','SODA CAUSTICA',10500.00,1,0,'2026-11-29 22:17:54',43665349),(6,'20500985322','2026-11-30','AXP739','ALP973','42555475','LIMA','PUCALLPA','cacao',8500.00,2,0,'2026-11-30 16:31:11',43665349);
/*!40000 ALTER TABLE `programacion_unidades` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `unidades`
--

DROP TABLE IF EXISTS `unidades`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `unidades` (
  `placa` varchar(15) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `tipo` varchar(25) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `capacidad_carga` int NOT NULL,
  `configuracion_vehicular` varchar(15) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `certificado_vehicular` varchar(25) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `fecha_soat` date DEFAULT NULL,
  `fecha_revision_tecnica` date DEFAULT NULL,
  PRIMARY KEY (`placa`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `unidades`
--

LOCK TABLES `unidades` WRITE;
/*!40000 ALTER TABLE `unidades` DISABLE KEYS */;
INSERT INTO `unidades` VALUES ('A9R945','CAMION',30,'T3','M1567','2026-11-01','2026-11-01'),('ABK976','PLATAFORMA',30,'T4','M1568','2026-11-01','2026-11-01'),('ACN975','PLATAFORMA',30,'T1','M1569','2026-11-01','2026-11-01'),('ACN994','PLATAFORMA',30,'T2','M1570','2026-11-01','2026-11-01'),('ACQ992','PLATAFORMA',30,'T3','M1571','2026-11-01','2026-11-01'),('ACR972','PLATAFORMA',30,'T4','M1572','2026-11-01','2026-11-01'),('ADK990','PLATAFORMA',30,'T1','M1573','2026-11-01','2026-11-01'),('ADM982','PLATAFORMA',30,'T2','M1574','2026-11-01','2026-11-01'),('ADQ01','CAMION',30,'T3','M1575','2026-11-01','2026-11-01'),('AFC972','CAMA BAJA',30,'T4','M1576','2026-11-01','2026-11-01'),('AHF987','PLATAFORMA',30,'T1','M1577','2026-11-01','2026-11-01'),('AHF988','PLATAFORMA',30,'T2','M1578','2026-11-01','2026-11-01'),('AHJ971','PLATAFORMA',30,'T3','M1579','2026-11-01','2026-11-01'),('AHS976','PLATAFORMA',30,'T4','M1580','2026-11-01','2026-11-01'),('AHT973','PLATAFORMA',30,'T1','M1581','2026-11-01','2026-11-01'),('AJO707','TRACTO',30,'T2','M1582','2026-11-01','2026-11-01'),('AJP980','PLATAFORMA',30,'T3','M1583','2026-11-01','2026-11-01'),('AJP981','PLATAFORMA',30,'T4','M1584','2026-11-01','2026-11-01'),('AKR998','FURGON',30,'T1','M1585','2026-11-01','2026-11-01'),('AKS994','PLATAFORMA',30,'T2','M1586','2026-11-01','2026-11-01'),('AKX994','CISTERNA',30,'T3','M1587','2026-11-01','2026-11-01'),('AKZ984','PLATAFORMA',30,'T4','M1588','2026-11-01','2026-11-01'),('ALE984','CAMA BAJA',30,'T1','M1589','2026-11-01','2026-11-01'),('ALP973','PLATAFORMA',30,'T2','M1590','2026-11-01','2026-11-01'),('ALP974','PLATAFORMA',30,'T3','M1591','2026-11-01','2026-11-01'),('ALP999','PLATAFORMA',30,'T4','M1592','2026-11-01','2026-11-01'),('ALX988','PLATAFORMA',30,'T1','M1593','2026-11-01','2026-11-01'),('ALX989','PLATAFORMA',30,'T2','M1594','2026-11-01','2026-11-01'),('AMH971','PLATAFORMA',30,'T3','M1595','2026-11-01','2026-11-01'),('AMH975','PLATAFORMA',30,'T4','M1596','2026-11-01','2026-11-01'),('AML915','CAMION',30,'T1','M1597','2026-11-01','2026-11-01'),('AMO998','CAMACUNA',30,'T2','M1598','2026-11-01','2026-11-01'),('APG924','TRACTO',30,'T3','M1599','2026-11-01','2026-11-01'),('APX975','PLATAFORMA',30,'T4','M1600','2026-11-01','2026-11-01'),('ARL770','CAMIONETA',30,'T1','M1601','2026-11-01','2026-11-01'),('ARM718','CAMIONETA',30,'T2','M1602','2026-11-01','2026-11-01'),('ART700','CAMIONETA',30,'T3','M1603','2026-11-01','2026-11-01'),('ARX741','TRACTO',30,'T4','M1604','2026-11-01','2026-11-01'),('ARZ992','PLATAFORMA',30,'T1','M1605','2026-11-01','2026-11-01'),('ASB994','PLATAFORMA',30,'T2','M1606','2026-11-01','2026-11-01'),('ASO904','TRACTO',30,'T3','M1607','2026-11-01','2026-11-01'),('ATB805','TRACTO',30,'T4','M1608','2026-11-01','2026-11-01'),('ATQ983','FURGON',30,'T1','M1609','2026-11-01','2026-11-01'),('ATU974','FURGON',30,'T2','M1610','2026-11-01','2026-11-01'),('ATY970','PLATAFORMA',30,'T3','M1611','2026-11-01','2026-11-01'),('AUD701','TRACTO',30,'T4','M1612','2026-11-01','2026-11-01'),('AUF727','TRACTO',30,'T1','M1613','2026-11-01','2026-11-01'),('AUG759','TRACTO',30,'T2','M1614','2026-11-01','2026-11-01'),('AUG852','TRACTO',30,'T3','M1615','2026-11-01','2026-11-01'),('AUG979','FURGON',30,'T4','M1616','2026-11-01','2026-11-01'),('AUQ994','PLATAFORMA',30,'T1','M1617','2026-11-01','2026-11-01'),('AUY983','PLATAFORMA',30,'T2','M1618','2026-11-01','2026-11-01'),('AVA988','PLATAFORMA',30,'T3','M1619','2026-11-01','2026-11-01'),('AVN867','TRACTO',30,'T4','M1620','2026-11-01','2026-11-01'),('AVP762','TRACTO',30,'T1','M1621','2026-11-01','2026-11-01'),('AVU94','PLATAFORMA',30,'T2','M1622','2026-11-01','2026-11-01'),('AVY983','FURGON',30,'T3','M1623','2026-11-01','2026-11-01'),('AVZ975','PLATAFORMA',30,'T4','M1624','2026-11-01','2026-11-01'),('AVZ991','FURGON',30,'T1','M1625','2026-11-01','2026-11-01'),('AWA982','PLATAFORMA',30,'T2','M1626','2026-11-01','2026-11-01'),('AWR981','PLATAFORMA',30,'T3','M1627','2026-11-01','2026-11-01'),('AWS999','PLATAFORMA',30,'T4','M1628','2026-11-01','2026-11-01'),('AXI861','TRACTO',30,'T1','M1629','2026-11-01','2026-11-01'),('AXI897','TRACTO',30,'T2','M1630','2026-11-01','2026-11-01'),('AXI948','TRACTO',30,'T3','M1631','2026-11-01','2026-11-01'),('AXJ729','TRACTO',30,'T4','M1632','2026-11-01','2026-11-01'),('AXP739','TRACTO',30,'T1','M1633','2026-12-30','2026-12-01'),('B4U983','PLATAFORMA',30,'T2','M1634','2026-11-01','2026-11-01'),('BAD992','FURGON',30,'T3','M1635','2026-11-01','2026-11-01'),('BAW899','TRACTO',30,'T4','M1636','2026-11-01','2026-11-01'),('BAW905','TRACTO',30,'T1','M1637','2026-11-01','2026-11-01'),('BBE814','TRACTO',30,'T2','M1638','2026-11-01','2026-11-01'),('BBE869','TRACTO',30,'T3','M1639','2026-11-01','2026-11-01'),('BBO998','FURGON',30,'T4','M1640','2026-11-01','2026-11-01'),('BBP989','FURGON',30,'T1','M1641','2026-11-01','2026-11-01'),('BES772','FURGON/PORTER',30,'T2','M1642','2026-11-01','2026-11-01'),('BET860','FURGON/PORTER',30,'T3','M1643','2026-11-01','2026-11-01'),('BFF983','PLATAFORMA',30,'T4','M1644','2026-11-01','2026-11-01'),('BFN929','TRACTO',30,'T1','M1645','2026-11-01','2026-11-01'),('BFY987','FURGON',30,'T2','M1646','2026-11-01','2026-11-01'),('BHU949','TRACTO',30,'T3','M1647','2026-11-01','2026-11-01'),('BJO976','CAMABAJA',30,'T4','M1648','2026-11-01','2026-11-01'),('BJQ971','PLATAFORMA',30,'T1','M1649','2026-11-01','2026-11-01'),('BJY787','TRACTO',30,'T2','M1650','2026-11-01','2026-11-01'),('BJY791','TRACTO',30,'T3','M1651','2026-11-01','2026-11-01'),('BJY885','TRACTO',30,'T4','M1652','2026-11-01','2026-11-01'),('BJY889','TRACTO',30,'T1','M1653','2026-11-01','2026-11-01'),('BJY917','TRACTO',30,'T2','M1654','2026-11-01','2026-11-01'),('BJZ875','TRACTO',30,'T3','M1655','2026-11-01','2026-11-01'),('BKI882','TRACTO',30,'T4','M1656','2026-11-01','2026-11-01'),('BKP86','PLATAFORMA',30,'T2','M1658','2026-11-01','2026-11-01'),('BKP994','PLATAFORMA',30,'T1','M1657','2026-11-01','2026-11-01'),('BKU994','PLATAFORMA',30,'T3','M1659','2026-11-01','2026-11-01'),('BKV972','PLATAFORMA',30,'T4','M1660','2026-11-01','2026-11-01'),('BKY978','PLATAFORMA',30,'T1','M1661','2026-11-01','2026-11-01'),('BLO985','PLATAFORMA',30,'T2','M1662','2026-11-01','2026-11-01'),('BLT996','PLATAFORMA',30,'T3','M1663','2026-11-01','2026-11-01'),('BMJ971','FURGON',30,'T4','M1664','2026-11-01','2026-11-01'),('BMK972','FURGON',30,'T1','M1665','2026-11-01','2026-11-01'),('BMO988','PLATAFORMA',30,'T2','M1666','2026-11-01','2026-11-01'),('BMT721','TRACTO',30,'T3','M1667','2026-11-01','2026-11-01'),('BMT741','TRACTO',30,'T4','M1668','2026-11-01','2026-11-01'),('BMT939','TRACTO',30,'T1','M1669','2026-11-01','2026-11-01'),('BNE820','TRACTO',30,'T2','M1670','2026-11-01','2026-11-01'),('BNM778','TRACTO',30,'T3','M1671','2026-11-01','2026-11-01'),('BNO853','TRACTO',30,'T4','M1672','2026-11-01','2026-11-01'),('BNO925','TRACTO',30,'T1','M1673','2026-11-01','2026-11-01'),('BNQ972','FURGON',30,'T2','M1674','2026-11-01','2026-11-01'),('BNR972','FURGON',30,'T3','M1675','2026-11-01','2026-11-01'),('BNS989','PLATAFORMA',30,'T4','M1676','2026-11-01','2026-11-01'),('BNW881','FURGON/PORTER',30,'T1','M1677','2026-11-01','2026-11-01'),('BNX754','FURGON/PORTER',30,'T2','M1678','2026-11-01','2026-11-01'),('BPA843','FURGON/PORTER',30,'T3','M1679','2026-11-01','2026-11-01'),('BPQ784','TRACTO',30,'T4','M1680','2026-11-01','2026-11-01'),('BPX977','PLATAFORMA',30,'T1','M1681','2026-11-01','2026-11-01'),('BRV804','CAMION',30,'T2','M1682','2026-11-01','2026-11-01'),('BSU984','PLATAFORMA',30,'T3','M1683','2026-11-01','2026-11-01'),('BTE970','FURGON',30,'T4','M1684','2026-11-01','2026-11-01'),('BTE977','FURGON',30,'T1','M1685','2026-11-01','2026-11-01'),('BTF992','FURGON',30,'T2','M1686','2026-11-01','2026-11-01'),('BTW979','PLATAFORMA',30,'T3','M1687','2026-11-01','2026-11-01'),('BTY997','FURGON',30,'T4','M1688','2026-11-01','2026-11-01'),('BWS940','TRACTO',30,'T1','M1689','2026-11-01','2026-11-01'),('BWV979','PLATAFORMA',30,'T2','M1690','2026-11-01','2026-11-01'),('BWW902','CAMION',30,'T3','M1691','2026-11-01','2026-11-01'),('BWW984','PLATAFORMA',30,'T4','M1692','2026-11-01','2026-11-01'),('BXO852','FURGON/PORTER',30,'T1','M1693','2026-11-01','2026-11-01'),('BXP992','FURGON',30,'T2','M1694','2026-11-01','2026-11-01'),('BXQ709','TRACTO',30,'T3','M1695','2026-11-01','2026-11-01'),('BXQ776','TRACTO',30,'T4','M1696','2026-11-01','2026-11-01'),('BXQ983','FURGON',30,'T1','M1697','2026-11-01','2026-11-01'),('BXW742','TRACTO',30,'T2','M1698','2026-11-01','2026-11-01'),('BXW749','TRACTO',30,'T3','M1699','2026-11-01','2026-11-01'),('BXW781','TRACTO',30,'T4','M1700','2026-11-01','2026-11-01'),('BYI879','TRACTO',30,'T1','M1701','2026-11-01','2026-11-01'),('BYO977','FURGON',30,'T2','M1702','2026-11-01','2026-11-01'),('BYU937','TRACTO',30,'T3','M1703','2026-11-01','2026-11-01'),('BYU938','TRACTO',30,'T4','M1704','2026-11-01','2026-11-01'),('BYV745','TRACTO',30,'T1','M1705','2026-11-01','2026-11-01'),('BYX790','TRACTO',30,'T2','M1706','2026-11-01','2026-11-01'),('BYY868','CAMION',30,'T3','M1707','2026-11-01','2026-11-01'),('BZX757','CAMION',30,'T4','M1708','2026-11-01','2026-11-01'),('C4M914','TRACTO',30,'T1','M1709','2026-11-01','2026-11-01'),('C4P771','TRACTO',30,'T2','M1710','2026-11-01','2026-11-01'),('C4P971','TRACTO',30,'T3','M1711','2026-11-01','2026-11-01'),('C5C985','CAMACUNA',30,'T4','M1712','2026-11-01','2026-11-01'),('C5P994','CAMA BAJA',30,'T1','M1713','2026-11-01','2026-11-01'),('C5Q981','PLATAFORMA',30,'T2','M1714','2026-11-01','2026-11-01'),('C5Y729','TRACTO',30,'T3','M1715','2026-11-01','2026-11-01'),('C6S979','PLATAFORMA',30,'T4','M1716','2026-11-01','2026-11-01'),('CAU875','TRACTO',30,'T1','M1717','2026-11-01','2026-11-01'),('CBM988','FURGON',30,'T2','M1718','2026-11-01','2026-11-01'),('CBQ993','FURGON',30,'T3','M1719','2026-11-01','2026-11-01'),('CBQ999','FURGON',30,'T4','M1720','2026-11-01','2026-11-01'),('CBX988','FURGON',30,'T1','M1721','2026-11-01','2026-11-01'),('CBY986','FURGON',30,'T2','M1722','2026-11-01','2026-11-01'),('CCJ906','TRACTO',30,'T3','M1723','2026-11-01','2026-11-01'),('CDI896','FURGON/PORTER',30,'T4','M1724','2026-11-01','2026-11-01'),('CDJ808','FURGON/PORTER',30,'T1','M1725','2026-11-01','2026-11-01'),('CDK824','FURGON/PORTER',30,'T2','M1726','2026-11-01','2026-11-01'),('CDU883','TRACTO',30,'T3','M1727','2026-11-01','2026-11-01'),('CHW881','TRACTO',30,'T4','M1728','2026-11-01','2026-11-01'),('CJB843','TRACTO',30,'T1','M1729','2026-11-01','2026-11-01'),('CJC000','TRACTO',30,'T2','M1730','2026-11-01','2026-11-01'),('CKW763','CAMIONETA',30,'T3','M1731','2026-11-01','2026-11-01'),('CLG917','TRACTO',30,'T4','M1732','2026-11-01','2026-11-01'),('CLH895','TRACTO',30,'T1','M1733','2026-11-01','2026-11-01'),('CLH932','TRACTO',30,'T2','M1734','2026-11-01','2026-11-01'),('CLI787','TRACTO',30,'T3','M1735','2026-11-01','2026-11-01'),('CLI865','TRACTO',30,'T4','M1736','2026-11-01','2026-11-01'),('CMQ871','TRACTO',30,'T1','M1737','2026-11-01','2026-11-01'),('CMR851','TRACTO',30,'T2','M1738','2026-11-01','2026-11-01'),('CMU801','TRACTO',30,'T3','M1739','2026-11-01','2026-11-01'),('CMY816','TRACTO',30,'T4','M1740','2026-11-01','2026-11-01'),('CNG835','TRACTO',30,'T1','M1741','2026-11-01','2026-11-01'),('CPI896','TRACTO',30,'T2','M1742','2026-11-01','2026-11-01'),('CPJ893','TRACTO',30,'T3','M1743','2026-11-01','2026-11-01'),('CPK709','TRACTO',30,'T4','M1744','2026-11-01','2026-11-01'),('CPK848','TRACTO',30,'T1','M1745','2026-11-01','2026-11-01'),('D2G974','CAMA BAJA',30,'T2','M1746','2026-11-01','2026-11-01'),('D3I992','PLATAFORMA',30,'T3','M1747','2026-11-01','2026-11-01'),('D4C978','FURGON',30,'T4','M1748','2026-11-01','2026-11-01'),('D4C980','PLATAFORMA',30,'T1','M1749','2026-11-01','2026-11-01'),('D6G852','CAMION',30,'T2','M1750','2026-11-01','2026-11-01'),('D7J935','TRACTO',30,'T3','M1751','2026-11-01','2026-11-01'),('F1D992','CISTERNA',30,'T4','M1752','2026-11-01','2026-11-01'),('F1G987','PLATAFORMA',30,'T1','M1753','2026-11-01','2026-11-01'),('F1G989','PLATAFORMA',30,'T2','M1754','2026-11-01','2026-11-01'),('F3O981','PLATAFORMA',30,'T3','M1755','2026-11-01','2026-11-01'),('F3O999','PLATAFORMA',30,'T4','M1756','2026-11-01','2026-11-01'),('F5D989','PLATAFORMA',30,'T1','M1757','2026-11-01','2026-11-01'),('F5D992','PLATAFORMA',30,'T2','M1758','2026-11-01','2026-11-01'),('F5Z988','FURGON',30,'T3','M1759','2026-11-01','2026-11-01'),('F7O980','PLATAFORMA',30,'T4','M1760','2026-11-01','2026-11-01'),('F9C998','PLATAFORMA',30,'T1','M1761','2026-11-01','2026-11-01'),('F9I989','PLATAFORMA',30,'T2','M1762','2026-11-01','2026-11-01'),('F9K742','FURGON/PORTER',30,'T3','M1763','2026-11-01','2026-11-01'),('H2F816','FURGON',30,'T4','M1764','2026-11-01','2026-11-01'),('M4S752','FURGON',30,'T1','M1765','2026-11-01','2026-11-01'),('T0Y888','CAMION',30,'T3','M1767','2026-11-01','2026-11-01'),('T8P810','TRACTO',30,'T4','M1768','2026-11-01','2026-11-01'),('T8P910','TRACTO',30,'T1','M1769','2026-11-01','2026-11-01'),('T8P913','TRACTO',30,'T2','M1770','2026-11-01','2026-11-01'),('T8P925','TRACTO',30,'T3','M1771','2026-11-01','2026-11-01'),('T8P932','TRACTO',30,'T4','M1772','2026-11-01','2026-11-01'),('TAX816','FURGON/PORTER',30,'T1','M1773','2026-11-01','2026-11-01'),('TCG800','TRACTO',30,'T2','M1774','2026-11-01','2026-11-01'),('TOY888','CAMION',30,'T3','M1775','2026-11-01','2026-11-01'),('VET996','PLATAFORMA',30,'T4','M1776','2026-11-01','2026-11-01'),('W2C983','FURGON',30,'T1','M1777','2026-11-01','2026-11-01'),('W3E34','CAMION',30,'T2','M1778','2026-11-01','2026-11-01'),('W6X803','CISTERNA',30,'T3','M1779','2026-11-01','2026-11-01');
/*!40000 ALTER TABLE `unidades` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuarios`
--

DROP TABLE IF EXISTS `usuarios`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuarios` (
  `id_usuario` int NOT NULL,
  `username` varchar(45) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `password` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `nombre_completo` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `rol` varchar(55) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `estado` int NOT NULL,
  PRIMARY KEY (`id_usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `usuarios`
--

LOCK TABLES `usuarios` WRITE;
/*!40000 ALTER TABLE `usuarios` DISABLE KEYS */;
INSERT INTO `usuarios` VALUES (43665349,'YRIVERA','1234','YORRS RIVERA HERNANDEZ','ADMINISTRADOR',0);
/*!40000 ALTER TABLE `usuarios` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-30 13:15:43
