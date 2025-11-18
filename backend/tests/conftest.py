#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================================
# backend/tests/conftest.py
# Configuration PyTest + SQLAlchemy 2.0
# ------------------------------------------------------------
# - Connexion unique à la base 'inpulse'
# - Session isolée par test avec rollback
# - Compatible avec backend.db.py
# ============================================================

import os
import sys
import pytest
from sqlalchemy import text
from dotenv import load_dotenv

# ============================================================
# 🔧 Configuration du PYTHONPATH
# ============================================================

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

# Import SQLAlchemy
from backend.db import engine, SessionLocal, Base, check_connection
from sqlalchemy import text as _text
import subprocess
from pathlib import Path


# ============================================================
# 🔍 Vérification des variables d’environnement
# ============================================================

load_dotenv()

DB_NAME = os.getenv("DB_NAME", "inpulse")
if DB_NAME != "inpulse":
    raise RuntimeError(
        f"❌ Tests interdits sur DB_NAME='{DB_NAME}'. "
        "La base de test doit être strictement 'inpulse'."
    )


# ============================================================
# 🔗 Vérification connexion MySQL avant démarrage
# ============================================================

@pytest.fixture(scope="session", autouse=True)
def verify_db_connection():
    """Vérifie l'accès à MySQL avant le lancement des tests."""
    check_connection()


# ============================================================
# 🧹 Purge initiale des prévisions invalides (NULL FK)
# ============================================================

@pytest.fixture(scope="session", autouse=True)
def purge_null_forecasts():
    """Supprime les lignes sales_forecasts avec store_id/menu_item_id NULL héritées d'anciens runs."""
    session = SessionLocal()
    try:
        session.execute(_text("DELETE FROM sales_forecasts WHERE store_id IS NULL OR menu_item_id IS NULL"))
        session.commit()
    finally:
        session.close()


# ============================================================
# 🤖 Modèle factice garanti pour tests forecast
# ============================================================

@pytest.fixture(scope="session", autouse=True)
def ensure_xgb_model():
    """Crée un modèle XGBoost factice si absent (xgb_model_latest.json)."""
    # Utiliser le chemin absolu depuis ROOT_DIR/backend
    backend_dir = os.path.join(ROOT_DIR, "backend")
    model_path = Path(backend_dir) / "models" / "ml" / "xgb_model_latest.json"
    script_path = Path(backend_dir) / "scripts" / "create_dummy_model.py"
    
    if not model_path.exists():
        model_path.parent.mkdir(parents=True, exist_ok=True)
        proc = subprocess.run(
            [sys.executable, str(script_path)],
            check=False,
            capture_output=True,
            text=True,
            cwd=backend_dir,
        )
        if proc.returncode != 0:
            print("⚠️ create_dummy_model.py a retourné un code non nul:")
            if proc.stdout:
                print(proc.stdout)
            if proc.stderr:
                print(proc.stderr)
            # Fallback ultime: écrire un placeholder minimal pour débloquer les tests
            try:
                model_path.write_text("{\n  \"dummy\": true\n}\n", encoding="utf-8")
                print(f"✅ Placeholder du modèle créé : {model_path}")
            except Exception as e:
                print(f"⚠️ Impossible d'écrire le placeholder du modèle: {e}")


# ============================================================
# 🧪 Fixtures SQLAlchemy — isolation complète
# ============================================================

@pytest.fixture(scope="function")
def db_session():
    """
    Fournit une session SQLAlchemy isolée :
    - ouverture connexion → transaction
    - rollback à la fin
    """
    connection = engine.connect()
    trans = connection.begin()

    # SQLAlchemy 2.0 : création session propre
    session = SessionLocal(bind=connection)

    try:
        yield session
    finally:
        session.close()
        trans.rollback()
        connection.close()


@pytest.fixture(scope="function")
def db(db_session):
    """Alias backward-compatible utilisé par certains tests."""
    yield db_session


@pytest.fixture(scope="function")
def db_engine():
    """Expose l'engine SQLAlchemy."""
    yield engine


# ============================================================
# 🧹 Helper : vider une table pendant un test
# ============================================================

@pytest.fixture()
def truncate_table(db_session):
    """
    Exemple :
        truncate_table("sales_forecasts")
    """
    def _truncate(name: str):
        db_session.execute(text(f"DELETE FROM `{name}`"))
        db_session.commit()
    return _truncate
