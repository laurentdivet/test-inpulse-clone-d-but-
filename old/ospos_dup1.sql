-- MySQL dump 10.13  Distrib 9.4.0, for macos14.7 (x86_64)
--
-- Host: localhost    Database: ospos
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
-- Table structure for table `osp2_failed_jobs`
--

DROP TABLE IF EXISTS `osp2_failed_jobs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_failed_jobs` (
  `osp2_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `osp2_uuid` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `osp2_connection` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `osp2_queue` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `osp2_payload` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `osp2_exception` longtext COLLATE utf8mb4_unicode_ci NOT NULL,
  `osp2_failed_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`osp2_id`),
  UNIQUE KEY `osp2_failed_jobs_uuid_unique` (`osp2_uuid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_failed_jobs`
--

LOCK TABLES `osp2_failed_jobs` WRITE;
/*!40000 ALTER TABLE `osp2_failed_jobs` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_failed_jobs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_migrations`
--

DROP TABLE IF EXISTS `osp2_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_migrations` (
  `osp2_id` int unsigned NOT NULL AUTO_INCREMENT,
  `osp2_migration` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `osp2_batch` int NOT NULL,
  PRIMARY KEY (`osp2_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_migrations`
--

LOCK TABLES `osp2_migrations` WRITE;
/*!40000 ALTER TABLE `osp2_migrations` DISABLE KEYS */;
INSERT INTO `osp2_migrations` VALUES (1,'2014_10_12_000000_create_users_table',1),(2,'2014_10_12_100000_create_password_resets_table',1),(3,'2019_08_19_000000_create_failed_jobs_table',1),(4,'2019_12_14_000001_create_personal_access_tokens_table',1);
/*!40000 ALTER TABLE `osp2_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_app_config`
--

DROP TABLE IF EXISTS `osp2_ospos_app_config`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_app_config` (
  `osp2_key` varchar(50) NOT NULL,
  `osp2_value` varchar(500) NOT NULL,
  PRIMARY KEY (`osp2_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_app_config`
--

LOCK TABLES `osp2_ospos_app_config` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_app_config` DISABLE KEYS */;
INSERT INTO `osp2_ospos_app_config` VALUES ('account_number',''),('address','123 Nowhere street'),('allow_duplicate_barcodes','0'),('barcode_content','id'),('barcode_first_row','category'),('barcode_font','Arial'),('barcode_font_size','10'),('barcode_formats','[]'),('barcode_generate_if_empty','0'),('barcode_height','50'),('barcode_num_in_row','2'),('barcode_page_cellspacing','20'),('barcode_page_width','100'),('barcode_second_row','item_code'),('barcode_third_row','unit_price'),('barcode_type','C39'),('barcode_width','250'),('cash_decimals','2'),('cash_rounding_code','0'),('category_dropdown',''),('company','Open Source Point of Sale'),('company_logo',''),('country_codes','us'),('currency_code',''),('currency_decimals','2'),('currency_symbol','$'),('customer_reward_enable','0'),('dateformat','m/d/Y'),('date_or_time_format',''),('default_receivings_discount','0'),('default_receivings_discount_type','0'),('default_register_mode','sale'),('default_sales_discount','0'),('default_sales_discount_type','0'),('default_tax_1_name',''),('default_tax_1_rate',''),('default_tax_2_name',''),('default_tax_2_rate',''),('default_tax_category','Standard'),('default_tax_code',''),('default_tax_jurisdiction',''),('default_tax_rate','8'),('derive_sale_quantity','0'),('dinner_table_enable','0'),('email','changeme@example.com'),('email_receipt_check_behaviour','last'),('enforce_privacy','0'),('fax',''),('financial_year','1'),('gcaptcha_enable','0'),('gcaptcha_secret_key',''),('gcaptcha_site_key',''),('giftcard_number','series'),('image_allowed_types','gif,jpg,png'),('image_max_height','480'),('image_max_size','128'),('image_max_width','640'),('include_hsn','0'),('invoice_default_comments','This is a default comment'),('invoice_email_message','Dear {CU}, In attachment the receipt for sale {ISEQ}'),('invoice_enable','1'),('invoice_type','invoice'),('language','english'),('language_code','en'),('last_used_invoice_number','0'),('last_used_quote_number','0'),('last_used_work_order_number','0'),('lines_per_page','25'),('line_sequence','0'),('login_form',''),('mailpath','/usr/sbin/sendmail'),('msg_msg',''),('msg_pwd',''),('msg_src',''),('msg_uid',''),('multi_pack_enabled','0'),('notify_horizontal_position','center'),('notify_vertical_position','bottom'),('number_locale','en_US'),('payment_message',''),('payment_options_order','cashdebitcredit'),('phone','555-555-5555'),('print_bottom_margin','0'),('print_delay_autoreturn','0'),('print_footer','0'),('print_header','0'),('print_left_margin','0'),('print_receipt_check_behaviour','last'),('print_right_margin','0'),('print_silently','1'),('print_top_margin','0'),('protocol','mail'),('quantity_decimals','0'),('quote_default_comments','This is a default quote comment'),('receipt_font_size','12'),('receipt_show_company_name','1'),('receipt_show_description','1'),('receipt_show_serialnumber','1'),('receipt_show_taxes','0'),('receipt_show_tax_ind','0'),('receipt_show_total_discount','1'),('receipt_template','receipt_default'),('receiving_calculate_average_price',''),('recv_invoice_format','{CO}'),('return_policy','Test'),('sales_invoice_format','{CO}'),('sales_quote_format','Q%y{QSEQ:6}'),('smtp_crypto','ssl'),('smtp_host',''),('smtp_pass',''),('smtp_port','465'),('smtp_timeout','5'),('smtp_user',''),('statistics','1'),('suggestions_first_column','name'),('suggestions_second_column',''),('suggestions_third_column',''),('tax_decimals','2'),('tax_id',''),('tax_included','0'),('theme','flatly'),('thousands_separator','1'),('timeformat','H:i:s'),('timezone','America/New_York'),('use_destination_based_tax','0'),('website',''),('work_order_enable','0'),('work_order_format','W%y{WSEQ:6}');
/*!40000 ALTER TABLE `osp2_ospos_app_config` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_attribute_definitions`
--

DROP TABLE IF EXISTS `osp2_ospos_attribute_definitions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_attribute_definitions` (
  `osp2_definition_id` int NOT NULL AUTO_INCREMENT,
  `osp2_definition_name` varchar(255) NOT NULL,
  `osp2_definition_type` varchar(45) NOT NULL,
  `osp2_definition_unit` varchar(16) DEFAULT NULL,
  `osp2_definition_flags` tinyint(1) NOT NULL,
  `osp2_definition_fk` int DEFAULT NULL,
  `osp2_deleted` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp2_definition_id`),
  KEY `osp2_definition_fk` (`osp2_definition_fk`),
  KEY `osp2_definition_name` (`osp2_definition_name`),
  KEY `osp2_definition_type` (`osp2_definition_type`),
  CONSTRAINT `osp2_fk_ospos_attribute_definitions_ibfk_1` FOREIGN KEY (`osp2_definition_fk`) REFERENCES `osp2_ospos_attribute_definitions` (`osp2_definition_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_attribute_definitions`
--

LOCK TABLES `osp2_ospos_attribute_definitions` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_attribute_definitions` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_attribute_definitions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_attribute_links`
--

DROP TABLE IF EXISTS `osp2_ospos_attribute_links`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_attribute_links` (
  `osp2_attribute_id` int DEFAULT NULL,
  `osp2_definition_id` int NOT NULL,
  `osp2_item_id` int DEFAULT NULL,
  `osp2_sale_id` int DEFAULT NULL,
  `osp2_receiving_id` int DEFAULT NULL,
  `osp2_generated_unique_column` varchar(255) GENERATED ALWAYS AS ((case when ((`osp2_sale_id` is null) and (`osp2_receiving_id` is null) and (`osp2_item_id` is not null)) then concat(`osp2_definition_id`,_utf8mb4'-',`osp2_item_id`) else NULL end)) STORED,
  UNIQUE KEY `osp2_attribute_links_uq1` (`osp2_attribute_id`,`osp2_definition_id`,`osp2_item_id`,`osp2_sale_id`,`osp2_receiving_id`),
  UNIQUE KEY `osp2_attribute_links_uq2` (`osp2_item_id`,`osp2_receiving_id`,`osp2_sale_id`,`osp2_definition_id`,`osp2_attribute_id`),
  UNIQUE KEY `osp2_attribute_links_uq3` (`osp2_generated_unique_column`),
  KEY `osp2_attribute_id` (`osp2_attribute_id`),
  KEY `osp2_definition_id` (`osp2_definition_id`),
  KEY `osp2_item_id` (`osp2_item_id`),
  KEY `osp2_sale_id` (`osp2_sale_id`),
  KEY `osp2_receiving_id` (`osp2_receiving_id`),
  CONSTRAINT `osp2_ospos_attribute_links_ibfk_1` FOREIGN KEY (`osp2_definition_id`) REFERENCES `osp2_ospos_attribute_definitions` (`osp2_definition_id`) ON DELETE RESTRICT,
  CONSTRAINT `osp2_ospos_attribute_links_ibfk_2` FOREIGN KEY (`osp2_attribute_id`) REFERENCES `osp2_ospos_attribute_values` (`osp2_attribute_id`) ON DELETE RESTRICT,
  CONSTRAINT `osp2_ospos_attribute_links_ibfk_3` FOREIGN KEY (`osp2_item_id`) REFERENCES `osp2_ospos_items` (`osp2_item_id`),
  CONSTRAINT `osp2_ospos_attribute_links_ibfk_4` FOREIGN KEY (`osp2_receiving_id`) REFERENCES `osp2_ospos_receivings` (`osp2_receiving_id`),
  CONSTRAINT `osp2_ospos_attribute_links_ibfk_5` FOREIGN KEY (`osp2_sale_id`) REFERENCES `osp2_ospos_sales` (`osp2_sale_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_attribute_links`
--

LOCK TABLES `osp2_ospos_attribute_links` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_attribute_links` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_attribute_links` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_attribute_values`
--

DROP TABLE IF EXISTS `osp2_ospos_attribute_values`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_attribute_values` (
  `osp2_attribute_id` int NOT NULL AUTO_INCREMENT,
  `osp2_attribute_value` varchar(255) DEFAULT NULL,
  `osp2_attribute_date` date DEFAULT NULL,
  `osp2_attribute_decimal` decimal(7,3) DEFAULT NULL,
  PRIMARY KEY (`osp2_attribute_id`),
  UNIQUE KEY `osp2_attribute_value` (`osp2_attribute_value`),
  UNIQUE KEY `osp2_attribute_date` (`osp2_attribute_date`),
  UNIQUE KEY `osp2_attribute_decimal` (`osp2_attribute_decimal`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_attribute_values`
--

LOCK TABLES `osp2_ospos_attribute_values` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_attribute_values` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_attribute_values` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_cash_up`
--

DROP TABLE IF EXISTS `osp2_ospos_cash_up`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_cash_up` (
  `osp2_cashup_id` int NOT NULL AUTO_INCREMENT,
  `osp2_open_date` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `osp2_close_date` timestamp NULL DEFAULT NULL,
  `osp2_open_amount_cash` decimal(15,2) NOT NULL,
  `osp2_transfer_amount_cash` decimal(15,2) NOT NULL,
  `osp2_note` tinyint NOT NULL DEFAULT '0',
  `osp2_closed_amount_cash` decimal(15,2) NOT NULL,
  `osp2_closed_amount_card` decimal(15,2) NOT NULL,
  `osp2_closed_amount_check` decimal(15,2) NOT NULL,
  `osp2_closed_amount_total` decimal(15,2) NOT NULL,
  `osp2_description` varchar(255) NOT NULL,
  `osp2_open_employee_id` int NOT NULL,
  `osp2_close_employee_id` int NOT NULL,
  `osp2_deleted` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_closed_amount_due` decimal(15,2) NOT NULL,
  PRIMARY KEY (`osp2_cashup_id`),
  KEY `osp2_open_employee_id` (`osp2_open_employee_id`),
  KEY `osp2_close_employee_id` (`osp2_close_employee_id`),
  CONSTRAINT `osp2_ospos_cash_up_ibfk_1` FOREIGN KEY (`osp2_open_employee_id`) REFERENCES `osp2_ospos_employees` (`osp2_person_id`),
  CONSTRAINT `osp2_ospos_cash_up_ibfk_2` FOREIGN KEY (`osp2_close_employee_id`) REFERENCES `osp2_ospos_employees` (`osp2_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_cash_up`
--

LOCK TABLES `osp2_ospos_cash_up` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_cash_up` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_cash_up` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_customers`
--

DROP TABLE IF EXISTS `osp2_ospos_customers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_customers` (
  `osp2_person_id` int NOT NULL,
  `osp2_company_name` varchar(255) DEFAULT NULL,
  `osp2_account_number` varchar(255) DEFAULT NULL,
  `osp2_taxable` tinyint(1) NOT NULL DEFAULT '1',
  `osp2_tax_id` varchar(32) NOT NULL DEFAULT '',
  `osp2_sales_tax_code_id` int DEFAULT NULL,
  `osp2_package_id` int DEFAULT NULL,
  `osp2_points` int DEFAULT NULL,
  `osp2_deleted` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_discount` decimal(15,2) NOT NULL DEFAULT '0.00',
  `osp2_discount_type` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_date` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `osp2_employee_id` int NOT NULL,
  `osp2_consent` tinyint NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp2_person_id`),
  KEY `osp2_package_id` (`osp2_package_id`),
  KEY `osp2_sales_tax_code_id` (`osp2_sales_tax_code_id`),
  KEY `osp2_account_number` (`osp2_account_number`),
  KEY `osp2_company_name` (`osp2_company_name`),
  CONSTRAINT `osp2_ospos_customers_ibfk_1` FOREIGN KEY (`osp2_person_id`) REFERENCES `osp2_ospos_people` (`osp2_person_id`),
  CONSTRAINT `osp2_ospos_customers_ibfk_2` FOREIGN KEY (`osp2_package_id`) REFERENCES `osp2_ospos_customers_packages` (`osp2_package_id`),
  CONSTRAINT `osp2_ospos_customers_ibfk_3` FOREIGN KEY (`osp2_sales_tax_code_id`) REFERENCES `osp2_ospos_tax_codes` (`osp2_tax_code_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_customers`
--

LOCK TABLES `osp2_ospos_customers` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_customers` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_customers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_customers_packages`
--

DROP TABLE IF EXISTS `osp2_ospos_customers_packages`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_customers_packages` (
  `osp2_package_id` int NOT NULL AUTO_INCREMENT,
  `osp2_package_name` varchar(255) DEFAULT NULL,
  `osp2_points_percent` float NOT NULL DEFAULT '0',
  `osp2_deleted` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp2_package_id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_customers_packages`
--

LOCK TABLES `osp2_ospos_customers_packages` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_customers_packages` DISABLE KEYS */;
INSERT INTO `osp2_ospos_customers_packages` VALUES (1,'Default',0,0),(2,'Bronze',10,0),(3,'Silver',20,0),(4,'Gold',30,0),(5,'Premium',50,0);
/*!40000 ALTER TABLE `osp2_ospos_customers_packages` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_customers_points`
--

DROP TABLE IF EXISTS `osp2_ospos_customers_points`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_customers_points` (
  `osp2_id` int NOT NULL AUTO_INCREMENT,
  `osp2_person_id` int NOT NULL,
  `osp2_package_id` int NOT NULL,
  `osp2_sale_id` int NOT NULL,
  `osp2_points_earned` int NOT NULL,
  PRIMARY KEY (`osp2_id`),
  KEY `osp2_person_id` (`osp2_person_id`),
  KEY `osp2_package_id` (`osp2_package_id`),
  KEY `osp2_sale_id` (`osp2_sale_id`),
  CONSTRAINT `osp2_ospos_customers_points_ibfk_1` FOREIGN KEY (`osp2_person_id`) REFERENCES `osp2_ospos_customers` (`osp2_person_id`),
  CONSTRAINT `osp2_ospos_customers_points_ibfk_2` FOREIGN KEY (`osp2_package_id`) REFERENCES `osp2_ospos_customers_packages` (`osp2_package_id`),
  CONSTRAINT `osp2_ospos_customers_points_ibfk_3` FOREIGN KEY (`osp2_sale_id`) REFERENCES `osp2_ospos_sales` (`osp2_sale_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_customers_points`
--

LOCK TABLES `osp2_ospos_customers_points` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_customers_points` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_customers_points` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_dinner_tables`
--

DROP TABLE IF EXISTS `osp2_ospos_dinner_tables`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_dinner_tables` (
  `osp2_dinner_table_id` int NOT NULL AUTO_INCREMENT,
  `osp2_name` varchar(30) NOT NULL,
  `osp2_status` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_deleted` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp2_dinner_table_id`),
  KEY `osp2_status` (`osp2_status`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_dinner_tables`
--

LOCK TABLES `osp2_ospos_dinner_tables` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_dinner_tables` DISABLE KEYS */;
INSERT INTO `osp2_ospos_dinner_tables` VALUES (1,'Delivery',0,0),(2,'Take Away',0,0);
/*!40000 ALTER TABLE `osp2_ospos_dinner_tables` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_employees`
--

DROP TABLE IF EXISTS `osp2_ospos_employees`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_employees` (
  `osp2_username` varchar(255) NOT NULL,
  `osp2_password` varchar(255) NOT NULL,
  `osp2_person_id` int NOT NULL,
  `osp2_deleted` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_hash_version` tinyint(1) NOT NULL DEFAULT '2',
  `osp2_language` varchar(48) DEFAULT NULL,
  `osp2_language_code` varchar(8) DEFAULT NULL,
  PRIMARY KEY (`osp2_person_id`),
  UNIQUE KEY `osp2_username` (`osp2_username`),
  CONSTRAINT `osp2_ospos_employees_ibfk_1` FOREIGN KEY (`osp2_person_id`) REFERENCES `osp2_ospos_people` (`osp2_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_employees`
--

LOCK TABLES `osp2_ospos_employees` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_employees` DISABLE KEYS */;
INSERT INTO `osp2_ospos_employees` VALUES ('admin','$2y$10$vJBSMlD02EC7ENSrKfVQXuvq9tNRHMtcOA8MSK2NYS748HHWm.gcG',1,0,2,NULL,NULL);
/*!40000 ALTER TABLE `osp2_ospos_employees` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_expense_categories`
--

DROP TABLE IF EXISTS `osp2_ospos_expense_categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_expense_categories` (
  `osp2_expense_category_id` int NOT NULL AUTO_INCREMENT,
  `osp2_category_name` varchar(255) DEFAULT NULL,
  `osp2_category_description` varchar(255) NOT NULL,
  `osp2_deleted` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp2_expense_category_id`),
  UNIQUE KEY `osp2_category_name` (`osp2_category_name`),
  KEY `osp2_category_description` (`osp2_category_description`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_expense_categories`
--

LOCK TABLES `osp2_ospos_expense_categories` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_expense_categories` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_expense_categories` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_expenses`
--

DROP TABLE IF EXISTS `osp2_ospos_expenses`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_expenses` (
  `osp2_expense_id` int NOT NULL AUTO_INCREMENT,
  `osp2_date` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `osp2_amount` decimal(15,2) NOT NULL,
  `osp2_payment_type` varchar(40) NOT NULL,
  `osp2_expense_category_id` int NOT NULL,
  `osp2_description` varchar(255) NOT NULL,
  `osp2_employee_id` int NOT NULL,
  `osp2_deleted` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_supplier_tax_code` varchar(255) DEFAULT NULL,
  `osp2_tax_amount` decimal(15,2) DEFAULT NULL,
  `osp2_supplier_id` int DEFAULT NULL,
  PRIMARY KEY (`osp2_expense_id`),
  KEY `osp2_expense_category_id` (`osp2_expense_category_id`),
  KEY `osp2_employee_id` (`osp2_employee_id`),
  KEY `osp2_date` (`osp2_date`),
  KEY `osp2_payment_type` (`osp2_payment_type`),
  KEY `osp2_amount` (`osp2_amount`),
  KEY `osp2_ospos_expenses_ibfk_3` (`osp2_supplier_id`),
  CONSTRAINT `osp2_ospos_expenses_ibfk_1` FOREIGN KEY (`osp2_expense_category_id`) REFERENCES `osp2_ospos_expense_categories` (`osp2_expense_category_id`),
  CONSTRAINT `osp2_ospos_expenses_ibfk_2` FOREIGN KEY (`osp2_employee_id`) REFERENCES `osp2_ospos_employees` (`osp2_person_id`),
  CONSTRAINT `osp2_ospos_expenses_ibfk_3` FOREIGN KEY (`osp2_supplier_id`) REFERENCES `osp2_ospos_suppliers` (`osp2_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_expenses`
--

LOCK TABLES `osp2_ospos_expenses` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_expenses` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_expenses` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_giftcards`
--

DROP TABLE IF EXISTS `osp2_ospos_giftcards`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_giftcards` (
  `osp2_record_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `osp2_giftcard_id` int NOT NULL AUTO_INCREMENT,
  `osp2_giftcard_number` varchar(255) DEFAULT NULL,
  `osp2_value` decimal(15,2) NOT NULL,
  `osp2_deleted` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_person_id` int DEFAULT NULL,
  PRIMARY KEY (`osp2_giftcard_id`),
  UNIQUE KEY `osp2_giftcard_number` (`osp2_giftcard_number`),
  KEY `osp2_person_id` (`osp2_person_id`),
  CONSTRAINT `osp2_ospos_giftcards_ibfk_1` FOREIGN KEY (`osp2_person_id`) REFERENCES `osp2_ospos_people` (`osp2_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_giftcards`
--

LOCK TABLES `osp2_ospos_giftcards` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_giftcards` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_giftcards` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_grants`
--

DROP TABLE IF EXISTS `osp2_ospos_grants`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_grants` (
  `osp2_permission_id` varchar(255) NOT NULL,
  `osp2_person_id` int NOT NULL,
  `osp2_menu_group` varchar(32) DEFAULT 'home',
  PRIMARY KEY (`osp2_permission_id`,`osp2_person_id`),
  KEY `osp2_ospos_grants_ibfk_2` (`osp2_person_id`),
  CONSTRAINT `osp2_ospos_grants_ibfk_1` FOREIGN KEY (`osp2_permission_id`) REFERENCES `osp2_ospos_permissions` (`osp2_permission_id`) ON DELETE CASCADE,
  CONSTRAINT `osp2_ospos_grants_ibfk_2` FOREIGN KEY (`osp2_person_id`) REFERENCES `osp2_ospos_employees` (`osp2_person_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_grants`
--

LOCK TABLES `osp2_ospos_grants` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_grants` DISABLE KEYS */;
INSERT INTO `osp2_ospos_grants` VALUES ('attributes',1,'office'),('cashups',1,'home'),('config',1,'office'),('customers',1,'home'),('employees',1,'office'),('expenses',1,'home'),('expenses_categories',1,'office'),('giftcards',1,'home'),('home',1,'office'),('items',1,'home'),('items_stock',1,'home'),('item_kits',1,'home'),('messages',1,'home'),('office',1,'home'),('receivings',1,'home'),('receivings_stock',1,'home'),('reports',1,'home'),('reports_categories',1,'home'),('reports_customers',1,'home'),('reports_discounts',1,'home'),('reports_employees',1,'home'),('reports_expenses_categories',1,'home'),('reports_inventory',1,'home'),('reports_items',1,'home'),('reports_payments',1,'home'),('reports_receivings',1,'home'),('reports_sales',1,'home'),('reports_sales_taxes',1,'home'),('reports_suppliers',1,'home'),('reports_taxes',1,'home'),('sales',1,'home'),('sales_change_price',1,'--'),('sales_delete',1,'--'),('sales_stock',1,'home'),('suppliers',1,'home');
/*!40000 ALTER TABLE `osp2_ospos_grants` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_inventory`
--

DROP TABLE IF EXISTS `osp2_ospos_inventory`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_inventory` (
  `osp2_trans_id` int NOT NULL AUTO_INCREMENT,
  `osp2_trans_items` int NOT NULL DEFAULT '0',
  `osp2_trans_user` int NOT NULL DEFAULT '0',
  `osp2_trans_date` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `osp2_trans_comment` text NOT NULL,
  `osp2_trans_location` int NOT NULL,
  `osp2_trans_inventory` decimal(15,3) NOT NULL DEFAULT '0.000',
  PRIMARY KEY (`osp2_trans_id`),
  KEY `osp2_trans_items` (`osp2_trans_items`),
  KEY `osp2_trans_user` (`osp2_trans_user`),
  KEY `osp2_trans_location` (`osp2_trans_location`),
  KEY `osp2_trans_date` (`osp2_trans_date`),
  KEY `osp2_trans_items_trans_date` (`osp2_trans_items`,`osp2_trans_date`),
  CONSTRAINT `osp2_ospos_inventory_ibfk_1` FOREIGN KEY (`osp2_trans_items`) REFERENCES `osp2_ospos_items` (`osp2_item_id`),
  CONSTRAINT `osp2_ospos_inventory_ibfk_2` FOREIGN KEY (`osp2_trans_user`) REFERENCES `osp2_ospos_employees` (`osp2_person_id`),
  CONSTRAINT `osp2_ospos_inventory_ibfk_3` FOREIGN KEY (`osp2_trans_location`) REFERENCES `osp2_ospos_stock_locations` (`osp2_location_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_inventory`
--

LOCK TABLES `osp2_ospos_inventory` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_inventory` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_inventory` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_item_kit_items`
--

DROP TABLE IF EXISTS `osp2_ospos_item_kit_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_item_kit_items` (
  `osp2_item_kit_id` int NOT NULL,
  `osp2_item_id` int NOT NULL,
  `osp2_quantity` decimal(15,3) NOT NULL,
  `osp2_kit_sequence` int NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp2_item_kit_id`,`osp2_item_id`,`osp2_quantity`),
  KEY `osp2_ospos_item_kit_items_ibfk_2` (`osp2_item_id`),
  CONSTRAINT `osp2_ospos_item_kit_items_ibfk_1` FOREIGN KEY (`osp2_item_kit_id`) REFERENCES `osp2_ospos_item_kits` (`osp2_item_kit_id`) ON DELETE CASCADE,
  CONSTRAINT `osp2_ospos_item_kit_items_ibfk_2` FOREIGN KEY (`osp2_item_id`) REFERENCES `osp2_ospos_items` (`osp2_item_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_item_kit_items`
--

LOCK TABLES `osp2_ospos_item_kit_items` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_item_kit_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_item_kit_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_item_kits`
--

DROP TABLE IF EXISTS `osp2_ospos_item_kits`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_item_kits` (
  `osp2_item_kit_id` int NOT NULL AUTO_INCREMENT,
  `osp2_item_kit_number` varchar(255) DEFAULT NULL,
  `osp2_name` varchar(255) NOT NULL,
  `osp2_description` varchar(255) NOT NULL,
  `osp2_item_id` int NOT NULL DEFAULT '0',
  `osp2_kit_discount` decimal(15,2) NOT NULL DEFAULT '0.00',
  `osp2_kit_discount_type` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_price_option` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_print_option` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp2_item_kit_id`),
  KEY `osp2_item_kit_number` (`osp2_item_kit_number`),
  KEY `osp2_name` (`osp2_name`,`osp2_description`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_item_kits`
--

LOCK TABLES `osp2_ospos_item_kits` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_item_kits` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_item_kits` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_item_quantities`
--

DROP TABLE IF EXISTS `osp2_ospos_item_quantities`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_item_quantities` (
  `osp2_item_id` int NOT NULL,
  `osp2_location_id` int NOT NULL,
  `osp2_quantity` decimal(15,3) NOT NULL DEFAULT '0.000',
  PRIMARY KEY (`osp2_item_id`,`osp2_location_id`),
  KEY `osp2_item_id` (`osp2_item_id`),
  KEY `osp2_location_id` (`osp2_location_id`),
  CONSTRAINT `osp2_ospos_item_quantities_ibfk_1` FOREIGN KEY (`osp2_item_id`) REFERENCES `osp2_ospos_items` (`osp2_item_id`),
  CONSTRAINT `osp2_ospos_item_quantities_ibfk_2` FOREIGN KEY (`osp2_location_id`) REFERENCES `osp2_ospos_stock_locations` (`osp2_location_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_item_quantities`
--

LOCK TABLES `osp2_ospos_item_quantities` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_item_quantities` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_item_quantities` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_items`
--

DROP TABLE IF EXISTS `osp2_ospos_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_items` (
  `osp2_name` varchar(255) NOT NULL,
  `osp2_category` varchar(255) NOT NULL,
  `osp2_supplier_id` int DEFAULT NULL,
  `osp2_item_number` varchar(255) DEFAULT NULL,
  `osp2_description` varchar(255) NOT NULL,
  `osp2_cost_price` decimal(15,2) NOT NULL,
  `osp2_unit_price` decimal(15,2) NOT NULL,
  `osp2_reorder_level` decimal(15,3) NOT NULL DEFAULT '0.000',
  `osp2_receiving_quantity` decimal(15,3) NOT NULL DEFAULT '1.000',
  `osp2_item_id` int NOT NULL AUTO_INCREMENT,
  `osp2_pic_filename` varchar(255) DEFAULT NULL,
  `osp2_allow_alt_description` tinyint(1) NOT NULL,
  `osp2_is_serialized` tinyint(1) NOT NULL,
  `osp2_deleted` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_stock_type` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_item_type` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_tax_category_id` int DEFAULT NULL,
  `osp2_qty_per_pack` decimal(15,3) NOT NULL DEFAULT '1.000',
  `osp2_pack_name` varchar(8) DEFAULT 'Each',
  `osp2_low_sell_item_id` int DEFAULT '0',
  `osp2_hsn_code` varchar(32) NOT NULL DEFAULT '',
  PRIMARY KEY (`osp2_item_id`),
  UNIQUE KEY `osp2_items_uq1` (`osp2_supplier_id`,`osp2_item_id`,`osp2_deleted`,`osp2_item_type`),
  KEY `osp2_supplier_id` (`osp2_supplier_id`),
  KEY `osp2_item_number` (`osp2_item_number`),
  KEY `osp2_deleted` (`osp2_deleted`,`osp2_item_type`),
  KEY `osp2_item_id` (`osp2_item_id`,`osp2_deleted`),
  CONSTRAINT `osp2_ospos_items_ibfk_1` FOREIGN KEY (`osp2_supplier_id`) REFERENCES `osp2_ospos_suppliers` (`osp2_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_items`
--

LOCK TABLES `osp2_ospos_items` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_items_taxes`
--

DROP TABLE IF EXISTS `osp2_ospos_items_taxes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_items_taxes` (
  `osp2_item_id` int NOT NULL,
  `osp2_name` varchar(255) NOT NULL,
  `osp2_percent` decimal(15,3) NOT NULL,
  PRIMARY KEY (`osp2_item_id`,`osp2_name`,`osp2_percent`),
  CONSTRAINT `osp2_ospos_items_taxes_ibfk_1` FOREIGN KEY (`osp2_item_id`) REFERENCES `osp2_ospos_items` (`osp2_item_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_items_taxes`
--

LOCK TABLES `osp2_ospos_items_taxes` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_items_taxes` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_items_taxes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_migrations`
--

DROP TABLE IF EXISTS `osp2_ospos_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_migrations` (
  `osp2_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `osp2_version` varchar(255) COLLATE utf8mb4_general_ci NOT NULL,
  `osp2_class` varchar(255) COLLATE utf8mb4_general_ci NOT NULL,
  `osp2_group` varchar(255) COLLATE utf8mb4_general_ci NOT NULL,
  `osp2_namespace` varchar(255) COLLATE utf8mb4_general_ci NOT NULL,
  `osp2_time` int NOT NULL,
  `osp2_batch` int unsigned NOT NULL,
  PRIMARY KEY (`osp2_id`)
) ENGINE=InnoDB AUTO_INCREMENT=43 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_migrations`
--

LOCK TABLES `osp2_ospos_migrations` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_migrations` DISABLE KEYS */;
INSERT INTO `osp2_ospos_migrations` VALUES (1,'20170501150000','App\\Database\\Migrations\\Migration_Upgrade_To_3_1_1','development','App',1759044864,1),(2,'20170502221506','App\\Database\\Migrations\\Migration_Sales_Tax_Data','development','App',1759044864,1),(3,'20180225100000','App\\Database\\Migrations\\Migration_Upgrade_To_3_2_0','development','App',1759044864,1),(4,'20180501100000','App\\Database\\Migrations\\Migration_Upgrade_To_3_2_1','development','App',1759044865,1),(5,'20181015100000','App\\Database\\Migrations\\Migration_Attributes','development','App',1759044865,1),(6,'20190111270000','App\\Database\\Migrations\\Migration_Upgrade_To_3_3_0','development','App',1759044865,1),(7,'20190129212600','App\\Database\\Migrations\\Migration_IndiaGST','development','App',1759044865,1),(8,'20190213210000','App\\Database\\Migrations\\Migration_IndiaGST1','development','App',1759044865,1),(9,'20190220210000','App\\Database\\Migrations\\Migration_IndiaGST2','development','App',1759044865,1),(10,'20190301124900','App\\Database\\Migrations\\Migration_decimal_attribute_type','development','App',1759044865,1),(11,'20190317102600','App\\Database\\Migrations\\Migration_add_iso_4217','development','App',1759044865,1),(12,'20190427100000','App\\Database\\Migrations\\Migration_PaymentTracking','development','App',1759044865,1),(13,'20190502100000','App\\Database\\Migrations\\Migration_RefundTracking','development','App',1759044865,1),(14,'20190612100000','App\\Database\\Migrations\\Migration_DBFix','development','App',1759044865,1),(15,'20190615100000','App\\Database\\Migrations\\Migration_fix_attribute_datetime','development','App',1759044865,1),(16,'20190712150200','App\\Database\\Migrations\\Migration_fix_empty_reports','development','App',1759044865,1),(17,'20191008100000','App\\Database\\Migrations\\Migration_receipttaxindicator','development','App',1759044865,1),(18,'20191231100000','App\\Database\\Migrations\\Migration_PaymentDateFix','development','App',1759044865,1),(19,'20200125100000','App\\Database\\Migrations\\Migration_SalesChangePrice','development','App',1759044865,1),(20,'20200202000000','App\\Database\\Migrations\\Migration_TaxAmount','development','App',1759044865,1),(21,'20200215100000','App\\Database\\Migrations\\Migration_taxgroupconstraint','development','App',1759044865,1),(22,'20200508000000','App\\Database\\Migrations\\Migration_image_upload_defaults','development','App',1759044865,1),(23,'20200819000000','App\\Database\\Migrations\\Migration_modify_attr_links_constraint','development','App',1759044865,1),(24,'20201108100000','App\\Database\\Migrations\\Migration_cashrounding','development','App',1759044865,1),(25,'20201110000000','App\\Database\\Migrations\\Migration_add_item_kit_number','development','App',1759044865,1),(26,'20210103000000','App\\Database\\Migrations\\Migration_modify_session_datatype','development','App',1759044865,1),(27,'20210422000000','App\\Database\\Migrations\\Migration_database_optimizations','development','App',1759044867,1),(28,'20210422000001','App\\Database\\Migrations\\Migration_remove_duplicate_links','development','App',1759044867,1),(29,'20210714140000','App\\Database\\Migrations\\Migration_move_expenses_categories','development','App',1759044867,1),(30,'20220127000000','App\\Database\\Migrations\\Convert_to_ci4','development','App',1759044867,1),(31,'20230307000000','App\\Database\\Migrations\\IntToTinyint','development','App',1759044867,1),(32,'20230412000000','App\\Database\\Migrations\\Migration_add_missing_config','development','App',1759044867,1),(33,'20230412000001','App\\Database\\Migrations\\Migration_drop_account_number_index','development','App',1759044867,1),(34,'20240319000000','App\\Database\\Migrations\\Migration_Convert_Barcode_Types','development','App',1759044867,1),(35,'20240630000001','App\\Database\\Migrations\\Migration_fix_keys_for_db_upgrade','development','App',1759044867,1),(36,'20240826000000','App\\Database\\Migrations\\fix_duplicate_attributes','development','App',1759044867,1),(37,'20250213000000','App\\Database\\Migrations\\Migration_Attributes_fix_cascading_delete','development','App',1759044867,1),(38,'20250425000000','App\\Database\\Migrations\\Migration_sessions_migration','development','App',1759044867,1),(39,'20250519000000','App\\Database\\Migrations\\MigrationOptimizationIndices','development','App',1759044867,1),(40,'20250522000000','App\\Database\\Migrations\\AttributeLinksUniqueConstraint','development','App',1759044867,1),(41,'20250716170000','App\\Database\\Migrations\\Migration_MissingConfigKeys','development','App',1759044867,1),(42,'20250729170000','App\\Database\\Migrations\\Migration_NullableTaxCategoryId','development','App',1759044867,1);
/*!40000 ALTER TABLE `osp2_ospos_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_modules`
--

DROP TABLE IF EXISTS `osp2_ospos_modules`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_modules` (
  `osp2_name_lang_key` varchar(255) NOT NULL,
  `osp2_desc_lang_key` varchar(255) NOT NULL,
  `osp2_sort` int NOT NULL,
  `osp2_module_id` varchar(255) NOT NULL,
  PRIMARY KEY (`osp2_module_id`),
  UNIQUE KEY `osp2_desc_lang_key` (`osp2_desc_lang_key`),
  UNIQUE KEY `osp2_name_lang_key` (`osp2_name_lang_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_modules`
--

LOCK TABLES `osp2_ospos_modules` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_modules` DISABLE KEYS */;
INSERT INTO `osp2_ospos_modules` VALUES ('module_attributes','module_attributes_desc',107,'attributes'),('module_cashups','module_cashups_desc',110,'cashups'),('module_config','module_config_desc',900,'config'),('module_customers','module_customers_desc',10,'customers'),('module_employees','module_employees_desc',80,'employees'),('module_expenses','module_expenses_desc',108,'expenses'),('module_expenses_categories','module_expenses_categories_desc',109,'expenses_categories'),('module_giftcards','module_giftcards_desc',90,'giftcards'),('module_home','module_home_desc',1,'home'),('module_items','module_items_desc',20,'items'),('module_item_kits','module_item_kits_desc',30,'item_kits'),('module_messages','module_messages_desc',98,'messages'),('module_office','module_office_desc',999,'office'),('module_receivings','module_receivings_desc',60,'receivings'),('module_reports','module_reports_desc',50,'reports'),('module_sales','module_sales_desc',70,'sales'),('module_suppliers','module_suppliers_desc',40,'suppliers'),('module_taxes','module_taxes_desc',105,'taxes');
/*!40000 ALTER TABLE `osp2_ospos_modules` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_people`
--

DROP TABLE IF EXISTS `osp2_ospos_people`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_people` (
  `osp2_first_name` varchar(255) NOT NULL,
  `osp2_last_name` varchar(255) NOT NULL,
  `osp2_gender` int DEFAULT NULL,
  `osp2_phone_number` varchar(255) NOT NULL,
  `osp2_email` varchar(255) NOT NULL,
  `osp2_address_1` varchar(255) NOT NULL,
  `osp2_address_2` varchar(255) NOT NULL,
  `osp2_city` varchar(255) NOT NULL,
  `osp2_state` varchar(255) NOT NULL,
  `osp2_zip` varchar(255) NOT NULL,
  `osp2_country` varchar(255) NOT NULL,
  `osp2_comments` text NOT NULL,
  `osp2_person_id` int NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`osp2_person_id`),
  KEY `osp2_email` (`osp2_email`),
  KEY `osp2_first_name` (`osp2_first_name`,`osp2_last_name`,`osp2_email`,`osp2_phone_number`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_people`
--

LOCK TABLES `osp2_ospos_people` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_people` DISABLE KEYS */;
INSERT INTO `osp2_ospos_people` VALUES ('John','Doe',NULL,'555-555-5555','changeme@example.com','Address 1','','','','','','',1);
/*!40000 ALTER TABLE `osp2_ospos_people` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_permissions`
--

DROP TABLE IF EXISTS `osp2_ospos_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_permissions` (
  `osp2_permission_id` varchar(255) NOT NULL,
  `osp2_module_id` varchar(255) NOT NULL,
  `osp2_location_id` int DEFAULT NULL,
  PRIMARY KEY (`osp2_permission_id`),
  KEY `osp2_module_id` (`osp2_module_id`),
  KEY `osp2_ospos_permissions_ibfk_2` (`osp2_location_id`),
  CONSTRAINT `osp2_ospos_permissions_ibfk_1` FOREIGN KEY (`osp2_module_id`) REFERENCES `osp2_ospos_modules` (`osp2_module_id`) ON DELETE CASCADE,
  CONSTRAINT `osp2_ospos_permissions_ibfk_2` FOREIGN KEY (`osp2_location_id`) REFERENCES `osp2_ospos_stock_locations` (`osp2_location_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_permissions`
--

LOCK TABLES `osp2_ospos_permissions` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_permissions` DISABLE KEYS */;
INSERT INTO `osp2_ospos_permissions` VALUES ('attributes','attributes',NULL),('cashups','cashups',NULL),('config','config',NULL),('customers','customers',NULL),('employees','employees',NULL),('expenses','expenses',NULL),('expenses_categories','expenses_categories',NULL),('giftcards','giftcards',NULL),('home','home',NULL),('items','items',NULL),('items_stock','items',1),('item_kits','item_kits',NULL),('messages','messages',NULL),('office','office',NULL),('receivings','receivings',NULL),('receivings_stock','receivings',1),('reports','reports',NULL),('reports_categories','reports',NULL),('reports_customers','reports',NULL),('reports_discounts','reports',NULL),('reports_employees','reports',NULL),('reports_expenses_categories','reports',NULL),('reports_inventory','reports',NULL),('reports_items','reports',NULL),('reports_payments','reports',NULL),('reports_receivings','reports',NULL),('reports_sales','reports',NULL),('reports_sales_taxes','reports',NULL),('reports_suppliers','reports',NULL),('reports_taxes','reports',NULL),('sales','sales',NULL),('sales_change_price','sales',NULL),('sales_delete','sales',NULL),('sales_stock','sales',1),('suppliers','suppliers',NULL),('taxes','taxes',NULL);
/*!40000 ALTER TABLE `osp2_ospos_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_receivings`
--

DROP TABLE IF EXISTS `osp2_ospos_receivings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_receivings` (
  `osp2_receiving_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `osp2_supplier_id` int DEFAULT NULL,
  `osp2_employee_id` int NOT NULL DEFAULT '0',
  `osp2_comment` text NOT NULL,
  `osp2_receiving_id` int NOT NULL AUTO_INCREMENT,
  `osp2_payment_type` varchar(20) DEFAULT NULL,
  `osp2_reference` varchar(32) DEFAULT NULL,
  PRIMARY KEY (`osp2_receiving_id`),
  KEY `osp2_supplier_id` (`osp2_supplier_id`),
  KEY `osp2_employee_id` (`osp2_employee_id`),
  KEY `osp2_reference` (`osp2_reference`),
  KEY `osp2_receiving_time` (`osp2_receiving_time`),
  CONSTRAINT `osp2_ospos_receivings_ibfk_1` FOREIGN KEY (`osp2_employee_id`) REFERENCES `osp2_ospos_employees` (`osp2_person_id`),
  CONSTRAINT `osp2_ospos_receivings_ibfk_2` FOREIGN KEY (`osp2_supplier_id`) REFERENCES `osp2_ospos_suppliers` (`osp2_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_receivings`
--

LOCK TABLES `osp2_ospos_receivings` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_receivings` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_receivings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_receivings_items`
--

DROP TABLE IF EXISTS `osp2_ospos_receivings_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_receivings_items` (
  `osp2_receiving_id` int NOT NULL DEFAULT '0',
  `osp2_item_id` int NOT NULL DEFAULT '0',
  `osp2_description` varchar(30) DEFAULT NULL,
  `osp2_serialnumber` varchar(30) DEFAULT NULL,
  `osp2_line` int NOT NULL,
  `osp2_quantity_purchased` decimal(15,3) NOT NULL DEFAULT '0.000',
  `osp2_item_cost_price` decimal(15,2) NOT NULL,
  `osp2_item_unit_price` decimal(15,2) NOT NULL,
  `osp2_discount` decimal(15,2) NOT NULL DEFAULT '0.00',
  `osp2_discount_type` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_item_location` int NOT NULL,
  `osp2_receiving_quantity` decimal(15,3) NOT NULL DEFAULT '1.000',
  PRIMARY KEY (`osp2_receiving_id`,`osp2_item_id`,`osp2_line`),
  KEY `osp2_item_id` (`osp2_item_id`),
  CONSTRAINT `osp2_ospos_receivings_items_ibfk_1` FOREIGN KEY (`osp2_item_id`) REFERENCES `osp2_ospos_items` (`osp2_item_id`),
  CONSTRAINT `osp2_ospos_receivings_items_ibfk_2` FOREIGN KEY (`osp2_receiving_id`) REFERENCES `osp2_ospos_receivings` (`osp2_receiving_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_receivings_items`
--

LOCK TABLES `osp2_ospos_receivings_items` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_receivings_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_receivings_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_sales`
--

DROP TABLE IF EXISTS `osp2_ospos_sales`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_sales` (
  `osp2_sale_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `osp2_customer_id` int DEFAULT NULL,
  `osp2_employee_id` int NOT NULL DEFAULT '0',
  `osp2_comment` text NOT NULL,
  `osp2_invoice_number` varchar(32) DEFAULT NULL,
  `osp2_dinner_table_id` int DEFAULT NULL,
  `osp2_sale_id` int NOT NULL AUTO_INCREMENT,
  `osp2_quote_number` varchar(32) DEFAULT NULL,
  `osp2_sale_status` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_work_order_number` varchar(32) DEFAULT NULL,
  `osp2_sale_type` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp2_sale_id`),
  UNIQUE KEY `osp2_invoice_number` (`osp2_invoice_number`),
  KEY `osp2_customer_id` (`osp2_customer_id`),
  KEY `osp2_employee_id` (`osp2_employee_id`),
  KEY `osp2_sale_time` (`osp2_sale_time`),
  KEY `osp2_dinner_table_id` (`osp2_dinner_table_id`),
  CONSTRAINT `osp2_ospos_sales_ibfk_1` FOREIGN KEY (`osp2_employee_id`) REFERENCES `osp2_ospos_employees` (`osp2_person_id`),
  CONSTRAINT `osp2_ospos_sales_ibfk_2` FOREIGN KEY (`osp2_customer_id`) REFERENCES `osp2_ospos_customers` (`osp2_person_id`),
  CONSTRAINT `osp2_ospos_sales_ibfk_3` FOREIGN KEY (`osp2_dinner_table_id`) REFERENCES `osp2_ospos_dinner_tables` (`osp2_dinner_table_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_sales`
--

LOCK TABLES `osp2_ospos_sales` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_sales` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_sales` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_sales_items`
--

DROP TABLE IF EXISTS `osp2_ospos_sales_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_sales_items` (
  `osp2_sale_id` int NOT NULL DEFAULT '0',
  `osp2_item_id` int NOT NULL DEFAULT '0',
  `osp2_description` varchar(255) DEFAULT NULL,
  `osp2_serialnumber` varchar(30) DEFAULT NULL,
  `osp2_line` int NOT NULL DEFAULT '0',
  `osp2_quantity_purchased` decimal(15,3) NOT NULL DEFAULT '0.000',
  `osp2_item_cost_price` decimal(15,2) NOT NULL,
  `osp2_item_unit_price` decimal(15,2) NOT NULL,
  `osp2_discount` decimal(15,2) NOT NULL DEFAULT '0.00',
  `osp2_discount_type` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_item_location` int NOT NULL,
  `osp2_print_option` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp2_sale_id`,`osp2_item_id`,`osp2_line`),
  KEY `osp2_sale_id` (`osp2_sale_id`),
  KEY `osp2_item_id` (`osp2_item_id`),
  KEY `osp2_item_location` (`osp2_item_location`),
  CONSTRAINT `osp2_ospos_sales_items_ibfk_1` FOREIGN KEY (`osp2_item_id`) REFERENCES `osp2_ospos_items` (`osp2_item_id`),
  CONSTRAINT `osp2_ospos_sales_items_ibfk_2` FOREIGN KEY (`osp2_sale_id`) REFERENCES `osp2_ospos_sales` (`osp2_sale_id`),
  CONSTRAINT `osp2_ospos_sales_items_ibfk_3` FOREIGN KEY (`osp2_item_location`) REFERENCES `osp2_ospos_stock_locations` (`osp2_location_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_sales_items`
--

LOCK TABLES `osp2_ospos_sales_items` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_sales_items` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_sales_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_sales_items_taxes`
--

DROP TABLE IF EXISTS `osp2_ospos_sales_items_taxes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_sales_items_taxes` (
  `osp2_sale_id` int NOT NULL,
  `osp2_item_id` int NOT NULL,
  `osp2_line` int NOT NULL DEFAULT '0',
  `osp2_name` varchar(255) NOT NULL,
  `osp2_percent` decimal(15,4) NOT NULL DEFAULT '0.0000',
  `osp2_tax_type` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_rounding_code` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_cascade_sequence` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_item_tax_amount` decimal(15,4) NOT NULL DEFAULT '0.0000',
  `osp2_sales_tax_code_id` int DEFAULT NULL,
  `osp2_jurisdiction_id` int DEFAULT NULL,
  `osp2_tax_category_id` int DEFAULT NULL,
  PRIMARY KEY (`osp2_sale_id`,`osp2_item_id`,`osp2_line`,`osp2_name`,`osp2_percent`),
  KEY `osp2_sale_id` (`osp2_sale_id`),
  KEY `osp2_item_id` (`osp2_item_id`),
  CONSTRAINT `osp2_ospos_sales_items_taxes_ibfk_1` FOREIGN KEY (`osp2_sale_id`, `osp2_item_id`, `osp2_line`) REFERENCES `osp2_ospos_sales_items` (`osp2_sale_id`, `osp2_item_id`, `osp2_line`),
  CONSTRAINT `osp2_ospos_sales_items_taxes_ibfk_2` FOREIGN KEY (`osp2_item_id`) REFERENCES `osp2_ospos_items` (`osp2_item_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_sales_items_taxes`
--

LOCK TABLES `osp2_ospos_sales_items_taxes` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_sales_items_taxes` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_sales_items_taxes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_sales_payments`
--

DROP TABLE IF EXISTS `osp2_ospos_sales_payments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_sales_payments` (
  `osp2_payment_id` int NOT NULL AUTO_INCREMENT,
  `osp2_sale_id` int NOT NULL,
  `osp2_payment_type` varchar(40) NOT NULL,
  `osp2_payment_amount` decimal(15,2) NOT NULL,
  `osp2_cash_refund` decimal(15,2) NOT NULL DEFAULT '0.00',
  `osp2_cash_adjustment` tinyint NOT NULL DEFAULT '0',
  `osp2_employee_id` int DEFAULT NULL,
  `osp2_payment_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `osp2_reference_code` varchar(40) NOT NULL DEFAULT '',
  PRIMARY KEY (`osp2_payment_id`),
  KEY `osp2_payment_sale` (`osp2_sale_id`,`osp2_payment_type`),
  KEY `osp2_employee_id` (`osp2_employee_id`),
  KEY `osp2_payment_time` (`osp2_payment_time`),
  CONSTRAINT `osp2_ospos_sales_payments_ibfk_1` FOREIGN KEY (`osp2_sale_id`) REFERENCES `osp2_ospos_sales` (`osp2_sale_id`),
  CONSTRAINT `osp2_ospos_sales_payments_ibfk_2` FOREIGN KEY (`osp2_employee_id`) REFERENCES `osp2_ospos_employees` (`osp2_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_sales_payments`
--

LOCK TABLES `osp2_ospos_sales_payments` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_sales_payments` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_sales_payments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_sales_reward_points`
--

DROP TABLE IF EXISTS `osp2_ospos_sales_reward_points`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_sales_reward_points` (
  `osp2_id` int NOT NULL AUTO_INCREMENT,
  `osp2_sale_id` int NOT NULL,
  `osp2_earned` float NOT NULL,
  `osp2_used` float NOT NULL,
  PRIMARY KEY (`osp2_id`),
  KEY `osp2_sale_id` (`osp2_sale_id`),
  CONSTRAINT `osp2_ospos_sales_reward_points_ibfk_1` FOREIGN KEY (`osp2_sale_id`) REFERENCES `osp2_ospos_sales` (`osp2_sale_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_sales_reward_points`
--

LOCK TABLES `osp2_ospos_sales_reward_points` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_sales_reward_points` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_sales_reward_points` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_sales_taxes`
--

DROP TABLE IF EXISTS `osp2_ospos_sales_taxes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_sales_taxes` (
  `osp2_sales_taxes_id` int NOT NULL AUTO_INCREMENT,
  `osp2_sale_id` int NOT NULL,
  `osp2_jurisdiction_id` int DEFAULT NULL,
  `osp2_tax_category_id` int DEFAULT NULL,
  `osp2_tax_type` smallint NOT NULL,
  `osp2_tax_group` varchar(32) NOT NULL,
  `osp2_sale_tax_basis` decimal(15,4) NOT NULL,
  `osp2_sale_tax_amount` decimal(15,4) NOT NULL,
  `osp2_print_sequence` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_name` varchar(255) NOT NULL,
  `osp2_tax_rate` decimal(15,4) NOT NULL,
  `osp2_sales_tax_code_id` int DEFAULT NULL,
  `osp2_rounding_code` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp2_sales_taxes_id`),
  KEY `osp2_print_sequence` (`osp2_sale_id`,`osp2_print_sequence`,`osp2_tax_group`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_sales_taxes`
--

LOCK TABLES `osp2_ospos_sales_taxes` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_sales_taxes` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_sales_taxes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_sessions`
--

DROP TABLE IF EXISTS `osp2_ospos_sessions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_sessions` (
  `osp2_id` varchar(128) NOT NULL,
  `osp2_ip_address` varchar(45) NOT NULL,
  `osp2_timestamp` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `osp2_data` blob NOT NULL,
  PRIMARY KEY (`osp2_id`,`osp2_ip_address`),
  KEY `osp2_ospos_sessions_timestamp` (`osp2_timestamp`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_sessions`
--

LOCK TABLES `osp2_ospos_sessions` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_sessions` DISABLE KEYS */;
INSERT INTO `osp2_ospos_sessions` VALUES ('ospos_session:0b3f0a5f71bcf87135c1c6b8e81f773e','127.0.0.1','2025-09-28 07:36:26',_binary '__ci_last_regenerate|i:1759044867;_ci_previous_url|s:24:\"https://localhost/office\";person_id|s:1:\"1\";menu_group|s:6:\"office\";allow_temp_items|i:0;item_location|s:1:\"1\";');
/*!40000 ALTER TABLE `osp2_ospos_sessions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_stock_locations`
--

DROP TABLE IF EXISTS `osp2_ospos_stock_locations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_stock_locations` (
  `osp2_location_id` int NOT NULL AUTO_INCREMENT,
  `osp2_location_name` varchar(255) DEFAULT NULL,
  `osp2_deleted` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp2_location_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_stock_locations`
--

LOCK TABLES `osp2_ospos_stock_locations` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_stock_locations` DISABLE KEYS */;
INSERT INTO `osp2_ospos_stock_locations` VALUES (1,'stock',0);
/*!40000 ALTER TABLE `osp2_ospos_stock_locations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_suppliers`
--

DROP TABLE IF EXISTS `osp2_ospos_suppliers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_suppliers` (
  `osp2_person_id` int NOT NULL,
  `osp2_company_name` varchar(255) NOT NULL,
  `osp2_agency_name` varchar(255) NOT NULL,
  `osp2_account_number` varchar(255) DEFAULT NULL,
  `osp2_tax_id` varchar(32) NOT NULL DEFAULT '',
  `osp2_deleted` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_category` tinyint(1) NOT NULL,
  PRIMARY KEY (`osp2_person_id`),
  UNIQUE KEY `osp2_account_number` (`osp2_account_number`),
  KEY `osp2_category` (`osp2_category`),
  KEY `osp2_company_name` (`osp2_company_name`,`osp2_deleted`),
  CONSTRAINT `osp2_ospos_suppliers_ibfk_1` FOREIGN KEY (`osp2_person_id`) REFERENCES `osp2_ospos_people` (`osp2_person_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_suppliers`
--

LOCK TABLES `osp2_ospos_suppliers` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_suppliers` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_suppliers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_tax_categories`
--

DROP TABLE IF EXISTS `osp2_ospos_tax_categories`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_tax_categories` (
  `osp2_tax_category_id` int NOT NULL AUTO_INCREMENT,
  `osp2_tax_category` varchar(32) NOT NULL,
  `osp2_tax_group_sequence` tinyint(1) NOT NULL,
  `osp2_deleted` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp2_tax_category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_tax_categories`
--

LOCK TABLES `osp2_ospos_tax_categories` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_tax_categories` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_tax_categories` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_tax_codes`
--

DROP TABLE IF EXISTS `osp2_ospos_tax_codes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_tax_codes` (
  `osp2_tax_code_id` int NOT NULL AUTO_INCREMENT,
  `osp2_tax_code` varchar(32) NOT NULL,
  `osp2_tax_code_name` varchar(255) NOT NULL DEFAULT '',
  `osp2_city` varchar(255) NOT NULL DEFAULT '',
  `osp2_state` varchar(255) NOT NULL DEFAULT '',
  `osp2_deleted` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp2_tax_code_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_tax_codes`
--

LOCK TABLES `osp2_ospos_tax_codes` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_tax_codes` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_tax_codes` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_tax_jurisdictions`
--

DROP TABLE IF EXISTS `osp2_ospos_tax_jurisdictions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_tax_jurisdictions` (
  `osp2_jurisdiction_id` int NOT NULL AUTO_INCREMENT,
  `osp2_jurisdiction_name` varchar(255) DEFAULT NULL,
  `osp2_tax_group` varchar(32) NOT NULL,
  `osp2_tax_type` smallint NOT NULL,
  `osp2_reporting_authority` varchar(255) DEFAULT NULL,
  `osp2_tax_group_sequence` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_cascade_sequence` tinyint(1) NOT NULL DEFAULT '0',
  `osp2_deleted` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp2_jurisdiction_id`),
  UNIQUE KEY `osp2_tax_jurisdictions_uq1` (`osp2_tax_group`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_tax_jurisdictions`
--

LOCK TABLES `osp2_ospos_tax_jurisdictions` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_tax_jurisdictions` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_tax_jurisdictions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_ospos_tax_rates`
--

DROP TABLE IF EXISTS `osp2_ospos_tax_rates`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_ospos_tax_rates` (
  `osp2_tax_rate_id` int NOT NULL AUTO_INCREMENT,
  `osp2_rate_tax_code_id` int NOT NULL,
  `osp2_rate_tax_category_id` int NOT NULL,
  `osp2_rate_jurisdiction_id` int NOT NULL,
  `osp2_tax_rate` decimal(15,4) NOT NULL DEFAULT '0.0000',
  `osp2_tax_rounding_code` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`osp2_tax_rate_id`),
  KEY `osp2_rate_tax_category_id` (`osp2_rate_tax_category_id`),
  KEY `osp2_rate_tax_code_id` (`osp2_rate_tax_code_id`),
  KEY `osp2_rate_jurisdiction_id` (`osp2_rate_jurisdiction_id`),
  CONSTRAINT `osp2_ospos_tax_rates_ibfk_1` FOREIGN KEY (`osp2_rate_tax_category_id`) REFERENCES `osp2_ospos_tax_categories` (`osp2_tax_category_id`),
  CONSTRAINT `osp2_ospos_tax_rates_ibfk_2` FOREIGN KEY (`osp2_rate_tax_code_id`) REFERENCES `osp2_ospos_tax_codes` (`osp2_tax_code_id`),
  CONSTRAINT `osp2_ospos_tax_rates_ibfk_3` FOREIGN KEY (`osp2_rate_jurisdiction_id`) REFERENCES `osp2_ospos_tax_jurisdictions` (`osp2_jurisdiction_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_ospos_tax_rates`
--

LOCK TABLES `osp2_ospos_tax_rates` WRITE;
/*!40000 ALTER TABLE `osp2_ospos_tax_rates` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_ospos_tax_rates` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_password_resets`
--

DROP TABLE IF EXISTS `osp2_password_resets`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_password_resets` (
  `osp2_email` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `osp2_token` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `osp2_created_at` timestamp NULL DEFAULT NULL,
  KEY `osp2_password_resets_email_index` (`osp2_email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_password_resets`
--

LOCK TABLES `osp2_password_resets` WRITE;
/*!40000 ALTER TABLE `osp2_password_resets` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_password_resets` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_personal_access_tokens`
--

DROP TABLE IF EXISTS `osp2_personal_access_tokens`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_personal_access_tokens` (
  `osp2_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `osp2_tokenable_type` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `osp2_tokenable_id` bigint unsigned NOT NULL,
  `osp2_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `osp2_token` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `osp2_abilities` text COLLATE utf8mb4_unicode_ci,
  `osp2_last_used_at` timestamp NULL DEFAULT NULL,
  `osp2_created_at` timestamp NULL DEFAULT NULL,
  `osp2_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`osp2_id`),
  UNIQUE KEY `osp2_personal_access_tokens_token_unique` (`osp2_token`),
  KEY `osp2_personal_access_tokens_tokenable_type_tokenable_id_index` (`osp2_tokenable_type`,`osp2_tokenable_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_personal_access_tokens`
--

LOCK TABLES `osp2_personal_access_tokens` WRITE;
/*!40000 ALTER TABLE `osp2_personal_access_tokens` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_personal_access_tokens` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_settings`
--

DROP TABLE IF EXISTS `osp2_settings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_settings` (
  `osp2_id` int NOT NULL AUTO_INCREMENT,
  `osp2_item` varchar(255) NOT NULL,
  `osp2_value` text,
  `osp2_created_at` timestamp NULL DEFAULT NULL,
  `osp2_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`osp2_id`)
) ENGINE=InnoDB AUTO_INCREMENT=32 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_settings`
--

LOCK TABLES `osp2_settings` WRITE;
/*!40000 ALTER TABLE `osp2_settings` DISABLE KEYS */;
INSERT INTO `osp2_settings` VALUES (17,'site_name','TastyIgniter',NULL,NULL),(18,'site_email','admin@example.com',NULL,NULL),(19,'site_timezone','Europe/Paris',NULL,NULL),(20,'default_language','fr',NULL,NULL),(21,'site_theme','default',NULL,NULL),(22,'enable_registration','1',NULL,NULL),(23,'site_phone','0100000000',NULL,NULL),(24,'maintenance_mode','0',NULL,NULL),(25,'site_logo','',NULL,NULL),(26,'currency_code','EUR',NULL,NULL),(27,'currency_symbol','€',NULL,NULL),(28,'date_format','d/m/Y',NULL,NULL),(29,'time_format','H:i',NULL,NULL),(30,'site_address','Adresse du restaurant',NULL,NULL),(31,'site_description','Bienvenue sur TastyIgniter !',NULL,NULL);
/*!40000 ALTER TABLE `osp2_settings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `osp2_users`
--

DROP TABLE IF EXISTS `osp2_users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `osp2_users` (
  `osp2_id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `osp2_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `osp2_email` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `osp2_email_verified_at` timestamp NULL DEFAULT NULL,
  `osp2_password` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `osp2_remember_token` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `osp2_created_at` timestamp NULL DEFAULT NULL,
  `osp2_updated_at` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`osp2_id`),
  UNIQUE KEY `osp2_users_email_unique` (`osp2_email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `osp2_users`
--

LOCK TABLES `osp2_users` WRITE;
/*!40000 ALTER TABLE `osp2_users` DISABLE KEYS */;
/*!40000 ALTER TABLE `osp2_users` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-09-28 17:12:47
