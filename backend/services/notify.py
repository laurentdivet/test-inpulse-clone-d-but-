#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📢 Module : notify.py
------------------------------------------------------------
Notifications centralisées (Slack / Discord / Email)
utilisées par le pipeline Inpulse-AI Clone.
============================================================
"""

import os
import requests
from datetime import datetime
from dotenv import load_dotenv

# Charger .env à la racine
load_dotenv(os.path.join(os.path.dirname(__file__), "../../.env"))

# Slack webhook
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")


def notify_slack(message: str, title: str = "Inpulse-AI Clone", type_: str = "info"):
    """
    Envoie un message sur Slack (avec fallback console).
    type_ : "info", "success", "error"
    """
    if not SLACK_WEBHOOK_URL:
        print("⚠️  Slack non configuré (SLACK_WEBHOOK_URL manquant).")
        return False

    emoji, color = {
        "success": ("✅", "#2ECC71"),
        "error": ("❌", "#E74C3C"),
        "info": ("ℹ️", "#3498DB"),
    }.get(type_, ("ℹ️", "#3498DB"))

    payload = {
        "attachments": [
            {
                "color": color,
                "text": f"{emoji} *{title}*\n{message}\n🕒 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            }
        ]
    }

    try:
        response = requests.post(SLACK_WEBHOOK_URL, json=payload, timeout=5)
        if response.status_code == 200:
            print("💬 Notification Slack envoyée avec succès.")
            return True
        else:
            print(f"⚠️ Erreur Slack HTTP {response.status_code}: {response.text}")
            return False
    except Exception as e:
        print(f"💥 Erreur lors de l’envoi Slack : {e}")
        return False


def notify_discord(message: str, title: str = "Inpulse-AI Clone", type_: str = "info"):
    """Envoie une notification Discord si configurée."""
    if not DISCORD_WEBHOOK_URL:
        return False

    emoji = {"success": "✅", "error": "❌", "info": "ℹ️"}.get(type_, "ℹ️")

    data = {"content": f"{emoji} **{title}**\n{message}\n🕒 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"}

    try:
        requests.post(DISCORD_WEBHOOK_URL, json=data, timeout=5)
        print("💬 Notification Discord envoyée.")
        return True
    except Exception as e:
        print(f"💥 Erreur Discord : {e}")
        return False


def notify_all(message: str, title: str = "Inpulse-AI Clone", type_: str = "info"):
    """Envoie la notification à tous les canaux disponibles."""
    ok_slack = notify_slack(message, title, type_)
    ok_discord = notify_discord(message, title, type_)
    if not any([ok_slack, ok_discord]):
        print(f"📣 {type_.upper()} — {title}: {message}")


# === Exemple d'utilisation ===
if __name__ == "__main__":
    notify_all("🚀 Test de notification depuis notify.py", "Inpulse-AI Clone", "success")
