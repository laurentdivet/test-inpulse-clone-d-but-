#!/usr/bin/env python3
"""
============================================================
Module : logger.py
------------------------------------------------------------
🎯 Gestion centralisée du logging pour le backend Inpulse-AI Clone.

Fonctionnalités :
- Configuration standardisée du logging (console + fichier rotatif)
- Rotation automatique des logs (2 Mo / 5 sauvegardes)
- Format uniforme pour tous les modules (scripts, services, API)

Usage :
    from core.logger import get_logger
    logger = get_logger(__name__)
    logger.info("Pipeline démarré avec succès ✅")
============================================================
"""

import os
import logging
from logging.handlers import RotatingFileHandler

# ============================================================
# ⚙️  Configuration des chemins
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
LOG_DIR = os.path.join(BACKEND_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

LOG_PATH = os.path.join(LOG_DIR, "pipeline.log")

# ============================================================
# 🧩 Format de log
# ============================================================
_FORMAT = logging.Formatter(
    fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

# ============================================================
# 🔧 Initialisation du logger
# ============================================================
def get_logger(name: str) -> logging.Logger:
    """
    Retourne un logger configuré avec sortie console + fichier rotatif.
    Les handlers ne sont ajoutés qu'une seule fois par logger.
    """
    logger = logging.getLogger(name)

    # Si déjà configuré, le retourner directement
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)

    # --- Handler console ---
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(_FORMAT)
    logger.addHandler(console_handler)

    # --- Handler fichier rotatif ---
    file_handler = RotatingFileHandler(
        LOG_PATH, maxBytes=2_000_000, backupCount=5, encoding="utf-8"
    )
    file_handler.setFormatter(_FORMAT)
    logger.addHandler(file_handler)

    # --- (Optionnel) désactiver la propagation vers le root logger ---
    logger.propagate = False

    logger.info("🧩 Logger initialisé pour %s", name)
    return logger


# ============================================================
# 🧪 Exemple d'utilisation
# ============================================================
if __name__ == "__main__":
    log = get_logger("demo_logger")
    log.info("Ceci est un test de log.")
    log.warning("Ceci est un avertissement.")
    log.error("Ceci est une erreur de test.")
