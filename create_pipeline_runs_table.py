#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script pour créer la table pipeline_runs dans inpulse_test
"""

import mysql.connector
import os

# Configuration
DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_USER = "inpulse"
DB_PASSWORD = "SuperMotDePasseAI2025!"
DB_NAME = "inpulse_test"

# SQL pour créer la table
CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS `pipeline_runs` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `run_type` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'running',
  `triggered_by` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `log_path` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `message` text COLLATE utf8mb4_unicode_ci,
  `duration_seconds` float DEFAULT NULL,
  `user_id` bigint unsigned DEFAULT NULL,
  `start_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `end_time` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `ix_pipelinerun_type` (`run_type`),
  KEY `ix_pipelinerun_status` (`status`),
  KEY `ix_pipelinerun_created_at` (`created_at`),
  KEY `ix_pipelinerun_user_id` (`user_id`),
  KEY `ix_pipeline_runs_start_time` (`start_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""

def main():
    try:
        # Connexion à MySQL
        conn = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        
        cursor = conn.cursor()
        
        print(f"✅ Connexion à {DB_NAME} réussie")
        
        # Créer la table
        cursor.execute(CREATE_TABLE_SQL)
        print("✅ Table pipeline_runs créée avec succès")
        
        # Vérifier que la table existe
        cursor.execute("SHOW TABLES LIKE 'pipeline_runs'")
        result = cursor.fetchone()
        
        if result:
            print("✅ Table pipeline_runs confirmée dans inpulse_test")
        else:
            print("❌ Table pipeline_runs non trouvée")
            
        conn.commit()
        
    except mysql.connector.Error as e:
        print(f"❌ Erreur MySQL: {e}")
    except Exception as e:
        print(f"❌ Erreur: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()
            print("🔚 Connexion fermée")

if __name__ == "__main__":
    main()