#!/usr/bin/env bash
# ==========================================================
# 🔄 Délice'Go — Gestion des environnements
# Auteur : Laurent Divet
# Version : v13.3
# ----------------------------------------------------------
# Permet de basculer entre :
#   - environnement local  (Mac / Homebrew MySQL)
#   - environnement docker (Production / Conteneur MySQL)
# ==========================================================

set -e

ENV_FILE=".env"
LOCAL_ENV_FILE=".env.local"
PROD_ENV_FILE=".env.prod"

# ==========================================================
# 🧠 Fonctions utilitaires
# ==========================================================

function header() {
  echo ""
  echo "=========================================================="
  echo "  $1"
  echo "=========================================================="
}

function switch_to_local() {
  header "🏡 Passage en mode LOCAL (MySQL 127.0.0.1:3306)"
  cp "$LOCAL_ENV_FILE" "$ENV_FILE"
  echo "✅ Fichier .env mis à jour pour l'environnement local."
}

function switch_to_prod() {
  header "🚀 Passage en mode DOCKER / PRODUCTION (MySQL db:3306)"
  cp "$PROD_ENV_FILE" "$ENV_FILE"
  echo "✅ Fichier .env mis à jour pour l'environnement Docker/production."
}

function show_status() {
  header "📋 État actuel de l’environnement"
  grep -E "DB_HOST|DB_PORT|DATABASE_URL" "$ENV_FILE" || echo "⚠️  Aucun .env actif trouvé."
  echo ""
}

# ==========================================================
# 🧭 Menu principal
# ==========================================================
header "🔧 Sélecteur d’environnement Délice'Go (v13.3)"

if [ ! -f "$LOCAL_ENV_FILE" ] || [ ! -f "$PROD_ENV_FILE" ]; then
  echo "❌ Fichiers $LOCAL_ENV_FILE ou $PROD_ENV_FILE manquants."
  echo "Crée-les à partir du modèle suivant :"
  echo "  - .env.local → pour usage Mac (127.0.0.1:3306)"
  echo "  - .env.prod  → pour usage Docker (db:3306)"
  exit 1
fi

echo ""
echo "Choisis ton environnement :"
echo "  1️⃣  Local (Mac / Homebrew MySQL)"
echo "  2️⃣  Docker / Production"
echo "  3️⃣  Afficher l’état actuel"
echo ""

read -p "➡️  Ton choix [1-3] : " choice

case $choice in
  1)
    switch_to_local
    ;;
  2)
    switch_to_prod
    ;;
  3)
    show_status
    ;;
  *)
    echo "❌ Choix invalide."
    exit 1
    ;;
esac

echo ""
echo "✅ Opération terminée avec succès."
