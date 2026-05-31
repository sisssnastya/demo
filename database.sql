-- MySQL dump 10.13  Distrib 8.0.40, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: demo_shoes_22052026
-- ------------------------------------------------------
-- Server version	8.0.30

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
-- Table structure for table `delievery_add`
--

DROP TABLE IF EXISTS `delievery_add`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `delievery_add` (
  `id_delievery_add` int NOT NULL AUTO_INCREMENT,
  `index_delievery_add` varchar(6) NOT NULL,
  `delievery_add_name` varchar(255) NOT NULL,
  PRIMARY KEY (`id_delievery_add`),
  UNIQUE KEY `index_delievery_add` (`index_delievery_add`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `delievery_add`
--

LOCK TABLES `delievery_add` WRITE;
/*!40000 ALTER TABLE `delievery_add` DISABLE KEYS */;
INSERT INTO `delievery_add` VALUES (1,'420151','г. Лесной, ул. Вишневая, 32');
/*!40000 ALTER TABLE `delievery_add` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `manufac`
--

DROP TABLE IF EXISTS `manufac`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `manufac` (
  `id_manuc` int NOT NULL AUTO_INCREMENT,
  `manuc_name` varchar(255) NOT NULL,
  PRIMARY KEY (`id_manuc`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `manufac`
--

LOCK TABLES `manufac` WRITE;
/*!40000 ALTER TABLE `manufac` DISABLE KEYS */;
INSERT INTO `manufac` VALUES (1,'Kari'),(2,'Marco Tozzi');
/*!40000 ALTER TABLE `manufac` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `order_items`
--

DROP TABLE IF EXISTS `order_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `order_items` (
  `id_order_items` int NOT NULL AUTO_INCREMENT,
  `id_order` int DEFAULT NULL,
  `id_pr` int DEFAULT NULL,
  `total_count` int NOT NULL,
  `total_price` decimal(18,2) DEFAULT NULL,
  PRIMARY KEY (`id_order_items`),
  KEY `id_order` (`id_order`),
  KEY `id_pr` (`id_pr`),
  CONSTRAINT `order_items_ibfk_1` FOREIGN KEY (`id_order`) REFERENCES `orders` (`id_order`),
  CONSTRAINT `order_items_ibfk_2` FOREIGN KEY (`id_pr`) REFERENCES `products` (`id_pr`)
) ENGINE=InnoDB AUTO_INCREMENT=27 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `order_items`
--

LOCK TABLES `order_items` WRITE;
/*!40000 ALTER TABLE `order_items` DISABLE KEYS */;
INSERT INTO `order_items` VALUES (1,1,1,1,4990.00),(11,3,3,1,100.00),(12,3,1,1,4990.00),(13,3,1,1,4990.00),(14,3,1,1,4990.00),(15,3,1,1,4990.00),(16,3,1,1,4990.00),(17,3,1,1,4990.00),(18,3,1,1,4990.00),(19,2,1,2,9980.00),(20,4,1,1,4990.00),(26,8,1,1,4990.00);
/*!40000 ALTER TABLE `order_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `orders`
--

DROP TABLE IF EXISTS `orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders` (
  `id_order` int NOT NULL AUTO_INCREMENT,
  `order_articl` varchar(100) NOT NULL,
  `oder_date` date NOT NULL,
  `order_date_come` date NOT NULL,
  `id_delievery_add` int DEFAULT NULL,
  `id_user` int DEFAULT NULL,
  `code_to_give` varchar(3) NOT NULL,
  `id_status_order` int DEFAULT NULL,
  PRIMARY KEY (`id_order`),
  UNIQUE KEY `order_articl` (`order_articl`),
  UNIQUE KEY `code_to_give` (`code_to_give`),
  KEY `id_delievery_add` (`id_delievery_add`),
  KEY `id_user` (`id_user`),
  KEY `id_status_order` (`id_status_order`),
  CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`id_delievery_add`) REFERENCES `delievery_add` (`id_delievery_add`),
  CONSTRAINT `orders_ibfk_2` FOREIGN KEY (`id_user`) REFERENCES `users` (`id_user`),
  CONSTRAINT `orders_ibfk_3` FOREIGN KEY (`id_status_order`) REFERENCES `status_order` (`id_status_order`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `orders`
--

LOCK TABLES `orders` WRITE;
/*!40000 ALTER TABLE `orders` DISABLE KEYS */;
INSERT INTO `orders` VALUES (1,'ORDER1','2026-05-24','2026-05-24',1,1,'111',2),(2,'ORD6299','2026-05-25','2026-05-28',1,NULL,'278',1),(3,'ORD9546','2026-05-26','2026-05-29',1,5,'608',1),(4,'ORD1373','2026-05-27','2026-05-30',1,5,'778',1),(5,'ORD5191','2026-05-27','2026-05-30',1,4,'503',1),(6,'ORD4640','2026-05-27','2026-05-30',1,4,'611',2),(7,'ORD6458','2026-05-27','2026-05-30',1,4,'700',2),(8,'ORD6107','2026-05-27','2026-05-30',1,5,'552',1);
/*!40000 ALTER TABLE `orders` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pr_category`
--

DROP TABLE IF EXISTS `pr_category`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `pr_category` (
  `id_pr_category` int NOT NULL AUTO_INCREMENT,
  `name_pr_category` varchar(255) NOT NULL,
  PRIMARY KEY (`id_pr_category`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pr_category`
--

LOCK TABLES `pr_category` WRITE;
/*!40000 ALTER TABLE `pr_category` DISABLE KEYS */;
INSERT INTO `pr_category` VALUES (1,'Женская обувь'),(2,'Мужская обувь');
/*!40000 ALTER TABLE `pr_category` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `products`
--

DROP TABLE IF EXISTS `products`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `products` (
  `id_pr` int NOT NULL AUTO_INCREMENT,
  `articl_pr` varchar(100) NOT NULL,
  `pr_name` varchar(255) NOT NULL,
  `count_name` varchar(255) NOT NULL DEFAULT 'шт.',
  `pr_price` decimal(18,2) NOT NULL,
  `id_supplier` int DEFAULT NULL,
  `id_manuc` int DEFAULT NULL,
  `id_pr_category` int DEFAULT NULL,
  `discount` int DEFAULT '0',
  `count_on_sklad` int NOT NULL,
  `pr_desciption` longtext NOT NULL,
  `photo_name` varchar(255) NOT NULL,
  PRIMARY KEY (`id_pr`),
  KEY `id_supplier` (`id_supplier`),
  KEY `id_manuc` (`id_manuc`),
  KEY `id_pr_category` (`id_pr_category`),
  CONSTRAINT `products_ibfk_1` FOREIGN KEY (`id_supplier`) REFERENCES `suppliers` (`id_supplier`),
  CONSTRAINT `products_ibfk_2` FOREIGN KEY (`id_manuc`) REFERENCES `manufac` (`id_manuc`),
  CONSTRAINT `products_ibfk_3` FOREIGN KEY (`id_pr_category`) REFERENCES `pr_category` (`id_pr_category`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `products`
--

LOCK TABLES `products` WRITE;
/*!40000 ALTER TABLE `products` DISABLE KEYS */;
INSERT INTO `products` VALUES (1,'ARTБОТ4990.0','Ботинки','шт.',4990.00,1,2,1,3,6,'Женские Ботинки демисезонные kari','1.jpg'),(2,'ARTFGH1000.0','fgh','шт.',1000.00,2,2,2,15,2,'dfgh','33932558256_f5bc7e7434_b.jpg'),(3,'ARTAZX100.0','azxscdfv','шт.',100.00,1,1,1,10,2,'asdfg','6db86e7c43aa0d8c761bc1beac905ac5.jpg'),(4,'ART9544','sd','шт.',100.00,1,1,1,0,0,'df','deepseek_mermaid_20260520_d2c593.png'),(5,'ART2179','sdf','шт.',90.00,1,1,1,0,0,'as','6db86e7c43aa0d8c761bc1beac905ac5.jpg'),(6,'ART7299','sdfg','шт.',100.00,1,1,1,0,60,'Zx','IMG_6642.png'),(8,'ART3420','s','шт.',1000.00,1,1,1,20,0,'s','picture.png'),(9,'ART9287','s','шт.',1000.00,1,1,1,18,0,'s','picture.png'),(11,'ART3665','q','шт.',1000.00,1,1,2,20,0,'q','picture.png'),(15,'ART6942','ee','шт.',0.00,1,1,1,0,0,'eee','picture.png'),(16,'ART4536','eee','шт.',0.00,1,1,1,0,0,'eeeeeeeeeee','picture.png'),(18,'ART4313','df','шт.',0.00,1,1,1,0,0,'sdd','Icon.png'),(20,'ART6594','ddddd','шт.',0.00,1,1,1,0,0,'dddd','Untitled diagram-2025-10-07-215712.png');
/*!40000 ALTER TABLE `products` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `status_order`
--

DROP TABLE IF EXISTS `status_order`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `status_order` (
  `id_status_order` int NOT NULL AUTO_INCREMENT,
  `name_status_order` varchar(255) NOT NULL,
  PRIMARY KEY (`id_status_order`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `status_order`
--

LOCK TABLES `status_order` WRITE;
/*!40000 ALTER TABLE `status_order` DISABLE KEYS */;
INSERT INTO `status_order` VALUES (1,'Завершен'),(2,'Новый ');
/*!40000 ALTER TABLE `status_order` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `suppliers`
--

DROP TABLE IF EXISTS `suppliers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `suppliers` (
  `id_supplier` int NOT NULL AUTO_INCREMENT,
  `supplier_name` varchar(255) NOT NULL,
  PRIMARY KEY (`id_supplier`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `suppliers`
--

LOCK TABLES `suppliers` WRITE;
/*!40000 ALTER TABLE `suppliers` DISABLE KEYS */;
INSERT INTO `suppliers` VALUES (1,'Kari'),(2,'Обувь для вас');
/*!40000 ALTER TABLE `suppliers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user_roles`
--

DROP TABLE IF EXISTS `user_roles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `user_roles` (
  `id_user_role` int NOT NULL AUTO_INCREMENT,
  `name_user_role` varchar(255) NOT NULL,
  PRIMARY KEY (`id_user_role`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user_roles`
--

LOCK TABLES `user_roles` WRITE;
/*!40000 ALTER TABLE `user_roles` DISABLE KEYS */;
INSERT INTO `user_roles` VALUES (1,'Администратор'),(2,'Менеджер'),(3,'Авторизированный клиент');
/*!40000 ALTER TABLE `user_roles` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `id_user` int NOT NULL AUTO_INCREMENT,
  `id_user_role` int DEFAULT NULL,
  `lastname_user` varchar(255) NOT NULL,
  `name_user` varchar(255) NOT NULL,
  `middlename_user` varchar(255) NOT NULL,
  `user_login` varchar(255) NOT NULL,
  `user_password` varchar(255) NOT NULL,
  PRIMARY KEY (`id_user`),
  UNIQUE KEY `user_login` (`user_login`),
  KEY `id_user_role` (`id_user_role`),
  CONSTRAINT `users_ibfk_1` FOREIGN KEY (`id_user_role`) REFERENCES `user_roles` (`id_user_role`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,1,'Никифорова','Весения','Николаевна','94d5ous@gmail.com','uzWC67'),(2,1,'Администратор','Админ','Админович','admin','admin'),(3,2,'Менеджер','Менедж','Менеджерович','manager','manager'),(4,3,'Клиентов','Клиент','Клиентович','client','client'),(5,3,'Иванов','Иван','Иванович','ivan','123');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-05-28  1:14:31
