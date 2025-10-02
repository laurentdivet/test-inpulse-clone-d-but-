# test_send.py (version robuste)
from dotenv import load_dotenv, find_dotenv
import os
import ssl
import smtplib
from email.message import EmailMessage
import sys
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

# Forcer le chargement du .env du projet (find_dotenv donne le chemin complet)
dotenv_path = find_dotenv()
logging.info("Chargement du .env depuis: %s", dotenv_path or "(non trouvé)")
load_dotenv(dotenv_path)

def get_env_clean(*names, default=None):
    """
    Cherche les variables dans l'ordre des 'names'.
    Si trouvée, retire tout commentaire inline (# ...) et trim.
    """
    for n in names:
        v = os.getenv(n)
        if v is not None:
            # Supprimer tout commentaire inline et trim
            if '#' in v:
                v = v.split('#', 1)[0].strip()
            return v.strip()
    return default

# fallback names: support pour ton .env existant
EMAIL_SENDER = get_env_clean("EMAIL_SENDER", "EMAIL_USER")
EMAIL_PASSWORD = get_env_clean("EMAIL_PASSWORD")
SMTP_SERVER = get_env_clean("SMTP_SERVER", "EMAIL_HOST")
SMTP_PORT_RAW = get_env_clean("SMTP_PORT", "EMAIL_PORT")
try:
    SMTP_PORT = int(SMTP_PORT_RAW) if SMTP_PORT_RAW else 465
except ValueError:
    SMTP_PORT = 465

# destinataire par argument ou par EMAIL_TO ou par défaut envoyer à l'expéditeur
if len(sys.argv) >= 2:
    RECIPIENT = sys.argv[1]
else:
    RECIPIENT = get_env_clean("EMAIL_TO") or EMAIL_SENDER

def mask(s):
    if not s:
        return None
    if len(s) <= 4:
        return "*" * len(s)
    return s[:2] + "..." + s[-2:]

# debug masqué (sécurisé)
logging.info("EMAIL_SENDER = %s", EMAIL_SENDER)
logging.info("EMAIL_PASSWORD (masqué) = %s", mask(EMAIL_PASSWORD))
logging.info("SMTP_SERVER = %s", SMTP_SERVER)
logging.info("SMTP_PORT = %s", SMTP_PORT)
logging.info("RECIPIENT = %s", RECIPIENT)

def send_test_email(recipient):
    if not EMAIL_SENDER or not EMAIL_PASSWORD or not SMTP_SERVER:
        logging.error("Les variables EMAIL_SENDER / EMAIL_PASSWORD / SMTP_SERVER sont absentes ou incomplètes dans .env.")
        return False

    msg = EmailMessage()
    msg["Subject"] = "Test d'envoi - Inpulse (OVH SMTP)"
    msg["From"] = EMAIL_SENDER
    msg["To"] = recipient
    msg.set_content("Ceci est un test d'envoi depuis le script Inpulse (test_send.py).")

    try:
        if SMTP_PORT == 465:
            logging.info("Tentative de connexion via SMTP_SSL %s:%d", SMTP_SERVER, SMTP_PORT)
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=context, timeout=30) as server:
                server.login(EMAIL_SENDER, EMAIL_PASSWORD)
                server.send_message(msg)
        else:
            logging.info("Tentative de connexion via SMTP STARTTLS %s:%d", SMTP_SERVER, SMTP_PORT)
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=30) as server:
                server.ehlo()
                server.starttls(context=ssl.create_default_context())
                server.ehlo()
                server.login(EMAIL_SENDER, EMAIL_PASSWORD)
                server.send_message(msg)

        logging.info("✅ Email envoyé avec succès à %s", recipient)
        return True

    except smtplib.SMTPAuthenticationError as e:
        logging.error("Échec d'authentification SMTP : %s", e)
        logging.error("→ Vérifie EMAIL_SENDER et EMAIL_PASSWORD (et qu'il n'y a pas de texte commenté après le mot de passe).")
    except smtplib.SMTPConnectError as e:
        logging.error("Erreur de connexion SMTP : %s", e)
    except smtplib.SMTPRecipientsRefused as e:
        logging.error("Le ou les destinataires ont été refusés : %s", e)
    except smtplib.SMTPException as e:
        logging.exception("Erreur SMTP : %s", e)
    except Exception as e:
        logging.exception("Erreur inattendue : %s", e)

    return False

if __name__ == "__main__":
    print("Envoi d'un email de test...")
    ok = send_test_email(RECIPIENT)
    if not ok:
        print("\nSi échec :\n - Vérifie EMAIL_SENDER, EMAIL_PASSWORD et SMTP_SERVER dans .env\n - Vérifie qu'il n'y a pas de commentaire inline après la valeur du mot de passe\n - Pour OVH (Europe): SMTP_SERVER=smtp.mail.ovh.net ou ssl0.ovh.net et SMTP_PORT=465 (SSL/TLS)\n - Pour STARTTLS utilise SMTP_PORT=587\n - Poste ici l'erreur si tu veux que je t'aide à la debuguer.")
