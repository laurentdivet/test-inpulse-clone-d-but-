#!/usr/bin/env python3
# ============================================================
# 📢 Module : notify_all.py
# ------------------------------------------------------------
# Système de notification unifié (Slack + Discord + Email)
# pour Inpulse-AI Clone (utilisable par pipeline ou API).
#
# Usage :
#   from backend.services.notify_all import notify
#   notify("success", "Pipeline nightly terminé ✅", "Inpulse-AI Clone")
# ============================================================

import os
import json
import smtplib
from email.mime.text import MIMEText
from datetime import datetime
from dotenv import load_dotenv
import requests
from pathlib import Path

# === Chargement du .env ===
BASE_DIR = Path(__file__).resolve().parents[2]  # .../test_inpulse_clone/
ENV_PATH = BASE_DIR / ".env"
if ENV_PATH.exists():
    load_dotenv(ENV_PATH)

# === Configuration ===
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")
SMTP_SERVER = os.getenv("SMTP_SERVER", "localhost")
SMTP_PORT = int(os.getenv("SMTP_PORT", "25"))
EMAIL_SENDER = os.getenv("EMAIL_SENDER", "no-reply@inpulse.local")

LOG_DIR = BASE_DIR / "backend" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "notifications.log"


def log_local(level: str, title: str, message: str):
    """Écrit la notification dans un log local."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {level.upper()} | {title} | {message}\n")


def notify(level: str, message: str, title: str = "Inpulse-AI Clone"):
    """Envoie une notification Slack / Discord / Email + log local."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # === Style visuel ===
    styles = {
        "success": {"emoji": "✅", "color": "#2ECC71"},
        "error": {"emoji": "❌", "color": "#E74C3C"},
        "warning": {"emoji": "⚠️", "color": "#F1C40F"},
        "info": {"emoji": "ℹ️", "color": "#3498DB"},
    }
    style = styles.get(level.lower(), styles["info"])

    text_markdown = f"{style['emoji']} *{title}*\n{message}\n🕒 _{timestamp}_"

    ok_any = False

    # === Slack ===
    if SLACK_WEBHOOK_URL:
        payload = {
            "attachments": [
                {
                    "color": style["color"],
                    "blocks": [
                        {
                            "type": "section",
                            "text": {"type": "mrkdwn", "text": text_markdown},
                        }
                    ],
                }
            ]
        }
        try:
            r = requests.post(SLACK_WEBHOOK_URL, json=payload, timeout=5)
            if r.status_code == 200:
                print("💬 Notification Slack envoyée.")
                ok_any = True
        except Exception as e:
            print(f"⚠️ Erreur Slack : {e}")

    # === Discord ===
    if DISCORD_WEBHOOK_URL:
        payload = {"content": f"{style['emoji']} **{title}**\n{message}\n🕒 {timestamp}"}
        try:
            r = requests.post(DISCORD_WEBHOOK_URL, json=payload, timeout=5)
            if r.status_code == 204:
                print("💬 Notification Discord envoyée.")
                ok_any = True
        except Exception as e:
            print(f"⚠️ Erreur Discord : {e}")

    # === Email ===
    if ADMIN_EMAIL:
        subject = f"[Inpulse-AI] [{level.upper()}] {title}"
        body = f"{message}\n\n🕒 {timestamp}\n\n— Inpulse-AI Clone"
        try:
            msg = MIMEText(body)
            msg["Subject"] = subject
            msg["From"] = EMAIL_SENDER
            msg["To"] = ADMIN_EMAIL
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=10) as server:
                server.sendmail(EMAIL_SENDER, [ADMIN_EMAIL], msg.as_string())
            print(f"📩 Email envoyé à {ADMIN_EMAIL}.")
            ok_any = True
        except Exception as e:
            print(f"⚠️ Erreur d’envoi email : {e}")

    # === Fallback local ===
    if not ok_any:
        print(f"💬 Fallback : {style['emoji']} {title} — {message}")
    log_local(level, title, message)


if __name__ == "__main__":
    # Exemple de test manuel
    notify("success", "Pipeline nightly terminé sans erreur ✅", "Inpulse-AI Clone")
    notify("error", "Erreur durant la phase de training ❌", "Train Model")
    notify("warning", "Le cron hourly n’a pas tourné depuis 3h ⚠️", "Cron Healthcheck")
    notify("info", "Nouvelle version du modèle déployée 🚀", "MLOps Update")
