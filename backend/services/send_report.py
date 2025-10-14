#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📧 Module : send_report.py  (v1.1-stable)
------------------------------------------------------------
Génération et envoi de rapports (KPI & Recommandations)
 - Génère un rapport Excel des ventes (KPI)
 - Envoie le rapport par email (SMTP)
 - Fournit une fonction placeholder pour l’envoi des
   recommandations d’achat (purchase_reco)
============================================================
"""

import os
import smtplib
import xlsxwriter
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv
from sqlalchemy import func
from backend.db import SessionLocal
from backend.models import Sale

# ============================================================
# ⚙️ Configuration SMTP via .env
# ============================================================
load_dotenv()

EMAIL_HOST = os.getenv("EMAIL_HOST", "smtp.gmail.com")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", 587))
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
EMAIL_TO = os.getenv("EMAIL_TO", "destinataire@example.com")


# ============================================================
# 📊 Génération d’un rapport Excel KPI simple
# ============================================================
def generate_excel(path: str = "dashboard.xlsx") -> str:
    """Génère un rapport Excel avec les KPI de ventes."""
    db = SessionLocal()
    try:
        total_sales = db.query(func.sum(Sale.total)).scalar() or 0
        total_orders = db.query(func.count(Sale.id)).scalar() or 0
    finally:
        db.close()

    wb = xlsxwriter.Workbook(path)
    sh = wb.add_worksheet("KPIs")
    sh.write("A1", "KPI")
    sh.write("B1", "Valeur")
    sh.write("A2", "CA Total (€)")
    sh.write("B2", total_sales)
    sh.write("A3", "Nombre de ventes")
    sh.write("B3", total_orders)
    wb.close()

    print(f"✅ Rapport Excel généré : {path}")
    return path


# ============================================================
# 📬 Envoi d’un email avec pièce jointe
# ============================================================
def send_email_with_attachment(file_path: str) -> None:
    """Envoie un email contenant le fichier Excel généré."""
    msg = MIMEMultipart()
    msg["From"] = EMAIL_USER
    msg["To"] = EMAIL_TO
    msg["Subject"] = "📊 Rapport Dashboard DéliceGo"

    with open(file_path, "rb") as f:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header(
            "Content-Disposition",
            f"attachment; filename={os.path.basename(file_path)}"
        )
        msg.attach(part)

    with smtplib.SMTP(EMAIL_HOST, EMAIL_PORT) as s:
        s.starttls()
        s.login(EMAIL_USER, EMAIL_PASS)
        s.sendmail(EMAIL_USER, EMAIL_TO, msg.as_string())

    print(f"📧 Email envoyé à {EMAIL_TO} avec le rapport {file_path}")


# ============================================================
# 🧾 Rapport de recommandations d’achat (placeholder)
# ============================================================
def send_purchase_reco_report(to_emails: list, report_content: str) -> bool:
    """
    Envoie un rapport de recommandations d'achat aux destinataires spécifiés.
    Version simplifiée : affichage console (simulation d’envoi).
    """
    try:
        print("📤 Envoi du rapport de recommandations d'achat...")
        print(f"Destinataires : {', '.join(to_emails)}")
        print("Contenu du rapport :")
        print(report_content)
        print("✅ Rapport envoyé (simulation réussie)")
        return True
    except Exception as e:
        print(f"❌ Erreur lors de l'envoi du rapport : {e}")
        return False


# ============================================================
# 🧪 Exécution directe (test manuel)
# ============================================================
if __name__ == "__main__":
    path = generate_excel()
    send_email_with_attachment(path)
