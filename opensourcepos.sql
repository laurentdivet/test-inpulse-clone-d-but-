-- MySQL dump 10.13  Distrib 9.4.0, for macos14.7 (x86_64)
--
-- Host: localhost    Database: opensourcepos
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
-- Table structure for table `osp_ospos_app_config`
--

DROP TABLE IF EXISTS `osp_ospos_app_config`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_app_config` (
  `osp_key` varchar(50) NOT NULL,
  `osp_value` varchar(500) NOT NULL,
  PRIMARY KEY (`osp_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_app_config`
--

LOCK TABLES `osp_ospos_app_config` WRITE;
/*!40000 ALTER TABLE `osp_ospos_app_config` DISABLE KEYS */;
INSERT INTO `osp_ospos_app_config` VALUES ('address','123 Nowhere street'),('barcode_content','id'),('barcode_first_row','category'),('barcode_font','Arial'),('barcode_font_size','10'),('barcode_generate_if_empty','0'),('barcode_height','50'),('barcode_num_in_row','2'),('barcode_page_cellspacing','20'),('barcode_page_width','100'),('barcode_quality','100'),('barcode_second_row','item_code'),('barcode_third_row','unit_price'),('barcode_type','Code39'),('barcode_width','250'),('company','Open Source Point of Sale'),('company_logo',''),('country_codes','us'),('currency_decimals','2'),('currency_symbol','$'),('dateformat','m/d/Y'),('default_sales_discount','0'),('default_tax_rate','8'),('email','changeme@example.com'),('fax',''),('invoice_default_comments','This is a default comment'),('invoice_email_message','Dear $CU, In attachment the receipt for sale $INV'),('invoice_enable','1'),('language','english'),('language_code','en'),('lines_per_page','25'),('mailpath','/usr/sbin/sendmail'),('msg_msg',''),('msg_pwd',''),('msg_src',''),('msg_uid',''),('notify_horizontal_position','center'),('notify_vertical_position','bottom'),('number_locale','en_US'),('payment_options_order','cashdebitcredit'),('phone','555-555-5555'),('print_bottom_margin','0'),('print_footer','0'),('print_header','0'),('print_left_margin','0'),('print_right_margin','0'),('print_silently','1'),('print_top_margin','0'),('protocol','mail'),('quantity_decimals','0'),('receipt_show_description','1'),('receipt_show_serialnumber','1'),('receipt_show_taxes','0'),('receipt_show_total_discount','1'),('receipt_template','receipt_default'),('recv_invoice_format','$CO'),('return_policy','Test'),('sales_invoice_format','$CO'),('smtp_crypto','ssl'),('smtp_port','465'),('smtp_timeout','5'),('statistics','1'),('tax_decimals','2'),('tax_included','0'),('theme','flatly'),('thousands_separator','1'),('timeformat','H:i:s'),('timezone','America/New_York'),('website','');
/*!40000 ALTER TABLE `osp_ospos_app_config` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_customers`
--

