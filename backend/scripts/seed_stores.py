#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🌱 Script : seed_stores.py
------------------------------------------------------------
Peuple la table `stores` avec des points de vente de test.

- Idempotent (aucun doublon)
- Compatible avec Inpulse-AI Clone
- Utilise SQLAlchemy + environnement .env
============================================================
"""

import os
import sys
from sqlalchemy.orm import Session
from sqlalchemy import select
from dotenv import load_dotenv

# ============================================================
# ⚙️ Configuration des chemins
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))       # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..")) # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

# Ajout au PYTHONPATH pour des imports stables
for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

# Chargement du fichier .env (priorité backend/.env)
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

# ============================================================
# 📦 Imports backend
# ============================================================
try:
    from backend.db import SessionLocal
    from backend.models.store import Store
except ModuleNotFoundError as e:
    print(f"❌ Erreur d'import : {e}")
    print("💡 Lance ce script depuis la racine du projet :")
    print("   PYTHONPATH=. python3 backend/scripts/seed_stores.py\n")
    sys.exit(1)

# ============================================================
# 🧩 Fonction utilitaire : get_or_create
# ============================================================
def get_or_create(session: Session, model, defaults=None, **kwargs):
    """
    Crée un enregistrement s’il n’existe pas déjà (idempotent).

    Args:
        session: Session SQLAlchemy active.
        model: Classe du modèle (ex: Store).
        defaults: Dictionnaire des valeurs par défaut.
        **kwargs: Critères d’unicité (ex: name="DéliceGo Toulouse").
    Returns:
        tuple (instance, created)
    """
    instance = session.scalar(select(model).filter_by(**kwargs))
    if instance:
        return instance, False

    params = dict(kwargs)
    if defaults:
        params.update(defaults)

    instance = model(**params)
    session.add(instance)
    session.commit()
    return instance, True

# ============================================================
# 🌍 Données à insérer
# ============================================================
STORES = [
    {
        "name": "DéliceGo Bergerac",
        "city": "Bergerac",
        "address": "12 Rue du Marché",
        "postal_code": "24100",
        "country": "France",
        "latitude": 44.8532,
        "longitude": 0.4841,
    },
    {
        "name": "DéliceGo Bordeaux",
        "city": "Bordeaux",
        "address": "25 Rue Sainte-Catherine",
        "postal_code": "33000",
        "country": "France",
        "latitude": 44.8378,
        "longitude": -0.5792,
    },
    {
        "name": "DéliceGo Périgueux",
        "city": "Périgueux",
        "address": "8 Rue Limogeanne",
        "postal_code": "24000",
        "country": "France",
        "latitude": 45.1845,
        "longitude": 0.7218,
    },
    {
        "name": "DéliceGo Toulouse",
        "city": "Toulouse",
        "address": "15 Allée Jean Jaurès",
        "postal_code": "31000",
        "country": "France",
        "latitude": 43.6045,
        "longitude": 1.4440,
    },
    {
        "name": "DéliceGo Paris",
        "city": "Paris",
        "address": "22 Rue Montorgueil",
        "postal_code": "75001",
        "country": "France",
        "latitude": 48.8638,
        "longitude": 2.3470,
    },
]

# ============================================================
# 🚀 Fonction principale
# ============================================================
def main() -> None:
    print("\n🌱 Initialisation du seed des points de vente (`stores`)")
    print("============================================================")

    session: Session = SessionLocal()
    created_count = 0

    try:
        for store_data in STORES:
            # On considère le nom comme clé unique
            store, created = get_or_create(
                session,
                Store,
                name=store_data["name"],
                defaults=store_data,
            )

            if created:
                created_count += 1
                print(f"✅ Ajouté : {store.name} — {store.city}")
            else:
                print(f"↩️ Déjà existant : {store.name} — {store.city}")

        print("------------------------------------------------------------")
        print(f"🎯 Résumé : {created_count} nouveau(x) store(s) ajouté(s).")
        print(f"🗂️  Total actuel en base : {session.query(Store).count()} stores.")
        print("============================================================\n")

    except Exception as e:
        session.rollback()
        print(f"💥 Erreur pendant le seed : {e}")
        raise
    finally:
        session.close()
        print("🧹 Session SQLAlchemy fermée proprement.\n")

# ============================================================
# 🧪 Entrée CLI
# ============================================================
if __name__ == "__main__":
    main()
