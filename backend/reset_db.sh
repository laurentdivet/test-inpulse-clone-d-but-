#!/bin/bash
set -e

DB_NAME="inpulse"
DB_USER="root"       # ou inpulse_app si tu veux avec le bon mot de passe
DB_PASS=""           # complète si nécessaire
DB_HOST="localhost"

echo "🚀 Reset complet de la base $DB_NAME"

# 1️⃣ Supprimer et recréer la base
echo "💥 Suppression de la base si existante..."
mysql -u $DB_USER -p$DB_PASS -h $DB_HOST -e "DROP DATABASE IF EXISTS $DB_NAME;"

echo "📦 Création de la base..."
mysql -u $DB_USER -p$DB_PASS -h $DB_HOST -e "CREATE DATABASE $DB_NAME;"

# 2️⃣ Supprimer toutes les anciennes migrations
echo "🧹 Nettoyage des migrations..."
rm -f migrations/versions/*.py

# 3️⃣ Générer une nouvelle migration complète
echo "📝 Génération migration init..."
venv/bin/alembic revision --autogenerate -m "init full schema"

# 4️⃣ Appliquer la migration
echo "📥 Upgrade head..."
venv/bin/alembic upgrade head

# 5️⃣ Vérifier avec test_db.py
echo "🔍 Vérification avec test_db.py..."
venv/bin/python test_db.py
