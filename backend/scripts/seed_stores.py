#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Script : seed_stores.py
------------------------------------------------------------
🌱 Remplit la table `stores` avec des points de vente de test.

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
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))            # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))      # backend
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))    # racine projet

# Ajout au PYTHONPATH pour des imports stables
for path in (BACKEND_DIR, PROJECT_ROOT):
    if path not in sys.path:
        sys.path.insert(0, path)

# Chargement des variables d’environnement
dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
if os.path.exists(dotenv_backend):
    load_dotenv(dotenv_backend)
elif os.path.exists(dotenv_root):
    load_dotenv(dotenv_root)

# ============================================================
# 📦 Imports backend
# ============================================================
from backend.db import SessionLocal, engine  # noqa: E402
from backend.models.store import Store       # noqa: E402


# ============================================================
# 🧩 Fonction utilitaire : get_or_create
# ============================================================
def get_or_create(session: Session, model, defaults=None, **kwargs):
    """
    Crée un enregistrement si non existant (idempotent).

    Args:
        session: Session SQLAlchemy active.
        model: Classe du modèle (ex: Store).
        defaults: Dictionnaire des valeurs par défaut.
        **kwargs: Champs de recherche (ex: name="DéliceGo Toulouse").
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
        "address": "12 Rue du Marché, 24100 Bergerac",
        "postal_code": "24100",
        "country": "France",
        "latitude": 44.8532,
        "longitude": 0.4841,
    },
    {
        "name": "DéliceGo Bordeaux",
        "city": "Bordeaux",
        "address": "25 Rue Sainte-Catherine, 33000 Bordeaux",
        "postal_code": "33000",
        "country": "France",
        "latitude": 44.8378,
        "longitude": -0.5792,
    },
    {
        "name": "DéliceGo Périgueux",
        "city": "Périgueux",
        "address": "8 Rue Limogeanne, 24000 Périgueux",
        "postal_code": "24000",
        "country": "France",
        "latitude": 45.1845,
        "longitude": 0.7218,
    },
    {
        "name": "DéliceGo Toulouse",
        "city": "Toulouse",
        "address": "15 Allée Jean Jaurès, 31000 Toulouse",
        "postal_code": "31000",
        "country": "France",
        "latitude": 43.6045,
        "longitude": 1.444,
    },
    {
        "name": "DéliceGo Paris",
        "city": "Paris",
        "address": "22 Rue Montorgueil, 75001 Paris",
        "postal_code": "75001",
        "country": "France",
        "latitude": 48.8638,
        "longitude": 2.347,
    },
]


# ============================================================
# 🚀 Fonction principale
# ============================================================
def main():
    print("\n🌱 Initialisation du seed des points de vente (`stores`)")
    print("============================================================")

    session: Session = SessionLocal()
    created_count = 0

    try:
        for store_data in STORES:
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
        print(f"🎯 Seed terminé : {created_count} nouveau(x) store(s) ajouté(s).")
        print("============================================================\n")

    except Exception as e:
        session.rollback()
        print(f"💥 Erreur pendant le seed : {e}")

    finally:
        session.close()
        print("🧹 Session SQLAlchemy fermée proprement.\n")


# ============================================================
# 🧪 CLI
# ============================================================
if __name__ == "__main__":
    main()
