#!/usr/bin/env bash
set -euo pipefail

# ============================================================
# 🩺 Vérification complète du backend Délice'Go
# ------------------------------------------------------------
# Vérifie :
#   • Conteneurs Docker actifs
#   • Connexion MySQL (avec variables Docker)
#   • Version Alembic à jour
#   • Accessibilité API FastAPI et dashboards
# ============================================================

GREEN="\033[0;32m"
YELLOW="\033[1;33m"
RED="\033[0;31m"
RESET="\033[0m"

echo "============================================================"
echo -e "🩺 ${YELLOW}Vérification complète du backend Délice'Go${RESET}"
echo "------------------------------------------------------------"
DATE=$(date '+%Y-%m-%d %H:%M:%S')
echo "⏰ Lancement : $DATE"
echo "============================================================"

# Vérifie si les conteneurs existent
echo -e "${YELLOW}🔍 Vérification des conteneurs Docker...${RESET}"
if docker ps --format "{{.Names}}" | grep -Eq "inpulse_api|inpulse_db"; then
  docker ps --format "table {{.Names}}\t{{.Status}}" | grep -E "inpulse_api|inpulse_db"
  echo -e "✅ ${GREEN}Conteneurs détectés.${RESET}"
else
  echo -e "❌ ${RED}Conteneurs non trouvés ! Lance : docker compose up -d${RESET}"
  exit 1
fi

# Vérifie la connexion MySQL (en utilisant les variables du conteneur)
echo "------------------------------------------------------------"
echo -e "${YELLOW}🧩 Test de la base MySQL...${RESET}"
if docker exec -i inpulse_db sh -c 'mysql -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" -D "$MYSQL_DATABASE" -e "SELECT NOW() AS current_time, DATABASE() AS active_db;"' > /dev/null 2>&1; then
  echo -e "✅ ${GREEN}Connexion MySQL OK.${RESET}"
else
  echo -e "❌ ${RED}Erreur : Impossible de se connecter à MySQL.${RESET}"
  exit 1
fi

# Vérifie la version Alembic
echo "------------------------------------------------------------"
echo -e "${YELLOW}🧠 Vérification de la version Alembic...${RESET}"
if docker exec -i inpulse_api bash -c "alembic current" 2>/dev/null | grep -q 'fe7e6435cb99'; then
  echo -e "✅ ${GREEN}Alembic à jour (version fe7e6435cb99).${RESET}"
else
  echo -e "⚠️  ${YELLOW}Attention : version Alembic différente ou non détectée.${RESET}"
fi

# Vérifie la santé de l’API
echo "------------------------------------------------------------"
echo -e "${YELLOW}🌐 Vérification de l’API FastAPI...${RESET}"
if curl -fs http://127.0.0.1:8000/docs > /dev/null; then
  echo -e "✅ ${GREEN}API FastAPI accessible sur http://127.0.0.1:8000${RESET}"
else
  echo -e "❌ ${RED}API FastAPI injoignable sur http://127.0.0.1:8000${RESET}"
fi

# Vérifie le dashboard principal
echo "------------------------------------------------------------"
echo -e "${YELLOW}📊 Vérification des dashboards...${RESET}"
if curl -fs http://127.0.0.1:8000/dashboard/overview > /dev/null; then
  echo -e "✅ ${GREEN}Dashboard overview disponible.${RESET}"
else
  echo -e "⚠️  ${YELLOW}Dashboard overview non accessible (peut être en initialisation).${RESET}"
fi

END_DATE=$(date '+%Y-%m-%d %H:%M:%S')
echo "============================================================"
echo -e "✅ ${GREEN}Vérification terminée avec succès.${RESET}"
echo "🕒 Fin : $END_DATE"
echo "============================================================"
