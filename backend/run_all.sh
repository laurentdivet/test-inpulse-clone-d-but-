#!/bin/bash
# Script global d'orchestration Inpulse-AI Clone
# Exécute toutes les étapes du pipeline en une commande

set -e  # stop si erreur

# Créer dossier logs si non existant
mkdir -p logs
LOGFILE="logs/pipeline_nightly.log"

echo "🚀 Lancement du pipeline global..." | tee -a "$LOGFILE"

# 1. Rafraîchir les vues SQL
echo "🔄 Rafraîchissement des vues..." | tee -a "$LOGFILE"
venv/bin/python scripts/refresh_views.py 2>&1 | tee -a "$LOGFILE"

# 2. Préparer le dataset
echo "📊 Préparation des données..." | tee -a "$LOGFILE"
venv/bin/python scripts/prepare_data.py 2>&1 | tee -a "$LOGFILE"

# 3. Lancer la prévision
echo "📈 Génération des prévisions..." | tee -a "$LOGFILE"
venv/bin/python scripts/run_forecast.py 2>&1 | tee -a "$LOGFILE"

# 4. (optionnel) Rafraîchir encore les vues si prévisions insérées
echo "🔄 Mise à jour dashboard (forecast inclus)..." | tee -a "$LOGFILE"
venv/bin/python scripts/refresh_views.py 2>&1 | tee -a "$LOGFILE"

echo "✅ Pipeline terminé avec succès." | tee -a "$LOGFILE"

# 5. Rotation des logs
if [ -x /usr/local/sbin/logrotate ]; then
    /usr/local/sbin/logrotate -s logrotate.status logrotate.conf || true
fi