DROP TABLE IF EXISTS `osp_ospos_customers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_customers` (
  `osp_person_id` int NOT NULL,
  `osp_company_name` varchar(255) DEFAULT NULL,
  `osp_account_number` varchar(255) DEFAULT NULL,
  `osp_taxable` int NOT NULL DEFAULT '1',
  `osp_discount_percent` decimal(15,2) NOT NULL DEFAULT '0.00',
  `osp_deleted` int NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp_person_id`),
  UNIQUE KEY `osp_account_number` (`osp_account_number`),
  CONSTRAINT `osp_ospos_customers_ibfk_1` FOREIGN KEY (`osp_person_id`) REFERENCES `osp_ospos_people` (`osp_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_customers`
--

LOCK TABLES `osp_ospos_customers` WRITE;
/*!40000 ALTER TABLE `osp_ospos_customers` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_customers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_employees`
--

DROP TABLE IF EXISTS `osp_ospos_employees`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_employees` (
  `osp_username` varchar(255) NOT NULL,
  `osp_password` varchar(255) NOT NULL,
  `osp_person_id` int NOT NULL,
  `osp_deleted` int NOT NULL DEFAULT '0',
  `osp_hash_version` int NOT NULL DEFAULT '2',
  PRIMARY KEY (`osp_person_id`),
  UNIQUE KEY `osp_username` (`osp_username`),
  CONSTRAINT `osp_ospos_employees_ibfk_1` FOREIGN KEY (`osp_person_id`) REFERENCES `osp_ospos_people` (`osp_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_employees`
--

LOCK TABLES `osp_ospos_employees` WRITE;
/*!40000 ALTER TABLE `osp_ospos_employees` DISABLE KEYS */;
INSERT INTO `osp_ospos_employees` VALUES ('admin','$2y$10$vJBSMlD02EC7ENSrKfVQXuvq9tNRHMtcOA8MSK2NYS748HHWm.gcG',1,0,2);
/*!40000 ALTER TABLE `osp_ospos_employees` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_giftcards`
--

DROP TABLE IF EXISTS `osp_ospos_giftcards`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_giftcards` (
  `osp_record_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `osp_giftcard_id` int NOT NULL AUTO_INCREMENT,
  `osp_giftcard_number` int NOT NULL,
  `osp_value` decimal(15,2) NOT NULL,
  `osp_deleted` int NOT NULL DEFAULT '0',
  `osp_person_id` int DEFAULT NULL,
  PRIMARY KEY (`osp_giftcard_id`),
  UNIQUE KEY `osp_giftcard_number` (`osp_giftcard_number`),
  KEY `osp_person_id` (`osp_person_id`),
  CONSTRAINT `osp_ospos_giftcards_ibfk_1` FOREIGN KEY (`osp_person_id`) REFERENCES `osp_ospos_people` (`osp_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_giftcards`
--

LOCK TABLES `osp_ospos_giftcards` WRITE;
/*!40000 ALTER TABLE `osp_ospos_giftcards` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_giftcards` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_grants`
--

DROP TABLE IF EXISTS `osp_ospos_grants`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_grants` (
  `osp_permission_id` varchar(255) NOT NULL,
  `osp_person_id` int NOT NULL,
  PRIMARY KEY (`osp_permission_id`,`osp_person_id`),
  KEY `osp_ospos_grants_ibfk_2` (`osp_person_id`),
  CONSTRAINT `osp_ospos_grants_ibfk_1` FOREIGN KEY (`osp_permission_id`) REFERENCES `osp_ospos_permissions` (`osp_permission_id`) ON DELETE CASCADE,
  CONSTRAINT `osp_ospos_grants_ibfk_2` FOREIGN KEY (`osp_person_id`) REFERENCES `osp_ospos_employees` (`osp_person_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_grants`
--

LOCK TABLES `osp_ospos_grants` WRITE;
/*!40000 ALTER TABLE `osp_ospos_grants` DISABLE KEYS */;
INSERT INTO `osp_ospos_grants` VALUES ('config',1),('customers',1),('employees',1),('giftcards',1),('items',1),('items_stock',1),('item_kits',1),('messages',1),('receivings',1),('receivings_stock',1),('reports',1),('reports_categories',1),('reports_customers',1),('reports_discounts',1),('reports_employees',1),('reports_inventory',1),('reports_items',1),('reports_payments',1),('reports_receivings',1),('reports_sales',1),('reports_suppliers',1),('reports_taxes',1),('sales',1),('sales_stock',1),('suppliers',1);
/*!40000 ALTER TABLE `osp_ospos_grants` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_inventory`
--

DROP TABLE IF EXISTS `osp_ospos_inventory`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_inventory` (
  `osp_trans_id` int NOT NULL AUTO_INCREMENT,
  `osp_trans_items` int NOT NULL DEFAULT '0',
  `osp_trans_user` int NOT NULL DEFAULT '0',
  `osp_trans_date` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `osp_trans_comment` text NOT NULL,
  `osp_trans_location` int NOT NULL,
  `osp_trans_inventory` decimal(15,3) NOT NULL DEFAULT '0.000',
  PRIMARY KEY (`osp_trans_id`),
  KEY `osp_trans_items` (`osp_trans_items`),
  KEY `osp_trans_user` (`osp_trans_user`),
  KEY `osp_trans_location` (`osp_trans_location`),
  CONSTRAINT `osp_ospos_inventory_ibfk_1` FOREIGN KEY (`osp_trans_items`) REFERENCES `osp_ospos_items` (`osp_item_id`),
  CONSTRAINT `osp_ospos_inventory_ibfk_2` FOREIGN KEY (`osp_trans_user`) REFERENCES `osp_ospos_employees` (`osp_person_id`),
  CONSTRAINT `osp_ospos_inventory_ibfk_3` FOREIGN KEY (`osp_trans_location`) REFERENCES `osp_ospos_stock_locations` (`osp_location_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_inventory`
--

LOCK TABLES `osp_ospos_inventory` WRITE;
/*!40000 ALTER TABLE `osp_ospos_inventory` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_inventory` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_item_kit_items`
--

DROP TABLE IF EXISTS `osp_ospos_item_kit_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_item_kit_items` (
  `osp_item_kit_id` int NOT NULL,
  `osp_item_id` int NOT NULL,
  `osp_quantity` decimal(15,3) NOT NULL,
  PRIMARY KEY (`osp_item_kit_id`,`osp_item_id`,`osp_quantity`),
  KEY `osp_ospos_item_kit_items_ibfk_2` (`osp_item_id`),
  CONSTRAINT `osp_ospos_item_kit_items_ibfk_1` FOREIGN KEY (`osp_item_kit_id`) REFERENCES `osp_ospos_item_kits` (`osp_item_kit_id`) ON DELETE CASCADE,
  CONSTRAINT `osp_ospos_item_kit_items_ibfk_2` FOREIGN KEY (`osp_item_id`) REFERENCES `osp_ospos_items` (`osp_item_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_item_kit_items`
--

LOCK TABLES `osp_ospos_item_kit_items` WRITE;
/*!40000 ALTER TABLE `osp_ospos_item_kit_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_item_kit_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_item_kits`
--

DROP TABLE IF EXISTS `osp_ospos_item_kits`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_item_kits` (
  `osp_item_kit_id` int NOT NULL AUTO_INCREMENT,
  `osp_name` varchar(255) NOT NULL,
  `osp_description` varchar(255) NOT NULL,
  PRIMARY KEY (`osp_item_kit_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_item_kits`
--

LOCK TABLES `osp_ospos_item_kits` WRITE;
/*!40000 ALTER TABLE `osp_ospos_item_kits` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_item_kits` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_item_quantities`
--

DROP TABLE IF EXISTS `osp_ospos_item_quantities`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_item_quantities` (
  `osp_item_id` int NOT NULL,
  `osp_location_id` int NOT NULL,
  `osp_quantity` decimal(15,3) NOT NULL DEFAULT '0.000',
  PRIMARY KEY (`osp_item_id`,`osp_location_id`),
  KEY `osp_item_id` (`osp_item_id`),
  KEY `osp_location_id` (`osp_location_id`),
  CONSTRAINT `osp_ospos_item_quantities_ibfk_1` FOREIGN KEY (`osp_item_id`) REFERENCES `osp_ospos_items` (`osp_item_id`),
  CONSTRAINT `osp_ospos_item_quantities_ibfk_2` FOREIGN KEY (`osp_location_id`) REFERENCES `osp_ospos_stock_locations` (`osp_location_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_item_quantities`
--

LOCK TABLES `osp_ospos_item_quantities` WRITE;
/*!40000 ALTER TABLE `osp_ospos_item_quantities` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_item_quantities` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_items`
--

DROP TABLE IF EXISTS `osp_ospos_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_items` (
  `osp_name` varchar(255) NOT NULL,
  `osp_category` varchar(255) NOT NULL,
  `osp_supplier_id` int DEFAULT NULL,
  `osp_item_number` varchar(255) DEFAULT NULL,
  `osp_description` varchar(255) NOT NULL,
  `osp_cost_price` decimal(15,2) NOT NULL,
  `osp_unit_price` decimal(15,2) NOT NULL,
  `osp_reorder_level` decimal(15,3) NOT NULL DEFAULT '0.000',
  `osp_receiving_quantity` decimal(15,3) NOT NULL DEFAULT '1.000',
  `osp_item_id` int NOT NULL AUTO_INCREMENT,
  `osp_pic_id` int DEFAULT NULL,
  `osp_allow_alt_description` tinyint(1) NOT NULL,
  `osp_is_serialized` tinyint(1) NOT NULL,
  `osp_deleted` int NOT NULL DEFAULT '0',
  `osp_custom1` varchar(25) NOT NULL,
  `osp_custom2` varchar(25) NOT NULL,
  `osp_custom3` varchar(25) NOT NULL,
  `osp_custom4` varchar(25) NOT NULL,
  `osp_custom5` varchar(25) NOT NULL,
  `osp_custom6` varchar(25) NOT NULL,
  `osp_custom7` varchar(25) NOT NULL,
  `osp_custom8` varchar(25) NOT NULL,
  `osp_custom9` varchar(25) NOT NULL,
  `osp_custom10` varchar(25) NOT NULL,
  PRIMARY KEY (`osp_item_id`),
  UNIQUE KEY `osp_item_number` (`osp_item_number`),
  KEY `osp_supplier_id` (`osp_supplier_id`),
  CONSTRAINT `osp_ospos_items_ibfk_1` FOREIGN KEY (`osp_supplier_id`) REFERENCES `osp_ospos_suppliers` (`osp_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_items`
--

LOCK TABLES `osp_ospos_items` WRITE;
/*!40000 ALTER TABLE `osp_ospos_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_items_taxes`
--

DROP TABLE IF EXISTS `osp_ospos_items_taxes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_items_taxes` (
  `osp_item_id` int NOT NULL,
  `osp_name` varchar(255) NOT NULL,
  `osp_percent` decimal(15,3) NOT NULL,
  PRIMARY KEY (`osp_item_id`,`osp_name`,`osp_percent`),
  CONSTRAINT `osp_ospos_items_taxes_ibfk_1` FOREIGN KEY (`osp_item_id`) REFERENCES `osp_ospos_items` (`osp_item_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_items_taxes`
--

LOCK TABLES `osp_ospos_items_taxes` WRITE;
/*!40000 ALTER TABLE `osp_ospos_items_taxes` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_items_taxes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_modules`
--

DROP TABLE IF EXISTS `osp_ospos_modules`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_modules` (
  `osp_name_lang_key` varchar(255) NOT NULL,
  `osp_desc_lang_key` varchar(255) NOT NULL,
  `osp_sort` int NOT NULL,
  `osp_module_id` varchar(255) NOT NULL,
  PRIMARY KEY (`osp_module_id`),
  UNIQUE KEY `osp_desc_lang_key` (`osp_desc_lang_key`),
  UNIQUE KEY `osp_name_lang_key` (`osp_name_lang_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_modules`
--

LOCK TABLES `osp_ospos_modules` WRITE;
/*!40000 ALTER TABLE `osp_ospos_modules` DISABLE KEYS */;
INSERT INTO `osp_ospos_modules` VALUES ('module_config','module_config_desc',110,'config'),('module_customers','module_customers_desc',10,'customers'),('module_employees','module_employees_desc',80,'employees'),('module_giftcards','module_giftcards_desc',90,'giftcards'),('module_items','module_items_desc',20,'items'),('module_item_kits','module_item_kits_desc',30,'item_kits'),('module_messages','module_messages_desc',100,'messages'),('module_receivings','module_receivings_desc',60,'receivings'),('module_reports','module_reports_desc',50,'reports'),('module_sales','module_sales_desc',70,'sales'),('module_suppliers','module_suppliers_desc',40,'suppliers');
/*!40000 ALTER TABLE `osp_ospos_modules` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_people`
--

DROP TABLE IF EXISTS `osp_ospos_people`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_people` (
  `osp_first_name` varchar(255) NOT NULL,
  `osp_last_name` varchar(255) NOT NULL,
  `osp_gender` int DEFAULT NULL,
  `osp_phone_number` varchar(255) NOT NULL,
  `osp_email` varchar(255) NOT NULL,
  `osp_address_1` varchar(255) NOT NULL,
  `osp_address_2` varchar(255) NOT NULL,
  `osp_city` varchar(255) NOT NULL,
  `osp_state` varchar(255) NOT NULL,
  `osp_zip` varchar(255) NOT NULL,
  `osp_country` varchar(255) NOT NULL,
  `osp_comments` text NOT NULL,
  `osp_person_id` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`osp_person_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_people`
--

LOCK TABLES `osp_ospos_people` WRITE;
/*!40000 ALTER TABLE `osp_ospos_people` DISABLE KEYS */;
INSERT INTO `osp_ospos_people` VALUES ('John','Doe',NULL,'555-555-5555','changeme@example.com','Address 1','','','','','','',1);
/*!40000 ALTER TABLE `osp_ospos_people` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_permissions`
--

DROP TABLE IF EXISTS `osp_ospos_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_permissions` (
  `osp_permission_id` varchar(255) NOT NULL,
  `osp_module_id` varchar(255) NOT NULL,
  `osp_location_id` int DEFAULT NULL,
  PRIMARY KEY (`osp_permission_id`),
  KEY `osp_module_id` (`osp_module_id`),
  KEY `osp_ospos_permissions_ibfk_2` (`osp_location_id`),
  CONSTRAINT `osp_ospos_permissions_ibfk_1` FOREIGN KEY (`osp_module_id`) REFERENCES `osp_ospos_modules` (`osp_module_id`) ON DELETE CASCADE,
  CONSTRAINT `osp_ospos_permissions_ibfk_2` FOREIGN KEY (`osp_location_id`) REFERENCES `osp_ospos_stock_locations` (`osp_location_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_permissions`
--

LOCK TABLES `osp_ospos_permissions` WRITE;
/*!40000 ALTER TABLE `osp_ospos_permissions` DISABLE KEYS */;
INSERT INTO `osp_ospos_permissions` VALUES ('config','config',NULL),('customers','customers',NULL),('employees','employees',NULL),('giftcards','giftcards',NULL),('items','items',NULL),('items_stock','items',1),('item_kits','item_kits',NULL),('messages','messages',NULL),('receivings','receivings',NULL),('receivings_stock','receivings',1),('reports','reports',NULL),('reports_categories','reports',NULL),('reports_customers','reports',NULL),('reports_discounts','reports',NULL),('reports_employees','reports',NULL),('reports_inventory','reports',NULL),('reports_items','reports',NULL),('reports_payments','reports',NULL),('reports_receivings','reports',NULL),('reports_sales','reports',NULL),('reports_suppliers','reports',NULL),('reports_taxes','reports',NULL),('sales','sales',NULL),('sales_stock','sales',1),('suppliers','suppliers',NULL);
/*!40000 ALTER TABLE `osp_ospos_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_receivings`
--

DROP TABLE IF EXISTS `osp_ospos_receivings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_receivings` (
  `osp_receiving_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `osp_supplier_id` int DEFAULT NULL,
  `osp_employee_id` int NOT NULL DEFAULT '0',
  `osp_comment` text NOT NULL,
  `osp_receiving_id` int NOT NULL AUTO_INCREMENT,
  `osp_payment_type` varchar(20) DEFAULT NULL,
  `osp_reference` varchar(32) DEFAULT NULL,
  PRIMARY KEY (`osp_receiving_id`),
  KEY `osp_supplier_id` (`osp_supplier_id`),
  KEY `osp_employee_id` (`osp_employee_id`),
  KEY `osp_reference` (`osp_reference`),
  CONSTRAINT `osp_ospos_receivings_ibfk_1` FOREIGN KEY (`osp_employee_id`) REFERENCES `osp_ospos_employees` (`osp_person_id`),
  CONSTRAINT `osp_ospos_receivings_ibfk_2` FOREIGN KEY (`osp_supplier_id`) REFERENCES `osp_ospos_suppliers` (`osp_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_receivings`
--

LOCK TABLES `osp_ospos_receivings` WRITE;
/*!40000 ALTER TABLE `osp_ospos_receivings` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_receivings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_receivings_items`
--

DROP TABLE IF EXISTS `osp_ospos_receivings_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_receivings_items` (
  `osp_receiving_id` int NOT NULL DEFAULT '0',
  `osp_item_id` int NOT NULL DEFAULT '0',
  `osp_description` varchar(30) DEFAULT NULL,
  `osp_serialnumber` varchar(30) DEFAULT NULL,
  `osp_line` int NOT NULL,
  `osp_quantity_purchased` decimal(15,3) NOT NULL DEFAULT '0.000',
  `osp_item_cost_price` decimal(15,2) NOT NULL,
  `osp_item_unit_price` decimal(15,2) NOT NULL,
  `osp_discount_percent` decimal(15,2) NOT NULL DEFAULT '0.00',
  `osp_item_location` int NOT NULL,
  `osp_receiving_quantity` decimal(15,3) NOT NULL DEFAULT '1.000',
  PRIMARY KEY (`osp_receiving_id`,`osp_item_id`,`osp_line`),
  KEY `osp_item_id` (`osp_item_id`),
  CONSTRAINT `osp_ospos_receivings_items_ibfk_1` FOREIGN KEY (`osp_item_id`) REFERENCES `osp_ospos_items` (`osp_item_id`),
  CONSTRAINT `osp_ospos_receivings_items_ibfk_2` FOREIGN KEY (`osp_receiving_id`) REFERENCES `osp_ospos_receivings` (`osp_receiving_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_receivings_items`
--

LOCK TABLES `osp_ospos_receivings_items` WRITE;
/*!40000 ALTER TABLE `osp_ospos_receivings_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_receivings_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_sales`
--

DROP TABLE IF EXISTS `osp_ospos_sales`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_sales` (
  `osp_sale_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `osp_customer_id` int DEFAULT NULL,
  `osp_employee_id` int NOT NULL DEFAULT '0',
  `osp_comment` text NOT NULL,
  `osp_invoice_number` varchar(32) DEFAULT NULL,
  `osp_sale_id` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`osp_sale_id`),
  UNIQUE KEY `osp_invoice_number` (`osp_invoice_number`),
  KEY `osp_customer_id` (`osp_customer_id`),
  KEY `osp_employee_id` (`osp_employee_id`),
  KEY `osp_sale_time` (`osp_sale_time`),
  CONSTRAINT `osp_ospos_sales_ibfk_1` FOREIGN KEY (`osp_employee_id`) REFERENCES `osp_ospos_employees` (`osp_person_id`),
  CONSTRAINT `osp_ospos_sales_ibfk_2` FOREIGN KEY (`osp_customer_id`) REFERENCES `osp_ospos_customers` (`osp_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_sales`
--

LOCK TABLES `osp_ospos_sales` WRITE;
/*!40000 ALTER TABLE `osp_ospos_sales` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_sales` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_sales_items`
--

DROP TABLE IF EXISTS `osp_ospos_sales_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_sales_items` (
  `osp_sale_id` int NOT NULL DEFAULT '0',
  `osp_item_id` int NOT NULL DEFAULT '0',
  `osp_description` varchar(30) DEFAULT NULL,
  `osp_serialnumber` varchar(30) DEFAULT NULL,
  `osp_line` int NOT NULL DEFAULT '0',
  `osp_quantity_purchased` decimal(15,3) NOT NULL DEFAULT '0.000',
  `osp_item_cost_price` decimal(15,2) NOT NULL,
  `osp_item_unit_price` decimal(15,2) NOT NULL,
  `osp_discount_percent` decimal(15,2) NOT NULL DEFAULT '0.00',
  `osp_item_location` int NOT NULL,
  PRIMARY KEY (`osp_sale_id`,`osp_item_id`,`osp_line`),
  KEY `osp_sale_id` (`osp_sale_id`),
  KEY `osp_item_id` (`osp_item_id`),
  KEY `osp_item_location` (`osp_item_location`),
  CONSTRAINT `osp_ospos_sales_items_ibfk_1` FOREIGN KEY (`osp_item_id`) REFERENCES `osp_ospos_items` (`osp_item_id`),
  CONSTRAINT `osp_ospos_sales_items_ibfk_2` FOREIGN KEY (`osp_sale_id`) REFERENCES `osp_ospos_sales` (`osp_sale_id`),
  CONSTRAINT `osp_ospos_sales_items_ibfk_3` FOREIGN KEY (`osp_item_location`) REFERENCES `osp_ospos_stock_locations` (`osp_location_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_sales_items`
--

LOCK TABLES `osp_ospos_sales_items` WRITE;
/*!40000 ALTER TABLE `osp_ospos_sales_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_sales_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_sales_items_taxes`
--

DROP TABLE IF EXISTS `osp_ospos_sales_items_taxes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_sales_items_taxes` (
  `osp_sale_id` int NOT NULL,
  `osp_item_id` int NOT NULL,
  `osp_line` int NOT NULL DEFAULT '0',
  `osp_name` varchar(255) NOT NULL,
  `osp_percent` decimal(15,3) NOT NULL,
  PRIMARY KEY (`osp_sale_id`,`osp_item_id`,`osp_line`,`osp_name`,`osp_percent`),
  KEY `osp_sale_id` (`osp_sale_id`),
  KEY `osp_item_id` (`osp_item_id`),
  CONSTRAINT `osp_ospos_sales_items_taxes_ibfk_1` FOREIGN KEY (`osp_sale_id`, `osp_item_id`, `osp_line`) REFERENCES `osp_ospos_sales_items` (`osp_sale_id`, `osp_item_id`, `osp_line`),
  CONSTRAINT `osp_ospos_sales_items_taxes_ibfk_2` FOREIGN KEY (`osp_item_id`) REFERENCES `osp_ospos_items` (`osp_item_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_sales_items_taxes`
--

LOCK TABLES `osp_ospos_sales_items_taxes` WRITE;
/*!40000 ALTER TABLE `osp_ospos_sales_items_taxes` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_sales_items_taxes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_sales_payments`
--

DROP TABLE IF EXISTS `osp_ospos_sales_payments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_sales_payments` (
  `osp_sale_id` int NOT NULL,
  `osp_payment_type` varchar(40) NOT NULL,
  `osp_payment_amount` decimal(15,2) NOT NULL,
  PRIMARY KEY (`osp_sale_id`,`osp_payment_type`),
  KEY `osp_sale_id` (`osp_sale_id`),
  CONSTRAINT `osp_ospos_sales_payments_ibfk_1` FOREIGN KEY (`osp_sale_id`) REFERENCES `osp_ospos_sales` (`osp_sale_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_sales_payments`
--

LOCK TABLES `osp_ospos_sales_payments` WRITE;
/*!40000 ALTER TABLE `osp_ospos_sales_payments` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_sales_payments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_sales_suspended`
--

DROP TABLE IF EXISTS `osp_ospos_sales_suspended`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_sales_suspended` (
  `osp_sale_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `osp_customer_id` int DEFAULT NULL,
  `osp_employee_id` int NOT NULL DEFAULT '0',
  `osp_comment` text NOT NULL,
  `osp_invoice_number` varchar(32) DEFAULT NULL,
  `osp_sale_id` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`osp_sale_id`),
  KEY `osp_customer_id` (`osp_customer_id`),
  KEY `osp_employee_id` (`osp_employee_id`),
  CONSTRAINT `osp_ospos_sales_suspended_ibfk_1` FOREIGN KEY (`osp_employee_id`) REFERENCES `osp_ospos_employees` (`osp_person_id`),
  CONSTRAINT `osp_ospos_sales_suspended_ibfk_2` FOREIGN KEY (`osp_customer_id`) REFERENCES `osp_ospos_customers` (`osp_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_sales_suspended`
--

LOCK TABLES `osp_ospos_sales_suspended` WRITE;
/*!40000 ALTER TABLE `osp_ospos_sales_suspended` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_sales_suspended` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_sales_suspended_items`
--

DROP TABLE IF EXISTS `osp_ospos_sales_suspended_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_sales_suspended_items` (
  `osp_sale_id` int NOT NULL DEFAULT '0',
  `osp_item_id` int NOT NULL DEFAULT '0',
  `osp_description` varchar(30) DEFAULT NULL,
  `osp_serialnumber` varchar(30) DEFAULT NULL,
  `osp_line` int NOT NULL DEFAULT '0',
  `osp_quantity_purchased` decimal(15,3) NOT NULL DEFAULT '0.000',
  `osp_item_cost_price` decimal(15,2) NOT NULL,
  `osp_item_unit_price` decimal(15,2) NOT NULL,
  `osp_discount_percent` decimal(15,2) NOT NULL DEFAULT '0.00',
  `osp_item_location` int NOT NULL,
  PRIMARY KEY (`osp_sale_id`,`osp_item_id`,`osp_line`),
  KEY `osp_sale_id` (`osp_sale_id`),
  KEY `osp_item_id` (`osp_item_id`),
  KEY `osp_ospos_sales_suspended_items_ibfk_3` (`osp_item_location`),
  CONSTRAINT `osp_ospos_sales_suspended_items_ibfk_1` FOREIGN KEY (`osp_item_id`) REFERENCES `osp_ospos_items` (`osp_item_id`),
  CONSTRAINT `osp_ospos_sales_suspended_items_ibfk_2` FOREIGN KEY (`osp_sale_id`) REFERENCES `osp_ospos_sales_suspended` (`osp_sale_id`),
  CONSTRAINT `osp_ospos_sales_suspended_items_ibfk_3` FOREIGN KEY (`osp_item_location`) REFERENCES `osp_ospos_stock_locations` (`osp_location_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_sales_suspended_items`
--

LOCK TABLES `osp_ospos_sales_suspended_items` WRITE;
/*!40000 ALTER TABLE `osp_ospos_sales_suspended_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_sales_suspended_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_sales_suspended_items_taxes`
--

DROP TABLE IF EXISTS `osp_ospos_sales_suspended_items_taxes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_sales_suspended_items_taxes` (
  `osp_sale_id` int NOT NULL,
  `osp_item_id` int NOT NULL,
  `osp_line` int NOT NULL DEFAULT '0',
  `osp_name` varchar(255) NOT NULL,
  `osp_percent` decimal(15,3) NOT NULL,
  PRIMARY KEY (`osp_sale_id`,`osp_item_id`,`osp_line`,`osp_name`,`osp_percent`),
  KEY `osp_item_id` (`osp_item_id`),
  CONSTRAINT `osp_ospos_sales_suspended_items_taxes_ibfk_1` FOREIGN KEY (`osp_sale_id`, `osp_item_id`, `osp_line`) REFERENCES `osp_ospos_sales_suspended_items` (`osp_sale_id`, `osp_item_id`, `osp_line`),
  CONSTRAINT `osp_ospos_sales_suspended_items_taxes_ibfk_2` FOREIGN KEY (`osp_item_id`) REFERENCES `osp_ospos_items` (`osp_item_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_sales_suspended_items_taxes`
--

LOCK TABLES `osp_ospos_sales_suspended_items_taxes` WRITE;
/*!40000 ALTER TABLE `osp_ospos_sales_suspended_items_taxes` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_sales_suspended_items_taxes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_sales_suspended_payments`
--

DROP TABLE IF EXISTS `osp_ospos_sales_suspended_payments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_sales_suspended_payments` (
  `osp_sale_id` int NOT NULL,
  `osp_payment_type` varchar(40) NOT NULL,
  `osp_payment_amount` decimal(15,2) NOT NULL,
  PRIMARY KEY (`osp_sale_id`,`osp_payment_type`),
  CONSTRAINT `osp_ospos_sales_suspended_payments_ibfk_1` FOREIGN KEY (`osp_sale_id`) REFERENCES `osp_ospos_sales_suspended` (`osp_sale_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_sales_suspended_payments`
--

LOCK TABLES `osp_ospos_sales_suspended_payments` WRITE;
/*!40000 ALTER TABLE `osp_ospos_sales_suspended_payments` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_sales_suspended_payments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_sessions`
--

DROP TABLE IF EXISTS `osp_ospos_sessions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_sessions` (
  `osp_id` varchar(40) NOT NULL,
  `osp_ip_address` varchar(45) NOT NULL,
  `osp_timestamp` int unsigned NOT NULL DEFAULT '0',
  `osp_data` blob NOT NULL,
  KEY `osp_ci_sessions_timestamp` (`osp_timestamp`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_sessions`
--

LOCK TABLES `osp_ospos_sessions` WRITE;
/*!40000 ALTER TABLE `osp_ospos_sessions` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_sessions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_stock_locations`
--

DROP TABLE IF EXISTS `osp_ospos_stock_locations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_stock_locations` (
  `osp_location_id` int NOT NULL AUTO_INCREMENT,
  `osp_location_name` varchar(255) DEFAULT NULL,
  `osp_deleted` int NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp_location_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_stock_locations`
--

LOCK TABLES `osp_ospos_stock_locations` WRITE;
/*!40000 ALTER TABLE `osp_ospos_stock_locations` DISABLE KEYS */;
INSERT INTO `osp_ospos_stock_locations` VALUES (1,'stock',0);
/*!40000 ALTER TABLE `osp_ospos_stock_locations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp_ospos_suppliers`
--

DROP TABLE IF EXISTS `osp_ospos_suppliers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp_ospos_suppliers` (
  `osp_person_id` int NOT NULL,
  `osp_company_name` varchar(255) NOT NULL,
  `osp_agency_name` varchar(255) NOT NULL,
  `osp_account_number` varchar(255) DEFAULT NULL,
  `osp_deleted` int NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp_person_id`),
  UNIQUE KEY `osp_account_number` (`osp_account_number`),
  CONSTRAINT `osp_ospos_suppliers_ibfk_1` FOREIGN KEY (`osp_person_id`) REFERENCES `osp_ospos_people` (`osp_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp_ospos_suppliers`
--

LOCK TABLES `osp_ospos_suppliers` WRITE;
/*!40000 ALTER TABLE `osp_ospos_suppliers` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp_ospos_suppliers` ENABLE KEYS */;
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
