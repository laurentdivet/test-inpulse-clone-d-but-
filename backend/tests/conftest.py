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

# ============================================================
# 🔍 Chargement prioritaire des variables d'environnement
# ============================================================

# ⚠️ IMPORTANT : charger .env AVANT tout import de backend
load_dotenv()

# Import SQLAlchemy APRÈS load_dotenv()
from backend.db import engine, SessionLocal, Base, check_connection
from sqlalchemy import text as _text
import subprocess
from pathlib import Path

DB_NAME = os.getenv("DB_NAME", "inpulse")
ALLOWED_TEST_DATABASES = ["inpulse", "inpulse_test"]
if DB_NAME not in ALLOWED_TEST_DATABASES:
    raise RuntimeError(
        f"❌ Tests interdits sur DB_NAME='{DB_NAME}'. "
        f"La base de test doit être l'une de : {ALLOWED_TEST_DATABASES}."
    )


# ============================================================
# 🔗 Vérification connexion MySQL avant démarrage
# ============================================================

@pytest.fixture(scope="session", autouse=True)
def verify_db_connection():
    """Vérifie l'accès à MySQL avant le lancement des tests."""
    check_connection()


# ============================================================
# 🗄️ Création du schéma de la base de test
# ============================================================

@pytest.fixture(scope="session", autouse=True)
def create_test_schema():
    """Crée toutes les tables ORM dans la base de test si elles n'existent pas."""
    try:
        # Pour les bases de TEST, on recrée le schéma proprement afin d'éviter
        # les incompatibilités (ex: signed vs unsigned) lorsque les tables
        # existaient déjà avec un ancien type de colonne.
        # Attention : la suppression complète est effectuée uniquement pour
        # des bases dont le nom contient 'test' ou est explicitement 'inpulse_test'.
        if ("test" in DB_NAME.lower()) or (DB_NAME == "inpulse_test"):
            print(f"🔁 Base de test détectée ('{DB_NAME}'), suppression et recréation du schéma...")
            try:
                Base.metadata.drop_all(bind=engine)
            except Exception as e:
                print(f"⚠️ Erreur lors de drop_all(): {e}")
            Base.metadata.create_all(bind=engine)
        else:
            # comportement permissif pour environnements nommés non-tests
            Base.metadata.create_all(bind=engine)

        print(f"✅ Schéma de test créé/vérifié dans {DB_NAME}")
        # S'assurer que la colonne `menu_item_id` existe dans `recipes` (ajoutée dynamiquement)
        try:
            with engine.connect() as conn:
                col = conn.execute(_text("SHOW COLUMNS FROM recipes LIKE 'menu_item_id'"))
                if not col.fetchone():
                    print("ℹ️ Colonne 'menu_item_id' manquante sur recipes — ajout en cours...")
                    try:
                        conn.execute(_text(
                            "ALTER TABLE recipes ADD COLUMN menu_item_id BIGINT UNSIGNED NULL"
                        ))
                        # tenter d'ajouter la contrainte FK si possible
                        try:
                            conn.execute(_text(
                                "ALTER TABLE recipes ADD CONSTRAINT fk_recipes_menu_item_id FOREIGN KEY (menu_item_id) REFERENCES menu_items(id) ON DELETE CASCADE ON UPDATE CASCADE"
                            ))
                        except Exception:
                            # FK peut échouer si menu_items n'existe pas encore — ignorer
                            pass
                        conn.commit()
                        print("✅ Colonne 'menu_item_id' ajoutée à recipes (si nécessaire)")
                    except Exception as e:
                        print(f"⚠️ Impossible d'ajouter la colonne menu_item_id: {e}")
                        conn.rollback()
        except Exception:
            # Ignore si table recipes n'existe pas encore
            pass
        
        # Créer les vues SQL APRÈS la création des tables
        _create_dashboard_views_internal()
        _create_customer_orders_views_internal()
        
    except Exception as e:
        print(f"⚠️ Erreur lors de la création du schéma : {e}")
        raise


# ============================================================
# 📊 Fonctions internes pour créer les vues SQL
# ============================================================

def _create_customer_orders_views_internal():
    """Crée les vues SQL customer_orders depuis add_customer_orders_views.sql."""
    sql_file = Path(ROOT_DIR) / "backend" / "models" / "sql" / "add_customer_orders_views.sql"
    
    if not sql_file.exists():
        print(f"⚠️ Fichier SQL manquant : {sql_file}")
        return
    
    try:
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        # Exécuter chaque statement SQL séparément
        with engine.connect() as conn:
            # Séparer par ; et exécuter
            statements = [s.strip() for s in sql_content.split(';') if s.strip()]
            for stmt in statements:
                if stmt and not stmt.startswith('--'):
                    try:
                        conn.execute(_text(stmt))
                        conn.commit()
                    except Exception as e:
                        # Ignorer les erreurs "table already exists"
                        if "already exists" not in str(e).lower():
                            print(f"⚠️ Erreur SQL: {e}")
                        conn.rollback()
        
        print("✅ Vues customer_orders créées/vérifiées")
    except Exception as e:
        print(f"⚠️ Erreur lors de la création des vues : {e}")


