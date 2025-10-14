#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🏪 Seed des magasins (stores)
------------------------------------------------------------
Crée les points de vente s’ils n’existent pas encore.
Idempotent, compatible Docker/local.
============================================================
"""
import os
import socket
from dotenv import load_dotenv
from sqlalchemy.exc import SQLAlchemyError

# === Charger le .env avant import DB ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
dotenv_path = os.path.join(ROOT_DIR, ".env")
if os.path.exists(dotenv_path):
    load_dotenv(dotenv_path)

def detect_env() -> str:
    if os.path.exists("/.dockerenv"):
        return "docker"
    if "inpulse" in socket.gethostname().lower():
        return "docker"
    return "local"

ctx = detect_env()
curr_host = os.getenv("DB_HOST")
if ctx == "local" and curr_host == "db":
    os.environ["DB_HOST"] = "127.0.0.1"
    print("💡 Exécution locale détectée — DB_HOST → 127.0.0.1")
elif ctx == "docker" and curr_host != "db":
    os.environ["DB_HOST"] = "db"
    print("🐳 Exécution Docker détectée — DB_HOST → db")

# === Imports après config ===
try:
    from db import Base, engine, SessionLocal
    from backend.models import Store
except Exception:
    from backend.db import Base, engine, SessionLocal
    from backend.models import Store

Base.metadata.create_all(engine)
session = SessionLocal()

def get_or_create(session, model, defaults=None, **filters):
    inst = session.query(model).filter_by(**filters).first()
    if inst:
        return inst, False
    params = dict(filters)
    if defaults:
        params.update(defaults)
    inst = model(**params)
    session.add(inst)
    session.commit()
    session.refresh(inst)
    return inst, True

def seed_stores():
    stores_data = [
        {"name": "DéliceGo Bergerac", "city": "Bergerac", "code": "DG-BER", "is_active": True},
        {"name": "DéliceGo Bordeaux", "city": "Bordeaux", "code": "DG-BDX", "is_active": True},
        {"name": "DéliceGo Toulouse", "city": "Toulouse", "code": "DG-TLS", "is_active": True},
    ]
    created, skipped = 0, 0
    for data in stores_data:
        try:
            store, new = get_or_create(session, Store, **data)
            if new:
                created += 1
                print(f"✅ Store créé : {store.name}")
            else:
                skipped += 1
                print(f"↔️ Store déjà présent : {store.name}")
        except SQLAlchemyError as e:
            session.rollback()
            print(f"❌ Erreur insertion store {data}: {e}")
    print(f"\n🏁 Résumé : {created} créés, {skipped} déjà présents")

if __name__ == "__main__":
    try:
        print("🚀 Lancement du seed des stores...")
        seed_stores()
        print("🎉 Seed des stores terminé.")
    except Exception as e:
        session.rollback()
        print(f"❌ Erreur critique : {e}")
    finally:
        session.close()
        print("🧹 Session SQLAlchemy fermée proprement.")
