#!/usr/bin/env bash
set -euo pipefail

ENV_FILE=".env"
TIMESTAMP=$(date +"%Y%m%d%H%M%S")
BACKUP="${ENV_FILE}.bak.${TIMESTAMP}"

if [ ! -f "$ENV_FILE" ]; then
  echo "❌ $ENV_FILE introuvable dans le répertoire courant. Place-toi dans le dossier contenant .env"
  exit 1
fi

# backup
cp "$ENV_FILE" "$BACKUP"
echo "✅ Sauvegarde créée : $BACKUP"

# générer secrets via python (urlsafe)
NEW_SECRET_KEY=$(python - <<'PY'
import secrets
print(secrets.token_urlsafe(64))
PY
)

NEW_EXPORT_TOKEN=$(python - <<'PY'
import secrets
print(secrets.token_urlsafe(32))
PY
)

# helper pour remplacer ou ajouter une variable dans .env
python - <<PY
from pathlib import Path
import re
env_path = Path("${ENV_FILE}")
text = env_path.read_text()

def set_kv(text, key, value):
    pattern = re.compile(r'(?m)^' + re.escape(key) + r'=.*$')
    if pattern.search(text):
        return pattern.sub(f"{key}={value}", text)
    else:
        if text and not text.endswith("\n"):
            text += "\n"
        return text + f"{key}={value}\n"

text = set_kv(text, "SECRET_KEY", "${NEW_SECRET_KEY}")
text = set_kv(text, "EXPORT_TOKEN", "${NEW_EXPORT_TOKEN}")
env_path.write_text(text)
print("✅ .env mis à jour : SECRET_KEY et EXPORT_TOKEN remplacés")
PY

# restreindre les permissions
chmod 600 "$ENV_FILE"
echo "🔒 Permissions de $ENV_FILE réglées sur 600"

echo
echo "🔐 NOUVEAUX SECRETS (copie-les et range-les en lieu sûr) :"
echo "SECRET_KEY=${NEW_SECRET_KEY}"
echo "EXPORT_TOKEN=${NEW_EXPORT_TOKEN}"
echo
echo "⚠️ Pense à mettre à jour tous les scripts/cron/automatisations qui utilisaient l'ancien token."
echo "Relance ton app : source venv/bin/activate && python dashboard_web.py (ou redémarre ton service)."