def _create_dashboard_views_internal():
    """Crée/rafraîchit les vues dashboard depuis `migrate_dashboard_views_v10_4.sql`."""
    sql_file = Path(ROOT_DIR) / "backend" / "models" / "sql" / "migrate_dashboard_views_v10_4.sql"
    if not sql_file.exists():
        print(f"⚠️ Fichier SQL dashboard manquant : {sql_file}")
        return

    try:
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()

        with engine.connect() as conn:
            statements = [s.strip() for s in sql_content.split(';') if s.strip()]
            for stmt in statements:
                if stmt and not stmt.startswith('--'):
                    try:
                        conn.execute(_text(stmt))
                        conn.commit()
                    except Exception as e:
                        # Ignorer les erreurs de type 'already exists' pour idempotence
                        if "already exists" not in str(e).lower():
                            print(f"⚠️ Erreur SQL dashboard: {e}")
                        conn.rollback()

        print("✅ Vues dashboard créées/vérifiées")
    except Exception as e:
        print(f"⚠️ Erreur lors de la création des vues dashboard : {e}")


# Fixtures publiques (appellent les fonctions internes)
@pytest.fixture(scope="session", autouse=True)
def create_customer_orders_views():
    """Fixture pour créer les vues customer_orders (appelle la fonction interne)."""
    # La création est déjà gérée par create_test_schema
    pass


@pytest.fixture(scope="session", autouse=True)
def create_dashboard_views():
    """Fixture pour créer les vues dashboard (appelle la fonction interne)."""
    # La création est déjà gérée par create_test_schema
    pass


# ============================================================
# Fixture TestClient pour tests d'API (client)
# ============================================================
@pytest.fixture(scope="session")
def client():
    """Fournit un `TestClient` FastAPI pour les tests HTTP en mémoire."""
    try:
        from fastapi.testclient import TestClient
        from backend.main import app
        return TestClient(app)
    except Exception as e:
        pytest.skip(f"Impossible de créer TestClient: {e}")


# ============================================================
# 🌱 Données de test minimales pour FK integrity
# ============================================================

@pytest.fixture(scope="session", autouse=True)
def seed_minimal_test_data():
    """Crée store_id=1 et menu_item_id=1 pour éviter les erreurs FK."""
    from backend.models.store import Store
    from backend.models.menu_item import MenuItem
    from decimal import Decimal
    from datetime import datetime
    
    session = SessionLocal()
    try:
        # Vérifier si store_id=1 existe
        store_exists = session.execute(_text("SELECT COUNT(*) FROM stores WHERE id=1")).scalar()
        if not store_exists:
            store = Store(
                id=1,
                name="Test Store",
                address="123 Test Street",
                city="Test City",
                is_active=True,
                created_at=datetime.now()
            )
            session.add(store)
            session.flush()
            print("✅ Store id=1 créé pour les tests")
        
        # Vérifier si menu_item_id=1 existe
        item_exists = session.execute(_text("SELECT COUNT(*) FROM menu_items WHERE id=1")).scalar()
        if not item_exists:
            item = MenuItem(
                id=1,
                name="Test Pizza",
                category="plats",
                selling_price=Decimal("10.00"),
                cost_price=Decimal("5.00"),
                is_active=True,
                created_at=datetime.now()
            )
            session.add(item)
            session.flush()
            print("✅ MenuItem id=1 créé pour les tests")
        
        session.commit()
    except Exception as e:
        session.rollback()
        print(f"⚠️ Erreur seed données test : {e}")
    finally:
        session.close()


# ============================================================
# 🧹 Purge initiale des prévisions invalides (NULL FK)
# ============================================================

@pytest.fixture(scope="session", autouse=True)
def purge_null_forecasts():
    """Supprime les lignes sales_forecasts avec store_id/menu_item_id NULL héritées d'anciens runs."""
    session = SessionLocal()
    try:
        # Tenter de nettoyer la table si elle existe
        # Ignorer l'erreur si la table n'existe pas encore (première exécution)
        try:
            session.execute(_text("DELETE FROM sales_forecasts WHERE store_id IS NULL OR menu_item_id IS NULL"))
            session.commit()
        except Exception as e:
            # Table n'existe probablement pas encore - ignorer silencieusement
            session.rollback()
            pass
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
