#!/bin/bash

# Charger les variables d'environnement
export ENVIRONMENT=test
export DATABASE_URL="mysql+pymysql://inpulse:SuperMotDePasseAI2025!@127.0.0.1:3306/inpulse_test"
export PYTHONPATH=".:backend:$PYTHONPATH"

# Exécuter l'audit
echo "🔍 Audit ORM vs DB (base de test inpulse_test)..."
/Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone/venv/bin/python backend/scripts/audit_schema_orm_vs_db.py
