-- MySQL dump 10.13  Distrib 9.4.0, for macos14.7 (x86_64)
--
-- Host: localhost    Database: tastyigniter
-- ------------------------------------------------------
-- Server version	9.4.0

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `ti_ti_addresses`
--

DROP TABLE IF EXISTS `ti_ti_addresses`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_addresses` (
  `ti_address_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_customer_id` int DEFAULT NULL,
  `ti_address_1` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_address_2` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_city` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_state` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_postcode` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_country_id` int NOT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_address_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_addresses`
--

LOCK TABLES `ti_ti_addresses` WRITE;
/*!40000 ALTER TABLE `ti_ti_addresses` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_addresses` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_admin_user_groups`
--

DROP TABLE IF EXISTS `ti_ti_admin_user_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_admin_user_groups` (
  `ti_user_group_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_user_group_name` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_description` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_auto_assign` tinyint(1) DEFAULT '0',
  `ti_auto_assign_mode` tinyint DEFAULT '1',
  `ti_auto_assign_limit` int DEFAULT '20',
  `ti_auto_assign_availability` tinyint(1) DEFAULT '1',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_user_group_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_admin_user_groups`
--

LOCK TABLES `ti_ti_admin_user_groups` WRITE;
/*!40000 ALTER TABLE `ti_ti_admin_user_groups` DISABLE KEYS */;
INSERT INTO `ti_ti_admin_user_groups` VALUES (1,'Owners','Default group for owners',0,1,20,1,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(2,'Managers','Default group for managers',0,1,20,1,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(3,'Waiters','Default group for waiters.',0,1,20,1,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(4,'Delivery','Default group for delivery drivers.',0,1,20,1,'2025-09-28 10:42:44','2025-09-28 10:42:44');
/*!40000 ALTER TABLE `ti_ti_admin_user_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_admin_user_preferences`
--

DROP TABLE IF EXISTS `ti_ti_admin_user_preferences`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_admin_user_preferences` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_user_id` int NOT NULL,
  `ti_item` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_value` text COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`ti_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_admin_user_preferences`
--

LOCK TABLES `ti_ti_admin_user_preferences` WRITE;
/*!40000 ALTER TABLE `ti_ti_admin_user_preferences` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_admin_user_preferences` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_admin_user_roles`
--

DROP TABLE IF EXISTS `ti_ti_admin_user_roles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_admin_user_roles` (
  `ti_user_role_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_code` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_description` text COLLATE utf8mb4_unicode_ci,
  `ti_permissions` text COLLATE utf8mb4_unicode_ci,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_user_role_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_admin_user_roles`
--

LOCK TABLES `ti_ti_admin_user_roles` WRITE;
/*!40000 ALTER TABLE `ti_ti_admin_user_roles` DISABLE KEYS */;
INSERT INTO `ti_ti_admin_user_roles` VALUES (1,'Owner','owner','Default role for restaurant owners',NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(2,'Manager','manager','Default role for restaurant managers.','a:16:{s:15:\"Admin.Dashboard\";s:1:\"1\";s:16:\"Admin.Categories\";s:1:\"1\";s:14:\"Admin.Statuses\";s:1:\"1\";s:12:\"Admin.Staffs\";s:1:\"1\";s:17:\"Admin.StaffGroups\";s:1:\"1\";s:15:\"Admin.Customers\";s:1:\"1\";s:20:\"Admin.CustomerGroups\";s:1:\"1\";s:14:\"Admin.Payments\";s:1:\"1\";s:18:\"Admin.Reservations\";s:1:\"1\";s:12:\"Admin.Orders\";s:1:\"1\";s:12:\"Admin.Tables\";s:1:\"1\";s:15:\"Admin.Locations\";s:1:\"1\";s:15:\"Admin.Mealtimes\";s:1:\"1\";s:11:\"Admin.Menus\";s:1:\"1\";s:11:\"Site.Themes\";s:1:\"1\";s:18:\"Admin.MediaManager\";s:1:\"1\";}','2025-09-28 10:42:44','2025-09-28 10:42:44'),(3,'Waiter','waiter','Default role for restaurant waiters.','a:4:{s:16:\"Admin.Categories\";s:1:\"1\";s:18:\"Admin.Reservations\";s:1:\"1\";s:12:\"Admin.Orders\";s:1:\"1\";s:11:\"Admin.Menus\";s:1:\"1\";}','2025-09-28 10:42:44','2025-09-28 10:42:44'),(4,'Delivery','delivery','Default role for restaurant delivery.','a:3:{s:14:\"Admin.Statuses\";s:1:\"1\";s:18:\"Admin.Reservations\";s:1:\"1\";s:12:\"Admin.Orders\";s:1:\"1\";}','2025-09-28 10:42:44','2025-09-28 10:42:44');
/*!40000 ALTER TABLE `ti_ti_admin_user_roles` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_admin_users`
--

DROP TABLE IF EXISTS `ti_ti_admin_users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_admin_users` (
  `ti_user_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_email` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_telephone` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_user_role_id` bigint unsigned DEFAULT NULL,
  `ti_language_id` bigint unsigned DEFAULT NULL,
  `ti_status` tinyint(1) NOT NULL DEFAULT '0',
  `ti_sale_permission` tinyint NOT NULL DEFAULT '0',
  `ti_username` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_password` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_super_user` tinyint(1) DEFAULT NULL,
  `ti_reset_code` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_reset_time` datetime DEFAULT NULL,
  `ti_activation_code` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_remember_token` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_is_activated` tinyint(1) DEFAULT NULL,
  `ti_activated_at` datetime DEFAULT NULL,
  `ti_last_login` datetime DEFAULT NULL,
  `ti_last_seen` datetime DEFAULT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  `ti_invited_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_user_id`),
  UNIQUE KEY `ti_ti_admin_users_username_unique` (`ti_username`),
  UNIQUE KEY `ti_ti_admin_users_email_unique` (`ti_email`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_admin_users`
--

LOCK TABLES `ti_ti_admin_users` WRITE;
/*!40000 ALTER TABLE `ti_ti_admin_users` DISABLE KEYS */;
INSERT INTO `ti_ti_admin_users` VALUES (1,'Laurent Divet','laurentdivet@icloud.com',NULL,NULL,1,1,0,'laurent','$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi',1,NULL,NULL,NULL,'wpQFrPLVju4V5N7N5OeIGUt7sslVGin2D0lfwNWBI92ouyGcBoYqDm5GQdRw',1,NULL,'2025-09-28 14:33:13','2025-09-28 14:55:26','2025-09-28 13:32:17','2025-09-28 12:55:26',NULL);
/*!40000 ALTER TABLE `ti_ti_admin_users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_admin_users_groups`
--

DROP TABLE IF EXISTS `ti_ti_admin_users_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_admin_users_groups` (
  `ti_user_id` int unsigned NOT NULL,
  `ti_user_group_id` int unsigned NOT NULL,
  PRIMARY KEY (`ti_user_id`,`ti_user_group_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_admin_users_groups`
--

LOCK TABLES `ti_ti_admin_users_groups` WRITE;
/*!40000 ALTER TABLE `ti_ti_admin_users_groups` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_admin_users_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_assignable_logs`
--

DROP TABLE IF EXISTS `ti_ti_assignable_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_assignable_logs` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_assignable_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_assignable_id` bigint unsigned NOT NULL,
  `ti_assignee_id` int unsigned DEFAULT NULL,
  `ti_assignee_group_id` int unsigned DEFAULT NULL,
  `ti_user_id` int unsigned DEFAULT NULL,
  `ti_status_id` int unsigned DEFAULT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  KEY `ti_assignable_logs_assignable` (`ti_assignable_type`,`ti_assignable_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_assignable_logs`
--

LOCK TABLES `ti_ti_assignable_logs` WRITE;
/*!40000 ALTER TABLE `ti_ti_assignable_logs` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_assignable_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_categories`
--

DROP TABLE IF EXISTS `ti_ti_categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_categories` (
  `ti_category_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_description` text COLLATE utf8mb4_unicode_ci,
  `ti_parent_id` int DEFAULT NULL,
  `ti_priority` int NOT NULL DEFAULT '0',
  `ti_status` tinyint(1) NOT NULL DEFAULT '1',
  `ti_nest_left` int DEFAULT NULL,
  `ti_nest_right` int DEFAULT NULL,
  `ti_permalink_slug` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_category_id`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_categories`
--

LOCK TABLES `ti_ti_categories` WRITE;
/*!40000 ALTER TABLE `ti_ti_categories` DISABLE KEYS */;
INSERT INTO `ti_ti_categories` VALUES (1,'Appetizer','Sed consequat, sapien in scelerisque egestas, neque nisi dapibus magna, non malesuada lectus ligula vel justo. Vestibulum felis nisi, tincidunt eu est quis, faucibus tincidunt ante.',NULL,1,1,NULL,NULL,'appetizer','2025-09-28 10:42:44','2025-09-28 10:42:44'),(2,'Main Course','',NULL,6,1,NULL,NULL,'main-course','2025-09-28 10:42:44','2025-09-28 10:42:44'),(3,'Salads','Etiam tristique pretium enim, vel convallis sem fermentum eget. Donec porta risus vestibulum elit gravida ornare. Quisque neque mi, tincidunt quis leo eget, ornare aliquam nulla. Morbi at lacinia lorem. Aenean at accumsan turpis.',NULL,3,1,NULL,NULL,'salads','2025-09-28 10:42:44','2025-09-28 10:42:44'),(4,'Seafoods','Morbi blandit massa et massa ornare, sed aliquam risus suscipit. Suspendisse et felis vitae ex pulvinar dictum et non dui. Suspendisse ullamcorper diam ac aliquet malesuada. Duis auctor nisi turpis, a ornare nisi auctor sit amet. Suspendisse imperdiet magna accumsan libero laoreet, consectetur sollicitudin sem maximus.',NULL,4,1,NULL,NULL,'seafoods','2025-09-28 10:42:44','2025-09-28 10:42:44'),(5,'Traditional','Vivamus interdum erat ac aliquam porttitor. Morbi malesuada ligula non elit sagittis, et facilisis dolor porta. Aenean aliquet leo eu massa tempor varius. Donec a erat massa. Praesent vitae libero a ligula auctor laoreet.',NULL,5,1,NULL,NULL,'traditional','2025-09-28 10:42:44','2025-09-28 10:42:44'),(6,'Desserts','',NULL,8,1,NULL,NULL,'desserts','2025-09-28 10:42:44','2025-09-28 10:42:44'),(7,'Drinks','',NULL,9,1,NULL,NULL,'drinks','2025-09-28 10:42:44','2025-09-28 10:42:44'),(8,'Specials','Praesent nec velit faucibus, consequat justo eu, malesuada est. Aenean leo ipsum, venenatis nec dapibus ullamcorper, volutpat eget leo. Phasellus nec ipsum lorem. Etiam nec ullamcorper augue. Phasellus mauris turpis, consequat et rutrum at, bibendum eu mi.',NULL,2,1,NULL,NULL,'specials','2025-09-28 10:42:44','2025-09-28 10:42:44');
/*!40000 ALTER TABLE `ti_ti_categories` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_countries`
--

DROP TABLE IF EXISTS `ti_ti_countries`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_countries` (
  `ti_country_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_country_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_iso_code_2` varchar(2) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_iso_code_3` varchar(3) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_format` text COLLATE utf8mb4_unicode_ci,
  `ti_status` tinyint(1) NOT NULL DEFAULT '0',
  `ti_priority` int NOT NULL DEFAULT '999',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  `ti_is_default` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`ti_country_id`)
) ENGINE=InnoDB AUTO_INCREMENT=240 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_countries`
--

LOCK TABLES `ti_ti_countries` WRITE;
/*!40000 ALTER TABLE `ti_ti_countries` DISABLE KEYS */;
INSERT INTO `ti_ti_countries` VALUES (1,'Afghanistan','AF','AFG',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',1),(2,'Albania','AL','ALB',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(3,'Algeria','DZ','DZA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(4,'American Samoa','AS','ASM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(5,'Andorra','AD','AND',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(6,'Angola','AO','AGO',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(7,'Anguilla','AI','AIA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(8,'Antarctica','AQ','ATA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(9,'Antigua and Barbuda','AG','ATG',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(10,'Argentina','AR','ARG',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(11,'Armenia','AM','ARM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(12,'Aruba','AW','ABW',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(13,'Australia','AU','AUS',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(14,'Austria','AT','AUT',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(15,'Azerbaijan','AZ','AZE',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(16,'Bahamas','BS','BHS',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(17,'Bahrain','BH','BHR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(18,'Bangladesh','BD','BGD',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(19,'Barbados','BB','BRB',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(20,'Belarus','BY','BLR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(21,'Belgium','BE','BEL',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(22,'Belize','BZ','BLZ',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(23,'Benin','BJ','BEN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(24,'Bermuda','BM','BMU',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(25,'Bhutan','BT','BTN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(26,'Bolivia','BO','BOL',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(27,'Bosnia and Herzegowina','BA','BIH',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(28,'Botswana','BW','BWA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(29,'Bouvet Island','BV','BVT',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(30,'Brazil','BR','BRA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(31,'British Indian Ocean Territory','IO','IOT',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(32,'Brunei Darussalam','BN','BRN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(33,'Bulgaria','BG','BGR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(34,'Burkina Faso','BF','BFA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(35,'Burundi','BI','BDI',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(36,'Cambodia','KH','KHM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(37,'Cameroon','CM','CMR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(38,'Canada','CA','CAN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(39,'Cape Verde','CV','CPV',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(40,'Cayman Islands','KY','CYM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(41,'Central African Republic','CF','CAF',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(42,'Chad','TD','TCD',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(43,'Chile','CL','CHL',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(44,'China','CN','CHN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(45,'Christmas Island','CX','CXR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(46,'Cocos (Keeling) Islands','CC','CCK',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(47,'Colombia','CO','COL',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(48,'Comoros','KM','COM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(49,'Congo','CG','COG',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(50,'Cook Islands','CK','COK',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(51,'Costa Rica','CR','CRI',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(52,'Cote D\'Ivoire','CI','CIV',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(53,'Croatia','HR','HRV',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(54,'Cuba','CU','CUB',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(55,'Cyprus','CY','CYP',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(56,'Czech Republic','CZ','CZE',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(57,'Denmark','DK','DNK',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(58,'Djibouti','DJ','DJI',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(59,'Dominica','DM','DMA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(60,'Dominican Republic','DO','DOM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(61,'East Timor','TP','TMP',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(62,'Ecuador','EC','ECU',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(63,'Egypt','EG','EGY',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(64,'El Salvador','SV','SLV',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(65,'Equatorial Guinea','GQ','GNQ',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(66,'Eritrea','ER','ERI',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(67,'Estonia','EE','EST',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(68,'Ethiopia','ET','ETH',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(69,'Falkland Islands (Malvinas)','FK','FLK',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(70,'Faroe Islands','FO','FRO',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(71,'Fiji','FJ','FJI',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(72,'Finland','FI','FIN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(73,'France','FR','FRA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(74,'France, Metropolitan','FX','FXX',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(75,'French Guiana','GF','GUF',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(76,'French Polynesia','PF','PYF',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(77,'French Southern Territories','TF','ATF',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(78,'Gabon','GA','GAB',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(79,'Gambia','GM','GMB',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(80,'Georgia','GE','GEO',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(81,'Germany','DE','DEU',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(82,'Ghana','GH','GHA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(83,'Gibraltar','GI','GIB',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(84,'Greece','GR','GRC',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(85,'Greenland','GL','GRL',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(86,'Grenada','GD','GRD',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(87,'Guadeloupe','GP','GLP',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(88,'Guam','GU','GUM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(89,'Guatemala','GT','GTM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(90,'Guinea','GN','GIN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(91,'Guinea-bissau','GW','GNB',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(92,'Guyana','GY','GUY',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(93,'Haiti','HT','HTI',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(94,'Heard and Mc Donald Islands','HM','HMD',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(95,'Honduras','HN','HND',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(96,'Hong Kong','HK','HKG',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(97,'Hungary','HU','HUN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(98,'Iceland','IS','ISL',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(99,'India','IN','IND',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(100,'Indonesia','ID','IDN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(101,'Iran (Islamic Republic of)','IR','IRN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(102,'Iraq','IQ','IRQ',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(103,'Ireland','IE','IRL',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(104,'Israel','IL','ISR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(105,'Italy','IT','ITA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(106,'Jamaica','JM','JAM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(107,'Japan','JP','JPN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(108,'Jordan','JO','JOR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(109,'Kazakhstan','KZ','KAZ',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(110,'Kenya','KE','KEN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(111,'Kiribati','KI','KIR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(112,'North Korea','KP','PRK',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(113,'Korea, Republic of','KR','KOR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(114,'Kuwait','KW','KWT',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(115,'Kyrgyzstan','KG','KGZ',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(116,'Lao People\'s Democratic Republic','LA','LAO',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(117,'Latvia','LV','LVA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(118,'Lebanon','LB','LBN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(119,'Lesotho','LS','LSO',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(120,'Liberia','LR','LBR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(121,'Libyan Arab Jamahiriya','LY','LBY',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(122,'Liechtenstein','LI','LIE',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(123,'Lithuania','LT','LTU',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(124,'Luxembourg','LU','LUX',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(125,'Macau','MO','MAC',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(126,'FYROM','MK','MKD',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(127,'Madagascar','MG','MDG',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(128,'Malawi','MW','MWI',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(129,'Malaysia','MY','MYS',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(130,'Maldives','MV','MDV',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(131,'Mali','ML','MLI',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(132,'Malta','MT','MLT',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(133,'Marshall Islands','MH','MHL',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(134,'Martinique','MQ','MTQ',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(135,'Mauritania','MR','MRT',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(136,'Mauritius','MU','MUS',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(137,'Mayotte','YT','MYT',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(138,'Mexico','MX','MEX',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(139,'Micronesia, Federated States of','FM','FSM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(140,'Moldova, Republic of','MD','MDA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(141,'Monaco','MC','MCO',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(142,'Mongolia','MN','MNG',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(143,'Montserrat','MS','MSR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(144,'Morocco','MA','MAR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(145,'Mozambique','MZ','MOZ',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(146,'Myanmar','MM','MMR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(147,'Namibia','NA','NAM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(148,'Nauru','NR','NRU',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(149,'Nepal','NP','NPL',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(150,'Netherlands','NL','NLD',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(151,'Netherlands Antilles','AN','ANT',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(152,'New Caledonia','NC','NCL',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(153,'New Zealand','NZ','NZL',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(154,'Nicaragua','NI','NIC',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(155,'Niger','NE','NER',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(156,'Nigeria','NG','NGA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(157,'Niue','NU','NIU',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(158,'Norfolk Island','NF','NFK',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(159,'Northern Mariana Islands','MP','MNP',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(160,'Norway','NO','NOR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(161,'Oman','OM','OMN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(162,'Pakistan','PK','PAK',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(163,'Palau','PW','PLW',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(164,'Panama','PA','PAN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(165,'Papua New Guinea','PG','PNG',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(166,'Paraguay','PY','PRY',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(167,'Peru','PE','PER',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(168,'Philippines','PH','PHL',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(169,'Pitcairn','PN','PCN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(170,'Poland','PL','POL',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(171,'Portugal','PT','PRT',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(172,'Puerto Rico','PR','PRI',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(173,'Qatar','QA','QAT',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(174,'Reunion','RE','REU',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(175,'Romania','RO','ROM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(176,'Russian Federation','RU','RUS',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(177,'Rwanda','RW','RWA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(178,'Saint Kitts and Nevis','KN','KNA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(179,'Saint Lucia','LC','LCA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(180,'Saint Vincent and the Grenadines','VC','VCT',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(181,'Samoa','WS','WSM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(182,'San Marino','SM','SMR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(183,'Sao Tome and Principe','ST','STP',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(184,'Saudi Arabia','SA','SAU',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(185,'Senegal','SN','SEN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(186,'Seychelles','SC','SYC',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(187,'Sierra Leone','SL','SLE',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(188,'Singapore','SG','SGP',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(189,'Slovak Republic','SK','SVK',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(190,'Slovenia','SI','SVN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(191,'Solomon Islands','SB','SLB',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(192,'Somalia','SO','SOM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(193,'South Africa','ZA','ZAF',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(194,'South Georgia &amp; South Sandwich Islands','GS','SGS',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(195,'Spain','ES','ESP',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(196,'Sri Lanka','LK','LKA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(197,'St. Helena','SH','SHN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(198,'St. Pierre and Miquelon','PM','SPM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(199,'Sudan','SD','SDN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(200,'Suriname','SR','SUR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(201,'Svalbard and Jan Mayen Islands','SJ','SJM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(202,'Swaziland','SZ','SWZ',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(203,'Sweden','SE','SWE',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(204,'Switzerland','CH','CHE',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(205,'Syrian Arab Republic','SY','SYR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(206,'Taiwan','TW','TWN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(207,'Tajikistan','TJ','TJK',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(208,'Tanzania, United Republic of','TZ','TZA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(209,'Thailand','TH','THA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(210,'Togo','TG','TGO',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(211,'Tokelau','TK','TKL',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(212,'Tonga','TO','TON',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(213,'Trinidad and Tobago','TT','TTO',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(214,'Tunisia','TN','TUN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(215,'Turkey','TR','TUR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(216,'Turkmenistan','TM','TKM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(217,'Turks and Caicos Islands','TC','TCA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(218,'Tuvalu','TV','TUV',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(219,'Uganda','UG','UGA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(220,'Ukraine','UA','UKR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(221,'United Arab Emirates','AE','ARE',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(222,'United Kingdom','GB','GBR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(223,'United States','US','USA',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(224,'United States Minor Outlying Islands','UM','UMI',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(225,'Uruguay','UY','URY',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(226,'Uzbekistan','UZ','UZB',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(227,'Vanuatu','VU','VUT',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(228,'Vatican City State (Holy See)','VA','VAT',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(229,'Venezuela','VE','VEN',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(230,'Viet Nam','VN','VNM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(231,'Virgin Islands (British)','VG','VGB',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(232,'Virgin Islands (U.S.)','VI','VIR',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(233,'Wallis and Futuna Islands','WF','WLF',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(234,'Western Sahara','EH','ESH',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(235,'Yemen','YE','YEM',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(236,'Yugoslavia','YU','YUG',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(237,'Democratic Republic of Congo','CD','COD',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(238,'Zambia','ZM','ZMB',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(239,'Zimbabwe','ZW','ZWE',NULL,1,999,'2025-09-28 10:42:43','2025-09-28 10:42:43',0);
/*!40000 ALTER TABLE `ti_ti_countries` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_currencies`
--

DROP TABLE IF EXISTS `ti_ti_currencies`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_currencies` (
  `ti_currency_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_country_id` int NOT NULL,
  `ti_currency_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_currency_code` varchar(3) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_currency_symbol` varchar(3) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_currency_rate` decimal(15,8) NOT NULL,
  `ti_symbol_position` tinyint(1) DEFAULT NULL,
  `ti_thousand_sign` char(1) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_decimal_sign` char(1) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_decimal_position` char(1) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_iso_alpha2` varchar(2) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_iso_alpha3` varchar(3) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_iso_numeric` int DEFAULT NULL,
  `ti_currency_status` int DEFAULT NULL,
  `ti_updated_at` timestamp NOT NULL,
  `ti_created_at` timestamp NOT NULL,
  `ti_is_default` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`ti_currency_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_currencies`
--

LOCK TABLES `ti_ti_currencies` WRITE;
/*!40000 ALTER TABLE `ti_ti_currencies` DISABLE KEYS */;
INSERT INTO `ti_ti_currencies` VALUES (1,222,'Pound Sterling','GBP','£',0.00000000,0,',','.','2','GB','GBR',826,1,'2025-09-28 10:42:43','2025-09-28 10:42:43',1),(2,73,'Euro','EUR','€',0.00000000,0,',','.','2','FR','FRA',0,0,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(3,223,'US Dollar','USD','$',0.00000000,0,',','.','2','US','USA',840,0,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(4,44,'Yuan Renminbi','CNY','¥',0.00000000,0,',','.','2','CN','CHN',156,0,'2025-09-28 10:42:43','2025-09-28 10:42:43',0),(5,13,'Australian Dollar','AUD','$',0.00000000,0,',','.','2','AU','AUS',36,1,'2025-09-28 10:42:44','2025-09-28 10:42:44',0),(6,156,'Naira','NGN','₦',0.00000000,0,',','.','2','NG','NGA',566,1,'2025-09-28 10:42:44','2025-09-28 10:42:44',0);
/*!40000 ALTER TABLE `ti_ti_currencies` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_customer_groups`
--

DROP TABLE IF EXISTS `ti_ti_customer_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_customer_groups` (
  `ti_customer_group_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_group_name` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_description` text COLLATE utf8mb4_unicode_ci,
  `ti_approval` tinyint(1) NOT NULL,
  `ti_is_default` tinyint(1) NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_customer_group_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_customer_groups`
--

LOCK TABLES `ti_ti_customer_groups` WRITE;
/*!40000 ALTER TABLE `ti_ti_customer_groups` DISABLE KEYS */;
INSERT INTO `ti_ti_customer_groups` VALUES (1,'Default group',NULL,0,1,'2025-09-28 10:42:44','2025-09-28 10:42:44');
/*!40000 ALTER TABLE `ti_ti_customer_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_customers`
--

DROP TABLE IF EXISTS `ti_ti_customers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_customers` (
  `ti_customer_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_first_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_last_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_email` varchar(96) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_password` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_telephone` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_address_id` int DEFAULT NULL,
  `ti_newsletter` tinyint(1) DEFAULT NULL,
  `ti_customer_group_id` int NOT NULL,
  `ti_ip_address` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_created_at` timestamp NOT NULL,
  `ti_status` tinyint(1) NOT NULL,
  `ti_reset_code` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_reset_time` datetime DEFAULT NULL,
  `ti_activation_code` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_remember_token` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_is_activated` tinyint(1) DEFAULT NULL,
  `ti_activated_at` datetime DEFAULT NULL,
  `ti_last_login` datetime DEFAULT NULL,
  `ti_last_seen` datetime DEFAULT NULL,
  `ti_updated_at` timestamp NOT NULL,
  `ti_invited_at` timestamp NULL DEFAULT NULL,
  `ti_last_location_area` text COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`ti_customer_id`),
  UNIQUE KEY `ti_ti_customers_email_unique` (`ti_email`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_customers`
--

LOCK TABLES `ti_ti_customers` WRITE;
/*!40000 ALTER TABLE `ti_ti_customers` DISABLE KEYS */;
INSERT INTO `ti_ti_customers` VALUES (1,'laurent','divet','laurentdivet@icloud.com',NULL,'+33768079764',NULL,0,1,NULL,'2025-09-28 11:49:07',1,NULL,NULL,NULL,NULL,1,'2025-09-28 13:49:07','2025-09-28 13:49:07',NULL,'2025-09-28 11:55:44',NULL,'{\"query\":\" \\u0633\\u0631\\u06a9 \\u062e\\u0648\\u0627\\u062c\\u0647 \\u0639\\u0628\\u062f\\u0627\\u0644\\u0644\\u0647 \\u0627\\u0646\\u0635\\u0627\\u0631\\u06cc \\u06a9\\u0627\\u0628\\u0644 1011\"}');
/*!40000 ALTER TABLE `ti_ti_customers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_dining_areas`
--

DROP TABLE IF EXISTS `ti_ti_dining_areas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_dining_areas` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_location_id` bigint unsigned NOT NULL,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_description` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_floor_plan` longtext COLLATE utf8mb4_unicode_ci,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_dining_areas`
--

LOCK TABLES `ti_ti_dining_areas` WRITE;
/*!40000 ALTER TABLE `ti_ti_dining_areas` DISABLE KEYS */;
INSERT INTO `ti_ti_dining_areas` VALUES (1,1,'Default',NULL,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44');
/*!40000 ALTER TABLE `ti_ti_dining_areas` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_dining_sections`
--

DROP TABLE IF EXISTS `ti_ti_dining_sections`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_dining_sections` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_location_id` bigint unsigned NOT NULL,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_description` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_color` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_priority` int NOT NULL DEFAULT '0',
  `ti_is_enabled` tinyint(1) NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  KEY `ti_dining_sections_location_id_index` (`ti_location_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_dining_sections`
--

LOCK TABLES `ti_ti_dining_sections` WRITE;
/*!40000 ALTER TABLE `ti_ti_dining_sections` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_dining_sections` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_dining_tables`
--

DROP TABLE IF EXISTS `ti_ti_dining_tables`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_dining_tables` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_dining_area_id` bigint unsigned NOT NULL,
  `ti_dining_section_id` bigint unsigned DEFAULT NULL,
  `ti_parent_id` bigint unsigned DEFAULT NULL,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_shape` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_min_capacity` int NOT NULL DEFAULT '0',
  `ti_max_capacity` int NOT NULL DEFAULT '0',
  `ti_extra_capacity` int NOT NULL DEFAULT '0',
  `ti_is_combo` tinyint(1) NOT NULL DEFAULT '0',
  `ti_is_enabled` tinyint(1) NOT NULL DEFAULT '0',
  `ti_nest_left` int DEFAULT NULL,
  `ti_nest_right` int DEFAULT NULL,
  `ti_priority` int NOT NULL DEFAULT '0',
  `ti_seat_layout` longtext COLLATE utf8mb4_unicode_ci,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  KEY `ti_dining_tables_dining_area_id_index` (`ti_dining_area_id`),
  KEY `ti_dining_tables_dining_section_id_index` (`ti_dining_section_id`),
  KEY `ti_dining_tables_parent_id_index` (`ti_parent_id`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_dining_tables`
--

LOCK TABLES `ti_ti_dining_tables` WRITE;
/*!40000 ALTER TABLE `ti_ti_dining_tables` DISABLE KEYS */;
INSERT INTO `ti_ti_dining_tables` VALUES (1,1,NULL,NULL,'Table 1','rectangle',3,10,0,0,1,1,2,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:45'),(2,1,NULL,NULL,'Table 2','rectangle',4,8,0,0,1,3,4,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:45'),(3,1,NULL,NULL,'Table 3','rectangle',5,6,0,0,1,5,6,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:45'),(4,1,NULL,NULL,'Table 4','rectangle',4,10,0,0,1,7,8,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:45'),(5,1,NULL,NULL,'Table 5','rectangle',3,8,0,0,1,9,10,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:45'),(6,1,NULL,NULL,'Table 6','rectangle',5,11,0,0,1,11,12,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:45'),(7,1,NULL,NULL,'Table 7','rectangle',2,8,0,0,1,13,14,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:45'),(8,1,NULL,NULL,'Table 8','rectangle',4,7,0,0,1,15,16,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:45'),(9,1,NULL,NULL,'Table 9','rectangle',2,8,0,0,1,17,18,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:45'),(10,1,NULL,NULL,'Table 10','rectangle',2,6,0,0,1,19,20,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:45'),(11,1,NULL,NULL,'Table 11','rectangle',2,7,0,0,1,21,22,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:45'),(12,1,NULL,NULL,'Table 12','rectangle',4,6,0,0,1,23,24,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:45'),(13,1,NULL,NULL,'Table 13','rectangle',3,7,0,0,1,25,26,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:45'),(14,1,NULL,NULL,'Table 14','rectangle',4,9,0,0,1,27,28,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:45');
/*!40000 ALTER TABLE `ti_ti_dining_tables` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_extension_settings`
--

DROP TABLE IF EXISTS `ti_ti_extension_settings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_extension_settings` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_item` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_data` json NOT NULL,
  PRIMARY KEY (`ti_id`),
  UNIQUE KEY `ti_ti_extension_settings_item_unique` (`ti_item`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_extension_settings`
--

LOCK TABLES `ti_ti_extension_settings` WRITE;
/*!40000 ALTER TABLE `ti_ti_extension_settings` DISABLE KEYS */;
INSERT INTO `ti_ti_extension_settings` VALUES (1,'igniter_review_settings','{\"ratings\": {\"ratings\": [\"Bad\", \"Worse\", \"Good\", \"Average\", \"Excellent\"]}, \"allow_reviews\": \"1\", \"approve_reviews\": \"1\"}');
/*!40000 ALTER TABLE `ti_ti_extension_settings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_extensions`
--

DROP TABLE IF EXISTS `ti_ti_extensions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_extensions` (
  `ti_extension_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_version` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT '1.0.0',
  PRIMARY KEY (`ti_extension_id`),
  UNIQUE KEY `ti_ti_extensions_name_unique` (`ti_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_extensions`
--

LOCK TABLES `ti_ti_extensions` WRITE;
/*!40000 ALTER TABLE `ti_ti_extensions` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_extensions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_failed_jobs`
--

DROP TABLE IF EXISTS `ti_ti_failed_jobs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_failed_jobs` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_uuid` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_connection` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_queue` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_payload` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_exception` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_failed_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`ti_id`),
  UNIQUE KEY `ti_ti_failed_jobs_uuid_unique` (`ti_uuid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_failed_jobs`
--

LOCK TABLES `ti_ti_failed_jobs` WRITE;
/*!40000 ALTER TABLE `ti_ti_failed_jobs` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_failed_jobs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_forecasts`
--

DROP TABLE IF EXISTS `ti_ti_forecasts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_forecasts` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_menu_item_id` bigint unsigned DEFAULT NULL,
  `ti_forecast_date` date DEFAULT NULL,
  `ti_predicted_sales` int DEFAULT NULL,
  `ti_created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`ti_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_forecasts`
--

LOCK TABLES `ti_ti_forecasts` WRITE;
/*!40000 ALTER TABLE `ti_ti_forecasts` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_forecasts` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_api_access_tokens`
--

DROP TABLE IF EXISTS `ti_ti_igniter_api_access_tokens`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_api_access_tokens` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_tokenable_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_tokenable_id` bigint unsigned NOT NULL,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_token` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_abilities` text COLLATE utf8mb4_unicode_ci,
  `ti_last_used_at` timestamp NULL DEFAULT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  UNIQUE KEY `ti_api_access_tokens_token_unique` (`ti_token`),
  KEY `ti_api_access_tokens_tokenable` (`ti_tokenable_type`,`ti_tokenable_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_api_access_tokens`
--

LOCK TABLES `ti_ti_igniter_api_access_tokens` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_api_access_tokens` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_api_access_tokens` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_api_resources`
--

DROP TABLE IF EXISTS `ti_ti_igniter_api_resources`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_api_resources` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_endpoint` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_description` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_meta` text COLLATE utf8mb4_unicode_ci,
  `ti_is_custom` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`ti_id`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_api_resources`
--

LOCK TABLES `ti_ti_igniter_api_resources` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_api_resources` DISABLE KEYS */;
INSERT INTO `ti_ti_igniter_api_resources` VALUES (1,'Categories','categories','An API resource for categories','{\"actions\":[\"index\",\"show\",\"store\",\"update\",\"destroy\"],\"authorization\":{\"index\":\"all\",\"show\":\"all\",\"store\":\"admin\",\"update\":\"admin\",\"destroy\":\"admin\"}}',0),(2,'Currencies','currencies','An API resource for currencies','{\"actions\":[\"index\"],\"authorization\":{\"index\":\"all\"}}',0),(3,'Customers','customers','An API resource for customers','{\"actions\":[\"index\",\"show\",\"store\",\"update\",\"destroy\"],\"authorization\":{\"index\":\"admin\",\"show\":\"admin\",\"store\":\"admin\",\"update\":\"users\",\"destroy\":\"admin\"}}',0),(4,'Locations','locations','An API resource for locations','{\"actions\":[\"index\",\"show\",\"store\",\"update\",\"destroy\"],\"authorization\":{\"index\":\"all\",\"show\":\"admin\",\"store\":\"admin\",\"update\":\"admin\",\"destroy\":\"admin\"}}',0),(5,'Menus','menus','An API resource for menus','{\"actions\":[\"index\",\"show\",\"store\",\"update\",\"destroy\"],\"authorization\":{\"index\":\"all\",\"show\":\"all\",\"store\":\"admin\",\"update\":\"admin\",\"destroy\":\"admin\"}}',0),(6,'MenuOptions','menu_options','An API resource for Menu options','{\"actions\":[\"index\",\"show\",\"store\",\"update\",\"destroy\"],\"authorization\":{\"index\":\"admin\",\"show\":\"admin\",\"store\":\"admin\",\"update\":\"admin\",\"destroy\":\"admin\"}}',0),(7,'MenuItemOptions','menu_item_options','An API resource for Menu item options','{\"actions\":[\"index\",\"show\",\"store\",\"update\",\"destroy\"],\"authorization\":{\"index\":\"admin\",\"show\":\"admin\",\"store\":\"admin\",\"update\":\"admin\",\"destroy\":\"admin\"}}',0),(8,'Orders','orders','An API resource for orders','{\"actions\":[\"index\",\"show\",\"store\",\"update\",\"destroy\"],\"authorization\":{\"index\":\"users\",\"show\":\"users\",\"store\":\"users\",\"update\":\"admin\",\"destroy\":\"admin\"}}',0),(9,'Reservations','reservations','An API resource for reservations','{\"actions\":[\"index\",\"show\",\"store\",\"update\",\"destroy\"],\"authorization\":{\"index\":\"users\",\"show\":\"users\",\"store\":\"users\",\"update\":\"admin\",\"destroy\":\"admin\"}}',0),(10,'Reviews','reviews','An API resource for reviews','{\"actions\":[\"index\",\"show\",\"store\",\"update\",\"destroy\"],\"authorization\":{\"index\":\"users\",\"show\":\"users\",\"store\":\"users\",\"update\":\"admin\",\"destroy\":\"admin\"}}',0),(11,'Tables','tables','An API resource for dining tables','{\"actions\":[\"index\",\"show\",\"store\",\"update\",\"destroy\"],\"authorization\":{\"index\":\"admin\",\"show\":\"admin\",\"store\":\"admin\",\"update\":\"admin\",\"destroy\":\"admin\"}}',0),(12,'Coupons','coupons','An API resource for coupons','{\"actions\":[\"index\",\"show\",\"store\",\"update\",\"destroy\"],\"authorization\":{\"index\":\"all\",\"show\":\"all\",\"store\":\"admin\",\"update\":\"admin\",\"destroy\":\"admin\"}}',0);
/*!40000 ALTER TABLE `ti_ti_igniter_api_resources` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_automation_logs`
--

DROP TABLE IF EXISTS `ti_ti_igniter_automation_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_automation_logs` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_automation_rule_id` bigint unsigned DEFAULT NULL,
  `ti_rule_action_id` bigint unsigned DEFAULT NULL,
  `ti_is_success` tinyint(1) NOT NULL,
  `ti_message` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_params` text COLLATE utf8mb4_unicode_ci,
  `ti_exception` text COLLATE utf8mb4_unicode_ci,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_automation_logs`
--

LOCK TABLES `ti_ti_igniter_automation_logs` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_automation_logs` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_automation_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_automation_rule_actions`
--

DROP TABLE IF EXISTS `ti_ti_igniter_automation_rule_actions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_automation_rule_actions` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_automation_rule_id` bigint unsigned DEFAULT NULL,
  `ti_class_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_options` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  KEY `ti_ti_igniter_actions_automation_rule_id_foreign` (`ti_automation_rule_id`),
  CONSTRAINT `ti_ti_igniter_actions_automation_rule_id_foreign` FOREIGN KEY (`ti_automation_rule_id`) REFERENCES `ti_ti_igniter_automation_rules` (`ti_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_automation_rule_actions`
--

LOCK TABLES `ti_ti_igniter_automation_rule_actions` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_automation_rule_actions` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_automation_rule_actions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_automation_rule_conditions`
--

DROP TABLE IF EXISTS `ti_ti_igniter_automation_rule_conditions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_automation_rule_conditions` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_automation_rule_id` bigint unsigned DEFAULT NULL,
  `ti_class_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_options` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  KEY `ti_ti_igniter_conditions_automation_rule_id_foreign` (`ti_automation_rule_id`),
  CONSTRAINT `ti_ti_igniter_conditions_automation_rule_id_foreign` FOREIGN KEY (`ti_automation_rule_id`) REFERENCES `ti_ti_igniter_automation_rules` (`ti_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_automation_rule_conditions`
--

LOCK TABLES `ti_ti_igniter_automation_rule_conditions` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_automation_rule_conditions` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_automation_rule_conditions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_automation_rules`
--

DROP TABLE IF EXISTS `ti_ti_igniter_automation_rules`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_automation_rules` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_code` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_description` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_event_class` text COLLATE utf8mb4_unicode_ci,
  `ti_config_data` text COLLATE utf8mb4_unicode_ci,
  `ti_is_custom` tinyint(1) NOT NULL DEFAULT '0',
  `ti_status` tinyint(1) NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_automation_rules`
--

LOCK TABLES `ti_ti_igniter_automation_rules` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_automation_rules` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_automation_rules` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_cart_cart`
--

DROP TABLE IF EXISTS `ti_ti_igniter_cart_cart`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_cart_cart` (
  `ti_identifier` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_instance` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_data` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_identifier`,`ti_instance`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_cart_cart`
--

LOCK TABLES `ti_ti_igniter_cart_cart` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_cart_cart` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_cart_cart` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_coupon_categories`
--

DROP TABLE IF EXISTS `ti_ti_igniter_coupon_categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_coupon_categories` (
  `ti_coupon_id` int unsigned NOT NULL,
  `ti_category_id` int unsigned NOT NULL,
  UNIQUE KEY `ti_coupon_category_unique` (`ti_coupon_id`,`ti_category_id`),
  KEY `ti_coupon_id_index` (`ti_coupon_id`),
  KEY `ti_category_id_index` (`ti_category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_coupon_categories`
--

LOCK TABLES `ti_ti_igniter_coupon_categories` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_coupon_categories` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_coupon_categories` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_coupon_customer_groups`
--

DROP TABLE IF EXISTS `ti_ti_igniter_coupon_customer_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_coupon_customer_groups` (
  `ti_coupon_id` bigint unsigned NOT NULL,
  `ti_customer_group_id` bigint unsigned NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_coupon_customer_groups`
--

LOCK TABLES `ti_ti_igniter_coupon_customer_groups` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_coupon_customer_groups` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_coupon_customer_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_coupon_customers`
--

DROP TABLE IF EXISTS `ti_ti_igniter_coupon_customers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_coupon_customers` (
  `ti_coupon_id` bigint unsigned NOT NULL,
  `ti_customer_id` bigint unsigned NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_coupon_customers`
--

LOCK TABLES `ti_ti_igniter_coupon_customers` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_coupon_customers` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_coupon_customers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_coupon_menus`
--

DROP TABLE IF EXISTS `ti_ti_igniter_coupon_menus`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_coupon_menus` (
  `ti_coupon_id` int unsigned NOT NULL,
  `ti_menu_id` int unsigned NOT NULL,
  UNIQUE KEY `ti_coupon_menu_unique` (`ti_coupon_id`,`ti_menu_id`),
  KEY `ti_coupon_id_index` (`ti_coupon_id`),
  KEY `ti_menu_id_index` (`ti_menu_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_coupon_menus`
--

LOCK TABLES `ti_ti_igniter_coupon_menus` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_coupon_menus` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_coupon_menus` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_coupons`
--

DROP TABLE IF EXISTS `ti_ti_igniter_coupons`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_coupons` (
  `ti_coupon_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_code` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_type` char(1) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_discount` decimal(15,4) DEFAULT NULL,
  `ti_min_total` decimal(15,4) DEFAULT NULL,
  `ti_redemptions` int NOT NULL DEFAULT '0',
  `ti_customer_redemptions` int NOT NULL DEFAULT '0',
  `ti_description` text COLLATE utf8mb4_unicode_ci,
  `ti_status` tinyint(1) DEFAULT NULL,
  `ti_created_at` timestamp NOT NULL,
  `ti_validity` char(15) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_fixed_date` date DEFAULT NULL,
  `ti_fixed_from_time` time DEFAULT NULL,
  `ti_fixed_to_time` time DEFAULT NULL,
  `ti_period_start_date` date DEFAULT NULL,
  `ti_period_end_date` date DEFAULT NULL,
  `ti_recurring_every` varchar(35) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_recurring_from_time` time DEFAULT NULL,
  `ti_recurring_to_time` time DEFAULT NULL,
  `ti_order_restriction` text COLLATE utf8mb4_unicode_ci,
  `ti_apply_coupon_on` enum('whole_cart','menu_items','delivery_fee') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'whole_cart',
  `ti_auto_apply` tinyint(1) NOT NULL DEFAULT '0',
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_coupon_id`),
  UNIQUE KEY `ti_code` (`ti_code`),
  UNIQUE KEY `ti_ti_igniter_coupons_code_unique` (`ti_code`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_coupons`
--

LOCK TABLES `ti_ti_igniter_coupons` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_coupons` DISABLE KEYS */;
INSERT INTO `ti_ti_igniter_coupons` VALUES (1,'Half Sundays','2222','F',100.0000,500.0000,0,0,NULL,1,'2025-09-27 22:00:00','forever',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'whole_cart',0,'2025-09-27 22:00:00'),(2,'Half Tuesdays','3333','P',30.0000,1000.0000,0,0,NULL,1,'2025-09-27 22:00:00','forever',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'whole_cart',0,'2025-09-27 22:00:00'),(3,'Full Mondays','MTo6TuTg','P',50.0000,0.0000,0,1,NULL,1,'2025-09-27 22:00:00','forever',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'whole_cart',0,'2025-09-27 22:00:00'),(4,'Full Tuesdays','4444','F',500.0000,5000.0000,0,0,NULL,1,'2025-09-27 22:00:00','forever',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'whole_cart',0,'2025-09-27 22:00:00');
/*!40000 ALTER TABLE `ti_ti_igniter_coupons` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_coupons_history`
--

DROP TABLE IF EXISTS `ti_ti_igniter_coupons_history`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_coupons_history` (
  `ti_coupon_history_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_coupon_id` bigint unsigned NOT NULL,
  `ti_order_id` bigint unsigned DEFAULT NULL,
  `ti_customer_id` bigint unsigned DEFAULT NULL,
  `ti_code` varchar(15) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_min_total` decimal(15,4) DEFAULT NULL,
  `ti_amount` decimal(15,4) DEFAULT NULL,
  `ti_created_at` timestamp NOT NULL,
  `ti_status` tinyint(1) NOT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_coupon_history_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_coupons_history`
--

LOCK TABLES `ti_ti_igniter_coupons_history` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_coupons_history` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_coupons_history` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_frontend_banners`
--

DROP TABLE IF EXISTS `ti_ti_igniter_frontend_banners`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_frontend_banners` (
  `ti_banner_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_code` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_type` char(8) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_click_url` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_language_id` bigint unsigned DEFAULT NULL,
  `ti_alt_text` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_image_code` text COLLATE utf8mb4_unicode_ci,
  `ti_custom_code` text COLLATE utf8mb4_unicode_ci,
  `ti_status` tinyint(1) NOT NULL,
  PRIMARY KEY (`ti_banner_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_frontend_banners`
--

LOCK TABLES `ti_ti_igniter_frontend_banners` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_frontend_banners` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_frontend_banners` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_frontend_sliders`
--

DROP TABLE IF EXISTS `ti_ti_igniter_frontend_sliders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_frontend_sliders` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_code` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_metadata` text COLLATE utf8mb4_unicode_ci,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  UNIQUE KEY `ti_ti_igniter_frontend_sliders_code_unique` (`ti_code`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_frontend_sliders`
--

LOCK TABLES `ti_ti_igniter_frontend_sliders` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_frontend_sliders` DISABLE KEYS */;
INSERT INTO `ti_ti_igniter_frontend_sliders` VALUES (1,'Homepage slider','home-slider',NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44');
/*!40000 ALTER TABLE `ti_ti_igniter_frontend_sliders` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_frontend_subscribers`
--

DROP TABLE IF EXISTS `ti_ti_igniter_frontend_subscribers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_frontend_subscribers` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_email` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_statistics` int NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_frontend_subscribers`
--

LOCK TABLES `ti_ti_igniter_frontend_subscribers` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_frontend_subscribers` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_frontend_subscribers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_pages_menu_items`
--

DROP TABLE IF EXISTS `ti_ti_igniter_pages_menu_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_pages_menu_items` (
  `ti_id` int unsigned NOT NULL AUTO_INCREMENT,
  `ti_menu_id` int unsigned NOT NULL,
  `ti_parent_id` int unsigned DEFAULT NULL,
  `ti_title` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_code` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_description` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_url` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_reference` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_config` text COLLATE utf8mb4_unicode_ci,
  `ti_nest_left` int DEFAULT NULL,
  `ti_nest_right` int DEFAULT NULL,
  `ti_priority` int NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  KEY `ti_ti_igniter_pages_menu_items_menu_id_index` (`ti_menu_id`),
  KEY `ti_ti_igniter_pages_menu_items_parent_id_index` (`ti_parent_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_pages_menu_items`
--

LOCK TABLES `ti_ti_igniter_pages_menu_items` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_pages_menu_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_pages_menu_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_pages_menus`
--

DROP TABLE IF EXISTS `ti_ti_igniter_pages_menus`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_pages_menus` (
  `ti_id` int unsigned NOT NULL AUTO_INCREMENT,
  `ti_theme_code` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_code` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  KEY `ti_ti_igniter_pages_menus_theme_code_index` (`ti_theme_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_pages_menus`
--

LOCK TABLES `ti_ti_igniter_pages_menus` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_pages_menus` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_pages_menus` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_reviews`
--

DROP TABLE IF EXISTS `ti_ti_igniter_reviews`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_reviews` (
  `ti_review_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_customer_id` bigint unsigned DEFAULT NULL,
  `ti_reviewable_id` bigint unsigned DEFAULT NULL,
  `ti_reviewable_type` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',
  `ti_author` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_location_id` bigint unsigned DEFAULT NULL,
  `ti_quality` int NOT NULL,
  `ti_delivery` int NOT NULL,
  `ti_service` int NOT NULL,
  `ti_review_text` text COLLATE utf8mb4_unicode_ci,
  `ti_created_at` timestamp NOT NULL,
  `ti_review_status` tinyint(1) NOT NULL,
  `ti_updated_at` timestamp NOT NULL,
  PRIMARY KEY (`ti_review_id`),
  KEY `ti_reviews_sale_id_type_index` (`ti_review_id`,`ti_reviewable_type`,`ti_reviewable_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_reviews`
--

LOCK TABLES `ti_ti_igniter_reviews` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_reviews` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_reviews` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_igniter_socialite_providers`
--

DROP TABLE IF EXISTS `ti_ti_igniter_socialite_providers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_igniter_socialite_providers` (
  `ti_id` int unsigned NOT NULL AUTO_INCREMENT,
  `ti_user_id` int unsigned DEFAULT NULL,
  `ti_provider` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_provider_id` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_token` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_user_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  PRIMARY KEY (`ti_id`),
  KEY `ti_provider_token_index` (`ti_provider`,`ti_token`),
  KEY `ti_ti_igniter_socialite_providers_user_id_index` (`ti_user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_igniter_socialite_providers`
--

LOCK TABLES `ti_ti_igniter_socialite_providers` WRITE;
/*!40000 ALTER TABLE `ti_ti_igniter_socialite_providers` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_igniter_socialite_providers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_ingredientables`
--

DROP TABLE IF EXISTS `ti_ti_ingredientables`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_ingredientables` (
  `ti_ingredient_id` int unsigned NOT NULL,
  `ti_ingredientable_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_ingredientable_id` bigint unsigned NOT NULL,
  UNIQUE KEY `ti_ingredientable_unique` (`ti_ingredient_id`,`ti_ingredientable_id`,`ti_ingredientable_type`),
  KEY `ti_allergenable_index` (`ti_ingredientable_type`,`ti_ingredientable_id`),
  KEY `ti_ti_allergenables_allergen_id_index` (`ti_ingredient_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_ingredientables`
--

LOCK TABLES `ti_ti_ingredientables` WRITE;
/*!40000 ALTER TABLE `ti_ti_ingredientables` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_ingredientables` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_ingredients`
--

DROP TABLE IF EXISTS `ti_ti_ingredients`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_ingredients` (
  `ti_ingredient_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_description` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_status` tinyint(1) NOT NULL DEFAULT '1',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  `ti_is_allergen` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`ti_ingredient_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_ingredients`
--

LOCK TABLES `ti_ti_ingredients` WRITE;
/*!40000 ALTER TABLE `ti_ti_ingredients` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_ingredients` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_language_translations`
--

DROP TABLE IF EXISTS `ti_ti_language_translations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_language_translations` (
  `ti_translation_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_locale` varchar(10) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_namespace` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '*',
  `ti_group` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_item` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_text` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_unstable` tinyint(1) NOT NULL DEFAULT '0',
  `ti_locked` tinyint(1) NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_translation_id`),
  UNIQUE KEY `ti_item_unique` (`ti_locale`,`ti_namespace`,`ti_group`,`ti_item`),
  KEY `ti_ti_language_translations_group_index` (`ti_group`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_language_translations`
--

LOCK TABLES `ti_ti_language_translations` WRITE;
/*!40000 ALTER TABLE `ti_ti_language_translations` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_language_translations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_languages`
--

DROP TABLE IF EXISTS `ti_ti_languages`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_languages` (
  `ti_language_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_code` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_image` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_idiom` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_status` tinyint(1) NOT NULL,
  `ti_can_delete` tinyint(1) NOT NULL,
  `ti_original_id` int DEFAULT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  `ti_is_default` tinyint(1) NOT NULL DEFAULT '0',
  `ti_version` json DEFAULT NULL,
  PRIMARY KEY (`ti_language_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_languages`
--

LOCK TABLES `ti_ti_languages` WRITE;
/*!40000 ALTER TABLE `ti_ti_languages` DISABLE KEYS */;
INSERT INTO `ti_ti_languages` VALUES (1,'en','English',NULL,'english',1,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44',1,NULL);
/*!40000 ALTER TABLE `ti_ti_languages` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_location_areas`
--

DROP TABLE IF EXISTS `ti_ti_location_areas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_location_areas` (
  `ti_area_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_location_id` int NOT NULL,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_type` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_boundaries` json NOT NULL,
  `ti_conditions` json NOT NULL,
  `ti_color` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_is_default` tinyint(1) NOT NULL DEFAULT '0',
  `ti_priority` int NOT NULL DEFAULT '0',
  PRIMARY KEY (`ti_area_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_location_areas`
--

LOCK TABLES `ti_ti_location_areas` WRITE;
/*!40000 ALTER TABLE `ti_ti_location_areas` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_location_areas` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_location_options`
--

DROP TABLE IF EXISTS `ti_ti_location_options`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_location_options` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_location_id` bigint unsigned NOT NULL,
  `ti_item` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_value` json DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  UNIQUE KEY `ti_ti_location_options_location_id_item_unique` (`ti_location_id`,`ti_item`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_location_options`
--

LOCK TABLES `ti_ti_location_options` WRITE;
/*!40000 ALTER TABLE `ti_ti_location_options` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_location_options` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_location_settings`
--

DROP TABLE IF EXISTS `ti_ti_location_settings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_location_settings` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_location_id` bigint unsigned NOT NULL,
  `ti_item` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_data` json DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  UNIQUE KEY `ti_ti_location_settings_location_id_item_unique` (`ti_location_id`,`ti_item`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_location_settings`
--

LOCK TABLES `ti_ti_location_settings` WRITE;
/*!40000 ALTER TABLE `ti_ti_location_settings` DISABLE KEYS */;
INSERT INTO `ti_ti_location_settings` VALUES (1,1,'booking','[]');
/*!40000 ALTER TABLE `ti_ti_location_settings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_locationables`
--

DROP TABLE IF EXISTS `ti_ti_locationables`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_locationables` (
  `ti_location_id` int NOT NULL,
  `ti_locationable_id` int NOT NULL,
  `ti_locationable_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_options` text COLLATE utf8mb4_unicode_ci
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_locationables`
--

LOCK TABLES `ti_ti_locationables` WRITE;
/*!40000 ALTER TABLE `ti_ti_locationables` DISABLE KEYS */;
INSERT INTO `ti_ti_locationables` VALUES (1,1,'tables',NULL),(1,2,'tables',NULL),(1,3,'tables',NULL),(1,4,'tables',NULL),(1,5,'tables',NULL),(1,6,'tables',NULL),(1,7,'tables',NULL),(1,8,'tables',NULL),(1,9,'tables',NULL),(1,10,'tables',NULL),(1,11,'tables',NULL),(1,12,'tables',NULL),(1,13,'tables',NULL),(1,14,'tables',NULL);
/*!40000 ALTER TABLE `ti_ti_locationables` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_locations`
--

DROP TABLE IF EXISTS `ti_ti_locations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_locations` (
  `ti_location_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_location_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_location_email` varchar(96) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_description` text COLLATE utf8mb4_unicode_ci,
  `ti_location_address_1` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_location_address_2` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_location_city` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_location_state` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_location_postcode` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_location_country_id` int DEFAULT NULL,
  `ti_location_telephone` text COLLATE utf8mb4_unicode_ci,
  `ti_location_lat` decimal(10,6) DEFAULT NULL,
  `ti_location_lng` decimal(10,6) DEFAULT NULL,
  `ti_location_radius` int DEFAULT NULL,
  `ti_location_status` tinyint(1) DEFAULT NULL,
  `ti_permalink_slug` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_is_default` tinyint(1) NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  `ti_is_auto_lat_lng` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`ti_location_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_locations`
--

LOCK TABLES `ti_ti_locations` WRITE;
/*!40000 ALTER TABLE `ti_ti_locations` DISABLE KEYS */;
INSERT INTO `ti_ti_locations` VALUES (1,'Default','admin@domain.tld',NULL,'Broad Ln',NULL,'Coventry',NULL,NULL,222,'8765456789',52.415884,-1.603648,NULL,1,'default',1,'2025-09-28 10:42:44','2025-09-28 10:42:44',0);
/*!40000 ALTER TABLE `ti_ti_locations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_mail_layouts`
--

DROP TABLE IF EXISTS `ti_ti_mail_layouts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_mail_layouts` (
  `ti_layout_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_language_id` int NOT NULL,
  `ti_created_at` timestamp NOT NULL,
  `ti_updated_at` timestamp NOT NULL,
  `ti_status` tinyint(1) NOT NULL,
  `ti_code` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_layout` text COLLATE utf8mb4_unicode_ci,
  `ti_plain_layout` text COLLATE utf8mb4_unicode_ci,
  `ti_layout_css` text COLLATE utf8mb4_unicode_ci,
  `ti_is_locked` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`ti_layout_id`),
  UNIQUE KEY `ti_ti_mail_layouts_code_unique` (`ti_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_mail_layouts`
--

LOCK TABLES `ti_ti_mail_layouts` WRITE;
/*!40000 ALTER TABLE `ti_ti_mail_layouts` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_mail_layouts` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_mail_partials`
--

DROP TABLE IF EXISTS `ti_ti_mail_partials`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_mail_partials` (
  `ti_partial_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_code` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_html` text COLLATE utf8mb4_unicode_ci,
  `ti_text` text COLLATE utf8mb4_unicode_ci,
  `ti_is_custom` tinyint(1) NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_partial_id`),
  UNIQUE KEY `ti_ti_mail_partials_code_unique` (`ti_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_mail_partials`
--

LOCK TABLES `ti_ti_mail_partials` WRITE;
/*!40000 ALTER TABLE `ti_ti_mail_partials` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_mail_partials` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_mail_templates`
--

DROP TABLE IF EXISTS `ti_ti_mail_templates`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_mail_templates` (
  `ti_template_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_layout_id` bigint unsigned DEFAULT NULL,
  `ti_code` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_subject` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_body` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_created_at` timestamp NOT NULL,
  `ti_updated_at` timestamp NOT NULL,
  `ti_label` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_is_custom` tinyint(1) DEFAULT NULL,
  `ti_plain_body` text COLLATE utf8mb4_unicode_ci,
  PRIMARY KEY (`ti_template_id`),
  UNIQUE KEY `ti_ti_mail_templates_data_template_id_code_unique` (`ti_layout_id`,`ti_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_mail_templates`
--

LOCK TABLES `ti_ti_mail_templates` WRITE;
/*!40000 ALTER TABLE `ti_ti_mail_templates` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_mail_templates` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_mealtimes`
--

DROP TABLE IF EXISTS `ti_ti_mealtimes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_mealtimes` (
  `ti_mealtime_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_mealtime_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_start_time` time NOT NULL DEFAULT '00:00:00',
  `ti_end_time` time NOT NULL DEFAULT '23:59:59',
  `ti_mealtime_status` tinyint(1) NOT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  `ti_validity` varchar(15) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'daily',
  `ti_start_at` datetime DEFAULT NULL,
  `ti_end_at` datetime DEFAULT NULL,
  `ti_recurring_every` json DEFAULT NULL,
  `ti_recurring_from` time DEFAULT NULL,
  `ti_recurring_to` time DEFAULT NULL,
  PRIMARY KEY (`ti_mealtime_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_mealtimes`
--

LOCK TABLES `ti_ti_mealtimes` WRITE;
/*!40000 ALTER TABLE `ti_ti_mealtimes` DISABLE KEYS */;
INSERT INTO `ti_ti_mealtimes` VALUES (1,'Breakfast','07:00:00','10:00:00',1,'2025-09-28 10:42:44','2025-09-28 10:42:44','daily',NULL,NULL,NULL,NULL,NULL),(2,'Lunch','12:00:00','14:30:00',1,'2025-09-28 10:42:44','2025-09-28 10:42:44','daily',NULL,NULL,NULL,NULL,NULL),(3,'Dinner','18:00:00','20:00:00',1,'2025-09-28 10:42:44','2025-09-28 10:42:44','daily',NULL,NULL,NULL,NULL,NULL);
/*!40000 ALTER TABLE `ti_ti_mealtimes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_media_attachments`
--

DROP TABLE IF EXISTS `ti_ti_media_attachments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_media_attachments` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_disk` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_file_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_mime_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_size` int unsigned NOT NULL,
  `ti_tag` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_attachment_type` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_attachment_id` bigint unsigned DEFAULT NULL,
  `ti_is_public` tinyint(1) NOT NULL DEFAULT '1',
  `ti_custom_properties` text COLLATE utf8mb4_unicode_ci,
  `ti_priority` int unsigned DEFAULT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  KEY `ti_media_attachments_attachment` (`ti_attachment_type`,`ti_attachment_id`),
  KEY `ti_ti_media_attachments_tag_index` (`ti_tag`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_media_attachments`
--

LOCK TABLES `ti_ti_media_attachments` WRITE;
/*!40000 ALTER TABLE `ti_ti_media_attachments` DISABLE KEYS */;
INSERT INTO `ti_ti_media_attachments` VALUES (1,'public','68d92d44b5cfa278340450.png','slide.png','image/jpeg',748127,'images','sliders',1,1,'[]',1,'2025-09-28 10:42:44','2025-09-28 10:42:44');
/*!40000 ALTER TABLE `ti_ti_media_attachments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_menu_categories`
--

DROP TABLE IF EXISTS `ti_ti_menu_categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_menu_categories` (
  `ti_menu_id` int unsigned NOT NULL,
  `ti_category_id` int unsigned NOT NULL,
  UNIQUE KEY `ti_ti_menu_categories_menu_id_category_id_unique` (`ti_menu_id`,`ti_category_id`),
  KEY `ti_ti_menu_categories_menu_id_index` (`ti_menu_id`),
  KEY `ti_ti_menu_categories_category_id_index` (`ti_category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_menu_categories`
--

LOCK TABLES `ti_ti_menu_categories` WRITE;
/*!40000 ALTER TABLE `ti_ti_menu_categories` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_menu_categories` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_menu_item_option_values`
--

DROP TABLE IF EXISTS `ti_ti_menu_item_option_values`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_menu_item_option_values` (
  `ti_menu_option_value_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_menu_option_id` int NOT NULL,
  `ti_option_value_id` int NOT NULL,
  `ti_override_price` decimal(15,4) DEFAULT NULL,
  `ti_priority` int NOT NULL DEFAULT '0',
  `ti_is_default` tinyint(1) DEFAULT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_menu_option_value_id`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_menu_item_option_values`
--

LOCK TABLES `ti_ti_menu_item_option_values` WRITE;
/*!40000 ALTER TABLE `ti_ti_menu_item_option_values` DISABLE KEYS */;
INSERT INTO `ti_ti_menu_item_option_values` VALUES (1,1,9,0.0000,1,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(2,1,10,0.0000,2,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(3,2,7,0.0000,1,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(4,2,8,5.0000,2,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(5,3,4,4.9500,4,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(6,3,5,4.9500,2,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(7,3,6,6.9500,3,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(8,4,7,0.0000,1,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(9,4,8,5.0000,2,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(10,5,4,4.9500,4,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(11,5,5,4.9500,2,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(12,5,6,6.9500,3,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(13,6,7,0.0000,1,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(14,6,8,5.0000,2,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(15,7,7,0.0000,1,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(16,7,8,5.0000,2,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(17,8,4,4.9500,4,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(18,8,5,4.9500,2,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(19,8,6,6.9500,3,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(20,9,9,0.0000,1,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(21,9,10,0.0000,2,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44');
/*!40000 ALTER TABLE `ti_ti_menu_item_option_values` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_menu_item_options`
--

DROP TABLE IF EXISTS `ti_ti_menu_item_options`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_menu_item_options` (
  `ti_menu_option_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_option_id` int NOT NULL,
  `ti_menu_id` int NOT NULL,
  `ti_is_required` tinyint(1) NOT NULL DEFAULT '0',
  `ti_priority` int NOT NULL DEFAULT '0',
  `ti_min_selected` int NOT NULL DEFAULT '0',
  `ti_max_selected` int NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_menu_option_id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_menu_item_options`
--

LOCK TABLES `ti_ti_menu_item_options` WRITE;
/*!40000 ALTER TABLE `ti_ti_menu_item_options` DISABLE KEYS */;
INSERT INTO `ti_ti_menu_item_options` VALUES (1,4,1,0,0,0,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(2,3,2,0,0,0,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(3,2,3,0,0,0,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(4,3,3,0,0,0,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(5,2,4,0,0,0,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(6,3,4,0,0,0,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(7,3,5,0,0,0,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(8,2,10,0,0,0,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(9,4,10,0,0,0,0,'2025-09-28 10:42:44','2025-09-28 10:42:44');
/*!40000 ALTER TABLE `ti_ti_menu_item_options` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_menu_mealtimes`
--

DROP TABLE IF EXISTS `ti_ti_menu_mealtimes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_menu_mealtimes` (
  `ti_menu_id` int unsigned NOT NULL,
  `ti_mealtime_id` int unsigned NOT NULL,
  UNIQUE KEY `ti_ti_menu_mealtimes_menu_id_mealtime_id_unique` (`ti_menu_id`,`ti_mealtime_id`),
  KEY `ti_ti_menu_mealtimes_menu_id_index` (`ti_menu_id`),
  KEY `ti_ti_menu_mealtimes_mealtime_id_index` (`ti_mealtime_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_menu_mealtimes`
--

LOCK TABLES `ti_ti_menu_mealtimes` WRITE;
/*!40000 ALTER TABLE `ti_ti_menu_mealtimes` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_menu_mealtimes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_menu_option_values`
--

DROP TABLE IF EXISTS `ti_ti_menu_option_values`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_menu_option_values` (
  `ti_option_value_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_option_id` int NOT NULL,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_price` decimal(15,4) DEFAULT NULL,
  `ti_priority` int NOT NULL DEFAULT '0',
  PRIMARY KEY (`ti_option_value_id`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_menu_option_values`
--

LOCK TABLES `ti_ti_menu_option_values` WRITE;
/*!40000 ALTER TABLE `ti_ti_menu_option_values` DISABLE KEYS */;
INSERT INTO `ti_ti_menu_option_values` VALUES (1,1,'Peperoni',1.9900,2),(2,1,'Jalapenos',3.9900,1),(3,1,'Sweetcorn',1.9900,3),(4,2,'Meat',4.9500,4),(5,2,'Fish',4.9500,2),(6,2,'Beef',6.9500,3),(7,3,'Small',0.0000,1),(8,3,'Large',5.0000,2),(9,4,'Coke',0.0000,1),(10,4,'Diet Coke',0.0000,2);
/*!40000 ALTER TABLE `ti_ti_menu_option_values` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_menu_options`
--

DROP TABLE IF EXISTS `ti_ti_menu_options`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_menu_options` (
  `ti_option_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_option_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_display_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_priority` int NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_option_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_menu_options`
--

LOCK TABLES `ti_ti_menu_options` WRITE;
/*!40000 ALTER TABLE `ti_ti_menu_options` DISABLE KEYS */;
INSERT INTO `ti_ti_menu_options` VALUES (1,'Toppings','checkbox',0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(2,'Sides','select',0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(3,'Size','radio',0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(4,'Drinks','quantity',0,'2025-09-28 10:42:44','2025-09-28 10:42:44');
/*!40000 ALTER TABLE `ti_ti_menu_options` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_menus`
--

DROP TABLE IF EXISTS `ti_ti_menus`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_menus` (
  `ti_menu_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_menu_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_menu_description` text COLLATE utf8mb4_unicode_ci,
  `ti_menu_price` decimal(15,4) NOT NULL,
  `ti_minimum_qty` int NOT NULL DEFAULT '0',
  `ti_menu_status` tinyint(1) NOT NULL,
  `ti_menu_priority` int NOT NULL DEFAULT '0',
  `ti_order_restriction` text COLLATE utf8mb4_unicode_ci,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_menu_id`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_menus`
--

LOCK TABLES `ti_ti_menus` WRITE;
/*!40000 ALTER TABLE `ti_ti_menus` DISABLE KEYS */;
INSERT INTO `ti_ti_menus` VALUES (1,'Puff-Puff','Traditional Nigerian donut ball, rolled in sugar',4.9900,3,1,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(2,'SCOTCH EGG','Boiled egg wrapped in a ground meat mixture, coated in breadcrumbs, and deep-fried.',2.0000,1,1,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(3,'ATA RICE','Small pieces of beef, goat, stipe, and tendon sautéed in crushed green Jamaican pepper.',12.0000,1,1,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(4,'RICE AND DODO','(plantains) w/chicken, fish, beef or goat',11.9900,1,1,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(5,'Special Shrimp Deluxe','Fresh shrimp sautéed in blended mixture of tomatoes, onion, peppers over choice of rice',12.9900,1,1,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(6,'Whole catfish with rice and vegetables','Whole catfish slow cooked in tomatoes, pepper and onion sauce with seasoning to taste',13.9900,1,1,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(7,'African Salad','With baked beans, egg, tuna, onion, tomatoes , green peas and carrot with your choice of dressing.',8.9900,1,1,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(8,'Seafood Salad','With shrimp, egg and imitation crab meat',5.9900,1,1,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(9,'EBA','Grated cassava',11.9900,1,1,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(10,'AMALA','Yam flour',11.9900,1,1,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(11,'YAM PORRIDGE','in tomatoes sauce',9.9900,1,1,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(12,'Boiled Plantain','w/spinach soup',9.9900,1,1,0,NULL,'2025-09-28 10:42:44','2025-09-28 10:42:44');
/*!40000 ALTER TABLE `ti_ti_menus` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_menus_specials`
--

DROP TABLE IF EXISTS `ti_ti_menus_specials`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_menus_specials` (
  `ti_special_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_menu_id` int NOT NULL DEFAULT '0',
  `ti_start_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `ti_end_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `ti_special_price` decimal(15,4) DEFAULT NULL,
  `ti_special_status` tinyint(1) NOT NULL,
  `ti_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_validity` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_recurring_every` text COLLATE utf8mb4_unicode_ci,
  `ti_recurring_from` time DEFAULT NULL,
  `ti_recurring_to` time DEFAULT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_special_id`),
  UNIQUE KEY `ti_ti_menus_specials_special_id_menu_id_unique` (`ti_special_id`,`ti_menu_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_menus_specials`
--

LOCK TABLES `ti_ti_menus_specials` WRITE;
/*!40000 ALTER TABLE `ti_ti_menus_specials` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_menus_specials` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_migrations`
--

DROP TABLE IF EXISTS `ti_ti_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_migrations` (
  `ti_id` int unsigned NOT NULL AUTO_INCREMENT,
  `ti_migration` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_batch` int NOT NULL,
  PRIMARY KEY (`ti_id`)
) ENGINE=InnoDB AUTO_INCREMENT=153 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_migrations`
--

LOCK TABLES `ti_ti_migrations` WRITE;
/*!40000 ALTER TABLE `ti_ti_migrations` DISABLE KEYS */;
INSERT INTO `ti_ti_migrations` VALUES (1,'2014_10_12_000000_create_users_table',1),(2,'2014_10_12_100000_create_password_resets_table',1),(3,'2019_08_19_000000_create_failed_jobs_table',1),(4,'2019_12_14_000001_create_personal_access_tokens_table',1),(5,'igniter.system::2015_03_25_000001_create_tables',2),(6,'igniter.system::2016_11_29_000300_optimize_tables_columns',2),(7,'igniter.system::2017_04_13_000300_modify_columns_on_users_and_customers_tables',2),(8,'igniter.system::2017_05_08_000300_add_columns',2),(9,'igniter.system::2017_06_11_000300_create_payments_and_payment_logs_table',2),(10,'igniter.system::2017_08_23_000300_create_themes_table',2),(11,'igniter.system::2018_01_23_000300_create_language_translations_table',2),(12,'igniter.system::2018_03_30_000300_create_extension_settings_table',2),(13,'igniter.system::2018_06_12_000300_rename_model_class_names_to_morph_map_custom_names',2),(14,'igniter.system::2018_10_19_000300_create_media_attachments_table',2),(15,'igniter.system::2019_04_16_000300_nullify_customer_id_on_addresses_table',2),(16,'igniter.system::2019_07_01_000300_delete_unused_columns_from_activities_table',2),(17,'igniter.system::2019_07_22_000300_add_user_type_column_to_activities_table',2),(18,'igniter.system::2019_07_30_000300_create_mail_partials_table',2),(19,'igniter.system::2020_02_05_000300_delete_stale_unused_table',2),(20,'igniter.system::2020_04_16_000300_drop_stale_unused_columns',2),(21,'igniter.system::2020_05_24_000300_create_request_logs_table',2),(22,'igniter.system::2021_09_06_010000_add_timestamps_to_tables',2),(23,'igniter.system::2021_10_22_010000_make_primary_key_bigint_all_tables',2),(24,'igniter.system::2022_04_20_000300_add_version_column_to_languages_table',2),(25,'igniter.system::2022_05_14_000300_update_class_view_lang_namespaces',2),(26,'igniter.system::2022_06_30_010000_drop_foreign_key_constraints_on_all_tables',2),(27,'igniter.system::2023_02_24_000300_drop_activities_table',2),(28,'igniter.system::2023_03_05_123125_create_notifications_table',2),(29,'igniter.system::2023_04_23_000300_reduce_column_key_size_language_translations_table',2),(30,'igniter.system::2023_04_24_000300_nullable_layout_id_column_mail_layouts_table',2),(31,'igniter.system::2023_05_20_000300_add_is_default_column_locations_countries_currencies_customer_groups_languages_tables',2),(32,'igniter.system::2025_03_29_164243_remove_deprecated_code_from_mail_layouts',2),(33,'igniter.system::2025_05_04_000300_increase_version_column_length_languages_table',2),(34,'igniter.system::2025_05_11_000300_fix_renamed_mail_templates_table',2),(35,'igniter.admin::2017_08_25_000300_create_location_areas_table',3),(36,'igniter.admin::2017_08_25_000300_create_menu_categories_table',3),(37,'igniter.admin::2018_01_19_000300_add_hash_columns_on_orders_reservations_table',3),(38,'igniter.admin::2018_04_06_000300_drop_unique_on_order_totals_table',3),(39,'igniter.admin::2018_04_12_000300_modify_columns_on_orders_reservations_table',3),(40,'igniter.admin::2018_05_21_000300_drop_redundant_columns_on_kitchen_tables',3),(41,'igniter.admin::2018_05_29_000300_add_columns_on_location_areas_table',3),(42,'igniter.admin::2018_06_12_000300_create_locationables_table',3),(43,'igniter.admin::2018_07_04_000300_create_user_preferences_table',3),(44,'igniter.admin::2018_10_09_000300_auto_increment_on_order_totals_table',3),(45,'igniter.admin::2019_04_09_000300_auto_increment_on_user_preferences_table',3),(46,'igniter.admin::2019_07_02_000300_add_columns_on_menu_specials_table',3),(47,'igniter.admin::2019_07_16_000300_create_reservation_tables_table',3),(48,'igniter.admin::2019_07_21_000300_change_sort_value_ratings_to_config_on_settings_table',3),(49,'igniter.admin::2019_11_08_000300_add_selected_columns_to_menu_options_table',3),(50,'igniter.admin::2020_02_18_000400_create_staffs_groups_and_locations_table',3),(51,'igniter.admin::2020_02_21_000400_create_staff_roles_table',3),(52,'igniter.admin::2020_02_22_000300_remove_add_columns_on_staff_staff_groups_table',3),(53,'igniter.admin::2020_02_25_000300_create_assignable_logs_table',3),(54,'igniter.admin::2020_03_18_000300_add_quantity_column_to_order_menu_options_table',3),(55,'igniter.admin::2020_04_05_000300_create_payment_profiles_table',3),(56,'igniter.admin::2020_04_16_000300_drop_stale_unused_columns',3),(57,'igniter.admin::2020_05_31_000300_drop_more_unused_columns',3),(58,'igniter.admin::2020_06_11_000300_create_menu_mealtimes_table',3),(59,'igniter.admin::2020_08_16_000300_modify_columns_on_tables_reservations_table',3),(60,'igniter.admin::2020_08_18_000300_create_allergens_table',3),(61,'igniter.admin::2020_09_28_000300_add_refund_columns_to_payment_logs_table',3),(62,'igniter.admin::2020_12_13_000300_merge_staffs_locations_into_locationables_table',3),(63,'igniter.admin::2020_12_22_000300_add_priority_column_to_location_areas_table',3),(64,'igniter.admin::2021_01_04_000300_add_update_related_column_to_menu_options_table',3),(65,'igniter.admin::2021_01_04_010000_add_order_time_is_asap_on_orders_table',3),(66,'igniter.admin::2021_04_23_010000_remove_unused_columns',3),(67,'igniter.admin::2021_05_26_010000_alter_order_type_columns',3),(68,'igniter.admin::2021_05_29_010000_add_is_summable_on_order_totals_table',3),(69,'igniter.admin::2021_07_20_010000_add_columns_default_value',3),(70,'igniter.admin::2021_09_03_010000_make_serialize_columns_json',3),(71,'igniter.admin::2021_09_06_010000_add_timestamps_to_tables',3),(72,'igniter.admin::2021_10_22_010000_make_primary_key_bigint_all_tables',3),(73,'igniter.admin::2021_11_28_000300_create_stocks_table',3),(74,'igniter.admin::2022_02_03_000300_rename_allergens_to_ingredients_table',3),(75,'igniter.admin::2022_02_07_010000_add_low_stock_alerted_on_stocks_table',3),(76,'igniter.admin::2022_02_17_000300_merge_staffs_into_users_table',3),(77,'igniter.admin::2022_04_27_000300_create_location_options_table',3),(78,'igniter.admin::2022_05_10_000300_add_primary_key_to_working_hours_table',3),(79,'igniter.admin::2022_06_10_030300_prefix_users_tables_with_admin_table',3),(80,'igniter.admin::2022_06_30_010000_drop_foreign_key_constraints_on_all_tables',3),(81,'igniter.admin::2022_09_03_000300_make_location_options_fields_unique',3),(82,'igniter.admin::2022_10_26_000300_make_code_field_unique_mail_layouts_partials_table',3),(83,'igniter.admin::2022_11_03_003000_merge_menu_item_options_tables',3),(84,'igniter.admin::2023_01_10_000400_add_delivery_comment_orders_table',3),(85,'igniter.admin::2023_05_22_000400_add_invited_at_activated_at_orders_table',3),(86,'igniter.admin::2023_06_06_000400_update_dashboard_widget_properties_on_user_preferences_table',3),(87,'igniter.admin::2023_07_01_000300_create_location_settings',3),(88,'igniter.admin::2023_07_01_000400_copy_location_options_to_settings',3),(89,'igniter.api::2018_10_12_000300_create_resources_table',4),(90,'igniter.api::2020_04_27_000300_update_class_names_api_resources_table',4),(91,'igniter.api::2020_05_18_000300_create_access_tokens_table',4),(92,'igniter.api::2020_11_11_000300_alter_resources_table',4),(93,'igniter.api::2021_11_18_010000_make_primary_key_bigint_all_tables',4),(94,'igniter.api::2023_06_15_010000_drop_controller_resources_table',4),(95,'igniter.automation::2018_10_01_000100_create_all_tables',5),(96,'igniter.automation::2020_11_08_000300_create_task_log_table',5),(97,'igniter.automation::2021_11_18_010000_make_primary_key_bigint_all_tables',5),(98,'igniter.automation::2021_11_18_010300_add_foreign_key_constraints_to_tables',5),(99,'igniter.automation::2022_06_30_010000_drop_foreign_key_constraints',5),(100,'igniter.cart::2017_10_20_000100_create_conditions_settings',6),(101,'igniter.cart::2017_11_20_010000_create_cart_table',6),(102,'igniter.cart::2018_09_20_010000_rename_content_field_on_cart_table',6),(103,'igniter.cart::2025_05_22_010000_make_menu_description_nullable_table',6),(104,'igniter.cart::2025_07_08_010000_add_start_end_date_mealtimes_table',6),(105,'igniter.coupons::2020_09_17_000300_create_coupons_table_or_rename',7),(106,'igniter.coupons::2020_09_18_000300_create_coupon_relations_tables',7),(107,'igniter.coupons::2020_10_15_000300_create_cart_restriction',7),(108,'igniter.coupons::2020_11_01_000300_add_auto_apply_field_on_coupons_table',7),(109,'igniter.coupons::2021_02_22_000300_increase_coupon_code_character_limit',7),(110,'igniter.coupons::2021_05_26_010000_alter_order_restriction_column',7),(111,'igniter.coupons::2021_09_06_010000_add_timestamps_to_coupons',7),(112,'igniter.coupons::2021_11_18_010000_make_primary_key_bigint_all_tables',7),(113,'igniter.coupons::2021_11_18_010300_add_foreign_key_constraints_to_tables',7),(114,'igniter.coupons::2022_06_30_010000_drop_foreign_key_constraints',7),(115,'igniter.coupons::2023_06_03_010000_set_nullable_columns',7),(116,'igniter.coupons::2023_09_28_010000_create_coupon_customer_groups_tables',7),(117,'igniter.coupons::2023_10_19_010000_change_is_limited_to_cart_item_to_apply_coupon_on_enum',7),(118,'igniter.frontend::2018_01_28_000300_create_subscribers_table',8),(119,'igniter.frontend::2018_06_28_000300_create_banners_table',8),(120,'igniter.frontend::2019_11_02_000300_create_sliders_table',8),(121,'igniter.frontend::2021_10_20_000300_rename_banners_table',8),(122,'igniter.frontend::2021_11_18_010000_make_primary_key_bigint_all_tables',8),(123,'igniter.frontend::2021_11_18_010300_add_foreign_key_constraints_to_tables',8),(124,'igniter.frontend::2022_06_30_010000_drop_foreign_key_constraints',8),(125,'igniter.frontend::2024_02_28_010000_add_code_banners_table',8),(126,'igniter.local::2020_09_17_000300_create_reviews_table_or_rename',9),(127,'igniter.local::2020_12_10_000300_update_reviews_table',9),(128,'igniter.local::2021_01_02_000300_add_last_location_area_customers_table',9),(129,'igniter.local::2021_09_06_010000_add_timestamps_to_reviews',9),(130,'igniter.local::2021_11_18_010000_make_primary_key_bigint_all_tables',9),(131,'igniter.local::2024_06_04_010000_rename_sale_type_sale_id_reviews',9),(132,'igniter.pages::2018_06_28_000300_create_pages_table',10),(133,'igniter.pages::2019_11_28_000300_create_menus_table',10),(134,'igniter.pages::2019_11_28_000400_alter_columns_on_pages_table',10),(135,'igniter.pages::2021_03_31_000300_seed_menus_table',10),(136,'igniter.pages::2021_09_06_010000_add_timestamps_to_pages',10),(137,'igniter.pages::2021_10_20_010000_add_foreign_key_constraints_to_tables',10),(138,'igniter.pages::2022_09_16_010000_change_page_content_to_medium_text',10),(139,'igniter.pages::2023_01_28_010000_make_page_id_incremental',10),(140,'igniter.payregister::2021_05_08_000300_seed_default_payment_gateways',11),(141,'igniter.reservation::2022_09_15_000300_create_dining_areas_sections_tables_add_columns_table',12),(142,'igniter.reservation::2023_07_01_000500_copy_location_options_to_settings',12),(143,'igniter.reservation::2025_03_29_164012_remove_table_id_foreign_key',12),(144,'igniter.reservation::2025_04_03_164012_make_telephone_on_reservations_nullable',12),(145,'igniter.reservation::2025_05_15_164012_make_telephone_on_reservations_string',12),(146,'igniter.reservation::2025_08_30_164012_make_status_id_on_reservations_integer',12),(147,'igniter.socialite::2018_10_11_211028_create_socialite_providers_table',13),(148,'igniter.socialite::2022_02_04_211028_add_user_type_column_socialite_providers_table',13),(149,'igniter.socialite::2022_06_14_211028_increase_string_length',13),(150,'igniter.user::2024_05_30_000400_add_user_id_assignable_logs',14),(151,'igniter.user::2025_04_04_000400_make_password_nullable_on_admin_users_customers',14),(152,'igniter.user::2025_06_01_000400_add_telephone_column_on_users',14);
/*!40000 ALTER TABLE `ti_ti_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_notifications`
--

DROP TABLE IF EXISTS `ti_ti_notifications`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_notifications` (
  `ti_id` char(36) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_notifiable_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_notifiable_id` bigint unsigned NOT NULL,
  `ti_data` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_read_at` timestamp NULL DEFAULT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  KEY `ti_notifications_notifiable` (`ti_notifiable_type`,`ti_notifiable_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_notifications`
--

LOCK TABLES `ti_ti_notifications` WRITE;
/*!40000 ALTER TABLE `ti_ti_notifications` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_notifications` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_order_menu_options`
--

DROP TABLE IF EXISTS `ti_ti_order_menu_options`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_order_menu_options` (
  `ti_order_option_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_order_id` int NOT NULL,
  `ti_order_option_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_order_option_price` decimal(15,4) DEFAULT NULL,
  `ti_order_menu_id` int NOT NULL,
  `ti_menu_option_id` int NOT NULL,
  `ti_menu_option_value_id` int NOT NULL,
  `ti_quantity` int DEFAULT '1',
  PRIMARY KEY (`ti_order_option_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_order_menu_options`
--

LOCK TABLES `ti_ti_order_menu_options` WRITE;
/*!40000 ALTER TABLE `ti_ti_order_menu_options` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_order_menu_options` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_order_menus`
--

DROP TABLE IF EXISTS `ti_ti_order_menus`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_order_menus` (
  `ti_order_menu_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_order_id` int NOT NULL,
  `ti_menu_id` int NOT NULL,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_quantity` int NOT NULL,
  `ti_price` decimal(15,4) DEFAULT NULL,
  `ti_subtotal` decimal(15,4) DEFAULT NULL,
  `ti_option_values` text COLLATE utf8mb4_unicode_ci,
  `ti_comment` text COLLATE utf8mb4_unicode_ci,
  PRIMARY KEY (`ti_order_menu_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_order_menus`
--

LOCK TABLES `ti_ti_order_menus` WRITE;
/*!40000 ALTER TABLE `ti_ti_order_menus` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_order_menus` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_order_totals`
--

DROP TABLE IF EXISTS `ti_ti_order_totals`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_order_totals` (
  `ti_order_total_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_order_id` int unsigned NOT NULL,
  `ti_code` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_title` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_value` decimal(15,4) NOT NULL,
  `ti_priority` tinyint(1) NOT NULL DEFAULT '0',
  `ti_is_summable` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`ti_order_total_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_order_totals`
--

LOCK TABLES `ti_ti_order_totals` WRITE;
/*!40000 ALTER TABLE `ti_ti_order_totals` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_order_totals` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_orders`
--

DROP TABLE IF EXISTS `ti_ti_orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_orders` (
  `ti_order_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_customer_id` int DEFAULT NULL,
  `ti_first_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_last_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_email` varchar(96) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_telephone` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_location_id` int NOT NULL,
  `ti_address_id` int DEFAULT NULL,
  `ti_cart` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_total_items` int NOT NULL,
  `ti_comment` text COLLATE utf8mb4_unicode_ci,
  `ti_payment` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_order_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_created_at` timestamp NOT NULL,
  `ti_updated_at` timestamp NOT NULL,
  `ti_order_time` time NOT NULL,
  `ti_order_date` date NOT NULL,
  `ti_order_total` decimal(15,4) DEFAULT NULL,
  `ti_status_id` int NOT NULL,
  `ti_ip_address` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_user_agent` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_assignee_id` int DEFAULT NULL,
  `ti_assignee_group_id` int unsigned DEFAULT NULL,
  `ti_invoice_prefix` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_invoice_date` datetime DEFAULT NULL,
  `ti_hash` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_processed` tinyint(1) DEFAULT NULL,
  `ti_status_updated_at` datetime DEFAULT NULL,
  `ti_assignee_updated_at` datetime DEFAULT NULL,
  `ti_order_time_is_asap` tinyint(1) NOT NULL DEFAULT '0',
  `ti_delivery_comment` text COLLATE utf8mb4_unicode_ci,
  PRIMARY KEY (`ti_order_id`),
  KEY `ti_ti_orders_hash_index` (`ti_hash`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_orders`
--

LOCK TABLES `ti_ti_orders` WRITE;
/*!40000 ALTER TABLE `ti_ti_orders` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_orders` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_pages`
--

DROP TABLE IF EXISTS `ti_ti_pages`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_pages` (
  `ti_page_id` int NOT NULL AUTO_INCREMENT,
  `ti_language_id` bigint unsigned NOT NULL,
  `ti_title` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_content` mediumtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_meta_description` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_meta_keywords` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_created_at` timestamp NOT NULL,
  `ti_updated_at` timestamp NOT NULL,
  `ti_status` tinyint(1) NOT NULL,
  `ti_permalink_slug` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_layout` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_metadata` mediumtext COLLATE utf8mb4_unicode_ci,
  `ti_priority` int DEFAULT NULL,
  PRIMARY KEY (`ti_page_id`),
  KEY `ti_ti_pages_language_id_foreign` (`ti_language_id`),
  CONSTRAINT `ti_ti_pages_language_id_foreign` FOREIGN KEY (`ti_language_id`) REFERENCES `ti_ti_languages` (`ti_language_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_pages`
--

LOCK TABLES `ti_ti_pages` WRITE;
/*!40000 ALTER TABLE `ti_ti_pages` DISABLE KEYS */;
INSERT INTO `ti_ti_pages` VALUES (1,1,'About Us','Lorem ipsum dolor sit amet, consectetur adipiscing elit.','','','2025-09-28 10:42:45','2025-09-28 10:42:45',1,'about-us','static','{\"navigation\":\"0\"}',NULL),(2,1,'Policy','Lorem ipsum dolor sit amet, consectetur adipiscing elit.','','','2025-09-28 10:42:45','2025-09-28 10:42:45',1,'policy','static','{\"navigation\":\"0\"}',NULL),(3,1,'Terms and Conditions','Lorem ipsum dolor sit amet, consectetur adipiscing elit.','','','2025-09-28 10:42:45','2025-09-28 10:42:45',1,'terms-and-conditions','static','{\"navigation\":\"0\"}',NULL);
/*!40000 ALTER TABLE `ti_ti_pages` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_password_resets`
--

DROP TABLE IF EXISTS `ti_ti_password_resets`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_password_resets` (
  `ti_email` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_token` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  KEY `ti_ti_password_resets_email_index` (`ti_email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_password_resets`
--

LOCK TABLES `ti_ti_password_resets` WRITE;
/*!40000 ALTER TABLE `ti_ti_password_resets` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_password_resets` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_payment_logs`
--

DROP TABLE IF EXISTS `ti_ti_payment_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_payment_logs` (
  `ti_payment_log_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_order_id` int NOT NULL,
  `ti_payment_name` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_message` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_request` text COLLATE utf8mb4_unicode_ci,
  `ti_response` text COLLATE utf8mb4_unicode_ci,
  `ti_is_success` tinyint(1) NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NOT NULL,
  `ti_updated_at` timestamp NOT NULL,
  `ti_payment_code` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_is_refundable` tinyint(1) NOT NULL DEFAULT '0',
  `ti_refunded_at` datetime DEFAULT NULL,
  PRIMARY KEY (`ti_payment_log_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_payment_logs`
--

LOCK TABLES `ti_ti_payment_logs` WRITE;
/*!40000 ALTER TABLE `ti_ti_payment_logs` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_payment_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_payment_profiles`
--

DROP TABLE IF EXISTS `ti_ti_payment_profiles`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_payment_profiles` (
  `ti_payment_profile_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_customer_id` int unsigned DEFAULT NULL,
  `ti_payment_id` int unsigned DEFAULT NULL,
  `ti_card_brand` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_card_last4` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_profile_data` text COLLATE utf8mb4_unicode_ci,
  `ti_is_primary` tinyint(1) NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_payment_profile_id`),
  KEY `ti_ti_payment_profiles_customer_id_index` (`ti_customer_id`),
  KEY `ti_ti_payment_profiles_payment_id_index` (`ti_payment_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_payment_profiles`
--

LOCK TABLES `ti_ti_payment_profiles` WRITE;
/*!40000 ALTER TABLE `ti_ti_payment_profiles` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_payment_profiles` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_payments`
--

DROP TABLE IF EXISTS `ti_ti_payments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_payments` (
  `ti_payment_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_code` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_class_name` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_description` text COLLATE utf8mb4_unicode_ci,
  `ti_data` json NOT NULL,
  `ti_status` tinyint(1) NOT NULL DEFAULT '0',
  `ti_is_default` tinyint(1) NOT NULL DEFAULT '0',
  `ti_priority` int NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NOT NULL,
  `ti_updated_at` timestamp NOT NULL,
  PRIMARY KEY (`ti_payment_id`),
  UNIQUE KEY `ti_ti_payments_code_unique` (`ti_code`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_payments`
--

LOCK TABLES `ti_ti_payments` WRITE;
/*!40000 ALTER TABLE `ti_ti_payments` DISABLE KEYS */;
INSERT INTO `ti_ti_payments` VALUES (1,'Cash On Delivery','cod','Igniter\\PayRegister\\Payments\\Cod','Pay with cash when you pick up your order or when is delivered','[]',1,1,1,'2025-09-28 10:42:45','2025-09-28 10:42:45'),(2,'PayPal Express','paypalexpress','Igniter\\PayRegister\\Payments\\PaypalExpress','Securely pay using your PayPal account','[]',0,0,2,'2025-09-28 10:42:45','2025-09-28 10:42:45'),(3,'Authorize.Net (AIM)','authorizenetaim','Igniter\\PayRegister\\Payments\\AuthorizeNetAim','Pay with your credit card via Authorize.Net','[]',0,0,3,'2025-09-28 10:42:45','2025-09-28 10:42:45'),(4,'Stripe Payment','stripe','Igniter\\PayRegister\\Payments\\Stripe','Pay with your credit card using Stripe','[]',0,0,4,'2025-09-28 10:42:45','2025-09-28 10:42:45'),(5,'Mollie Payment','mollie','Igniter\\PayRegister\\Payments\\Mollie','Pay with your credit card through Mollie','[]',0,0,5,'2025-09-28 10:42:45','2025-09-28 10:42:45'),(6,'Square Payment','square','Igniter\\PayRegister\\Payments\\Square','Pay with your credit card using Square','[]',0,0,6,'2025-09-28 10:42:45','2025-09-28 10:42:45');
/*!40000 ALTER TABLE `ti_ti_payments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_personal_access_tokens`
--

DROP TABLE IF EXISTS `ti_ti_personal_access_tokens`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_personal_access_tokens` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_tokenable_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_tokenable_id` bigint unsigned NOT NULL,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_token` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_abilities` text COLLATE utf8mb4_unicode_ci,
  `ti_last_used_at` timestamp NULL DEFAULT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  UNIQUE KEY `ti_ti_personal_access_tokens_token_unique` (`ti_token`),
  KEY `ti_ti_personal_access_tokens_tokenable_type_tokenable_id_index` (`ti_tokenable_type`,`ti_tokenable_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_personal_access_tokens`
--

LOCK TABLES `ti_ti_personal_access_tokens` WRITE;
/*!40000 ALTER TABLE `ti_ti_personal_access_tokens` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_personal_access_tokens` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_request_logs`
--

DROP TABLE IF EXISTS `ti_ti_request_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_request_logs` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_url` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_status_code` int DEFAULT NULL,
  `ti_referrer` text COLLATE utf8mb4_unicode_ci,
  `ti_count` int NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_request_logs`
--

LOCK TABLES `ti_ti_request_logs` WRITE;
/*!40000 ALTER TABLE `ti_ti_request_logs` DISABLE KEYS */;
INSERT INTO `ti_ti_request_logs` VALUES (1,'http://127.0.0.1:8000/storage/media/attachments/public/68d/92d/44b/thumb_1_0_0_contain_6789e440.png',404,'[\"http:\\/\\/127.0.0.1:8000\\/\"]',18,'2025-09-28 11:45:20','2025-09-28 11:56:08'),(2,'http://127.0.0.1:8000/favicon.ico',404,'[\"http:\\/\\/127.0.0.1:8000\\/\"]',1,'2025-09-28 11:57:48','2025-09-28 11:57:48');
/*!40000 ALTER TABLE `ti_ti_request_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_reservation_tables`
--

DROP TABLE IF EXISTS `ti_ti_reservation_tables`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_reservation_tables` (
  `ti_reservation_id` int unsigned NOT NULL,
  `ti_dining_table_id` bigint unsigned DEFAULT NULL,
  `ti_table_id` int unsigned NOT NULL,
  UNIQUE KEY `ti_reservation_dining_table_unique` (`ti_reservation_id`,`ti_dining_table_id`),
  KEY `ti_reservation_id_index` (`ti_reservation_id`),
  KEY `ti_table_id_index` (`ti_table_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_reservation_tables`
--

LOCK TABLES `ti_ti_reservation_tables` WRITE;
/*!40000 ALTER TABLE `ti_ti_reservation_tables` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_reservation_tables` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_reservations`
--

DROP TABLE IF EXISTS `ti_ti_reservations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_reservations` (
  `ti_reservation_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_location_id` int NOT NULL,
  `ti_table_id` int NOT NULL,
  `ti_guest_num` int NOT NULL,
  `ti_occasion_id` int DEFAULT NULL,
  `ti_customer_id` int DEFAULT NULL,
  `ti_first_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_last_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_email` varchar(96) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_telephone` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_comment` text COLLATE utf8mb4_unicode_ci,
  `ti_reserve_time` time NOT NULL,
  `ti_reserve_date` date NOT NULL,
  `ti_created_at` timestamp NOT NULL,
  `ti_updated_at` timestamp NOT NULL,
  `ti_assignee_id` int DEFAULT NULL,
  `ti_assignee_group_id` int unsigned DEFAULT NULL,
  `ti_notify` tinyint(1) DEFAULT NULL,
  `ti_ip_address` varchar(40) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_user_agent` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_status_id` bigint unsigned DEFAULT NULL,
  `ti_hash` varchar(40) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_duration` int DEFAULT NULL,
  `ti_processed` tinyint(1) DEFAULT NULL,
  `ti_status_updated_at` datetime DEFAULT NULL,
  `ti_assignee_updated_at` datetime DEFAULT NULL,
  PRIMARY KEY (`ti_reservation_id`),
  KEY `ti_ti_reservations_location_id_table_id_index` (`ti_location_id`,`ti_table_id`),
  KEY `ti_ti_reservations_hash_index` (`ti_hash`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_reservations`
--

LOCK TABLES `ti_ti_reservations` WRITE;
/*!40000 ALTER TABLE `ti_ti_reservations` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_reservations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_settings`
--

DROP TABLE IF EXISTS `ti_ti_settings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_settings` (
  `ti_setting_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_sort` varchar(45) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_item` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_value` text COLLATE utf8mb4_unicode_ci,
  `ti_serialized` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`ti_setting_id`),
  UNIQUE KEY `ti_ti_settings_sort_item_unique` (`ti_sort`,`ti_item`)
) ENGINE=InnoDB AUTO_INCREMENT=37 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_settings`
--

LOCK TABLES `ti_ti_settings` WRITE;
/*!40000 ALTER TABLE `ti_ti_settings` DISABLE KEYS */;
INSERT INTO `ti_ti_settings` VALUES (1,'config','site_logo','no_photo.png',NULL),(2,'config','timezone','Europe/London',NULL),(3,'config','detect_language','0',NULL),(4,'prefs','supported_languages','a:1:{i:0;s:2:\"en\";}',NULL),(5,'config','allow_registration','1',NULL),(6,'config','customer_group_id','11',NULL),(7,'config','registration_email','a:1:{i:0;s:8:\"customer\";}',NULL),(8,'config','order_email','a:2:{i:0;s:8:\"customer\";i:1;s:5:\"admin\";}',NULL),(9,'config','reservation_email','a:2:{i:0;s:8:\"customer\";i:1;s:5:\"admin\";}',NULL),(10,'config','maps_api_key','',NULL),(11,'config','distance_unit','mi',NULL),(12,'config','location_order','0',NULL),(13,'config','location_order_email','0',NULL),(14,'config','location_reserve_email','0',NULL),(15,'config','default_order_status','1',NULL),(16,'config','processing_order_status','a:3:{i:0;s:1:\"2\";i:1;s:1:\"3\";i:2;s:1:\"4\";}',NULL),(17,'config','completed_order_status','a:1:{i:0;s:1:\"5\";}',NULL),(18,'config','guest_order','1',NULL),(19,'config','default_reservation_status','8',NULL),(20,'config','confirmed_reservation_status','6',NULL),(21,'config','canceled_order_status','9',NULL),(22,'config','canceled_reservation_status','7',NULL),(23,'config','tax_mode','0',NULL),(24,'config','invoice_prefix','INV-{year}-00',NULL),(25,'config','protocol','log',NULL),(26,'config','smtp_host','smtp.mailgun.org',NULL),(27,'config','smtp_port','587',NULL),(28,'config','smtp_user','',NULL),(29,'config','smtp_pass','',NULL),(30,'config','log_threshold','1',NULL),(31,'config','permalink','1',NULL),(32,'config','maintenance_mode','0',NULL),(33,'config','maintenance_message','Site is under maintenance. Please check back later.',NULL),(34,'config','cache_mode','0',NULL),(35,'config','cache_time','0',NULL),(36,'prefs','default_themes','a:1:{s:4:\"main\";s:4:\"demo\";}',NULL);
/*!40000 ALTER TABLE `ti_ti_settings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_status_history`
--

DROP TABLE IF EXISTS `ti_ti_status_history`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_status_history` (
  `ti_status_history_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_object_id` int NOT NULL,
  `ti_object_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_user_id` int DEFAULT NULL,
  `ti_status_id` int NOT NULL,
  `ti_notify` tinyint(1) DEFAULT NULL,
  `ti_comment` text COLLATE utf8mb4_unicode_ci,
  `ti_created_at` timestamp NOT NULL,
  `ti_updated_at` timestamp NOT NULL,
  PRIMARY KEY (`ti_status_history_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_status_history`
--

LOCK TABLES `ti_ti_status_history` WRITE;
/*!40000 ALTER TABLE `ti_ti_status_history` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_status_history` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_statuses`
--

DROP TABLE IF EXISTS `ti_ti_statuses`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_statuses` (
  `ti_status_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_status_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_status_comment` text COLLATE utf8mb4_unicode_ci,
  `ti_notify_customer` tinyint(1) DEFAULT NULL,
  `ti_status_for` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_status_color` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_status_id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_statuses`
--

LOCK TABLES `ti_ti_statuses` WRITE;
/*!40000 ALTER TABLE `ti_ti_statuses` DISABLE KEYS */;
INSERT INTO `ti_ti_statuses` VALUES (1,'Received','Your order has been received.',1,'order','#686663','2025-09-28 10:42:44','2025-09-28 10:42:44'),(2,'Pending','Your order is pending',1,'order','#f0ad4e','2025-09-28 10:42:44','2025-09-28 10:42:44'),(3,'Preparation','Your order is in the kitchen',1,'order','#00c0ef','2025-09-28 10:42:44','2025-09-28 10:42:44'),(4,'Delivery','Your order will be with you shortly.',0,'order','#00a65a','2025-09-28 10:42:44','2025-09-28 10:42:44'),(5,'Completed','',0,'order','#00a65a','2025-09-28 10:42:44','2025-09-28 10:42:44'),(6,'Confirmed','Your table reservation has been confirmed.',0,'reservation','#00a65a','2025-09-28 10:42:44','2025-09-28 10:42:44'),(7,'Canceled','Your table reservation has been canceled.',0,'reservation','#dd4b39','2025-09-28 10:42:44','2025-09-28 10:42:44'),(8,'Pending','Your table reservation is pending.',1,'reservation','','2025-09-28 10:42:44','2025-09-28 10:42:44'),(9,'Canceled','',0,'order','#ea0b29','2025-09-28 10:42:44','2025-09-28 10:42:44');
/*!40000 ALTER TABLE `ti_ti_statuses` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_stock_history`
--

DROP TABLE IF EXISTS `ti_ti_stock_history`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_stock_history` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_stock_id` bigint unsigned NOT NULL,
  `ti_user_id` bigint unsigned DEFAULT NULL,
  `ti_order_id` bigint unsigned DEFAULT NULL,
  `ti_state` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_quantity` bigint NOT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  KEY `ti_ti_stock_history_stock_id_foreign` (`ti_stock_id`),
  KEY `ti_ti_stock_history_order_id_foreign` (`ti_order_id`),
  CONSTRAINT `ti_ti_stock_history_order_id_foreign` FOREIGN KEY (`ti_order_id`) REFERENCES `ti_ti_orders` (`ti_order_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `ti_ti_stock_history_stock_id_foreign` FOREIGN KEY (`ti_stock_id`) REFERENCES `ti_ti_stocks` (`ti_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_stock_history`
--

LOCK TABLES `ti_ti_stock_history` WRITE;
/*!40000 ALTER TABLE `ti_ti_stock_history` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_stock_history` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_stocks`
--

DROP TABLE IF EXISTS `ti_ti_stocks`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_stocks` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_location_id` bigint unsigned NOT NULL,
  `ti_stockable_id` bigint unsigned NOT NULL,
  `ti_stockable_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_quantity` bigint DEFAULT NULL,
  `ti_low_stock_alert` tinyint(1) NOT NULL DEFAULT '0',
  `ti_low_stock_threshold` int NOT NULL DEFAULT '0',
  `ti_is_tracked` tinyint(1) NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  `ti_low_stock_alert_sent` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`ti_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_stocks`
--

LOCK TABLES `ti_ti_stocks` WRITE;
/*!40000 ALTER TABLE `ti_ti_stocks` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_stocks` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_tables`
--

DROP TABLE IF EXISTS `ti_ti_tables`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_tables` (
  `ti_table_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_table_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_min_capacity` int NOT NULL,
  `ti_max_capacity` int NOT NULL,
  `ti_table_status` tinyint(1) NOT NULL,
  `ti_extra_capacity` int NOT NULL DEFAULT '0',
  `ti_is_joinable` tinyint(1) NOT NULL DEFAULT '1',
  `ti_priority` int NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_table_id`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_tables`
--

LOCK TABLES `ti_ti_tables` WRITE;
/*!40000 ALTER TABLE `ti_ti_tables` DISABLE KEYS */;
INSERT INTO `ti_ti_tables` VALUES (1,'Table 1',3,10,1,0,1,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(2,'Table 2',4,8,1,0,1,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(3,'Table 3',5,6,1,0,1,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(4,'Table 4',4,10,1,0,1,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(5,'Table 5',3,8,1,0,1,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(6,'Table 6',5,11,1,0,1,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(7,'Table 7',2,8,1,0,1,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(8,'Table 8',4,7,1,0,1,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(9,'Table 9',2,8,1,0,1,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(10,'Table 10',2,6,1,0,1,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(11,'Table 11',2,7,1,0,1,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(12,'Table 12',4,6,1,0,1,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(13,'Table 13',3,7,1,0,1,0,'2025-09-28 10:42:44','2025-09-28 10:42:44'),(14,'Table 14',4,9,1,0,1,0,'2025-09-28 10:42:44','2025-09-28 10:42:44');
/*!40000 ALTER TABLE `ti_ti_tables` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_themes`
--

DROP TABLE IF EXISTS `ti_ti_themes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_themes` (
  `ti_theme_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_code` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_description` text COLLATE utf8mb4_unicode_ci,
  `ti_version` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT '0.0.1',
  `ti_data` json NOT NULL,
  `ti_status` tinyint(1) NOT NULL DEFAULT '0',
  `ti_is_default` tinyint(1) NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_theme_id`),
  UNIQUE KEY `ti_ti_themes_code_unique` (`ti_code`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_themes`
--

LOCK TABLES `ti_ti_themes` WRITE;
/*!40000 ALTER TABLE `ti_ti_themes` DISABLE KEYS */;
INSERT INTO `ti_ti_themes` VALUES (1,'','igniter-orange',NULL,'0.0.1','null',0,0,NULL,NULL);
/*!40000 ALTER TABLE `ti_ti_themes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_users`
--

DROP TABLE IF EXISTS `ti_ti_users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_users` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_email` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_email_verified_at` timestamp NULL DEFAULT NULL,
  `ti_password` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_remember_token` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`),
  UNIQUE KEY `ti_ti_users_email_unique` (`ti_email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_users`
--

LOCK TABLES `ti_ti_users` WRITE;
/*!40000 ALTER TABLE `ti_ti_users` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ti_ti_working_hours`
--

DROP TABLE IF EXISTS `ti_ti_working_hours`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ti_ti_working_hours` (
  `ti_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `ti_location_id` bigint unsigned NOT NULL,
  `ti_type` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ti_weekday` int NOT NULL,
  `ti_opening_time` time NOT NULL,
  `ti_closing_time` time NOT NULL,
  `ti_status` tinyint(1) NOT NULL DEFAULT '0',
  `ti_created_at` timestamp NULL DEFAULT NULL,
  `ti_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`ti_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ti_ti_working_hours`
--

LOCK TABLES `ti_ti_working_hours` WRITE;
/*!40000 ALTER TABLE `ti_ti_working_hours` DISABLE KEYS */;
/*!40000 ALTER TABLE `ti_ti_working_hours` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-09-28 17:12:46
