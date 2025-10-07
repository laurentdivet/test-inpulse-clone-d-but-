#!/usr/bin/env python3
"""
============================================================
Module : notifications.py
------------------------------------------------------------
🎯 Gère les notifications du pipeline (Slack + console fallback)

Fonctionnalités :
- Envoi de messages vers un webhook Slack (niveau info, warning, error)
- Fallback automatique sur la console si Slack n’est pas configuré
- Intégré au logger central du backend
============================================================
"""

import os
import json
import urllib.request
from core.logger import get_logger  # ✅ Import absolu cohérent

# ============================================================
# ⚙️ Configuration
# ============================================================
log = get_logger("notifications")
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")


# ============================================================
# 📨 Notification principale
# ============================================================
def notify(title: str, message: str, level: str = "info"):
    """
    Envoie une notification Slack, sinon logue localement.

    Args:
        title (str): Titre de la notification
        message (str): Contenu du message
        level (str): Niveau ('info', 'warning', 'error')
    """
    payload = {
        "text": f"*{title}*\n{message}",
        "mrkdwn": True,
    }

    if SLACK_WEBHOOK_URL:
        try:
            req = urllib.request.Request(
                SLACK_WEBHOOK_URL,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            urllib.request.urlopen(req, timeout=10)
            log.info(f"📤 Slack notification envoyée : {title}")
            return True

        except Exception as e:
            log.warning(f"⚠️ Slack notify failed: {e}")
            # continue fallback to console

    # --- Fallback console ---
    level_func = getattr(log, level if level in ("info", "warning", "error") else "info")
    level_func(f"NOTIFY (fallback): {title} — {message}")
    return False


# ============================================================
# 🧪 Exemple d’utilisation directe
# ============================================================
if __name__ == "__main__":
    notify("Test Notification ✅", "Ceci est un test depuis le module notifications.py", level="info")
    notify("Alerte ⚠️", "Un problème est survenu dans le pipeline.", level="warning")
    notify("Erreur ❌", "Le modèle XGBoost n’a pas pu être chargé.", level="error")
