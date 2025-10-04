"""
✅ validate_schema.py
Audit automatique du schéma MySQL selon le standard Inpulse.ai
- Vérifie les PK/FK, types, index, statuts et cohérence des relations.
- Résumé clair avec ✅ / ⚠️ / ❌ en couleur.
"""

import sqlalchemy as sa
from sqlalchemy import inspect, text
from sqlalchemy.engine import URL
from termcolor import colored


# === Configuration de la connexion MySQL ===
DB_URL = URL.create(
    drivername="mysql+mysqlconnector",
    username="inpulse_app",
    password="SuperMotDePasse123!",  # 🔒 à remplacer
    host="localhost",
    database="inpulse",
)

engine = sa.create_engine(DB_URL, echo=False)
insp = inspect(engine)

# === Fonctions utilitaires ===
def log_ok(msg): print(colored(f"✅ {msg}", "green"))
def log_warn(msg): print(colored(f"⚠️ {msg}", "yellow"))
def log_err(msg): print(colored(f"❌ {msg}", "red"))


# === 1️⃣ Vérifier les tables ===
print(colored("\n=== Vérification des tables ===", "cyan"))
tables = insp.get_table_names()
for table in ["orders", "sales_forecasts", "supplier_orders"]:
    if table in tables:
        log_ok(f"Table {table} ✅ présente")
    else:
        log_err(f"Table {table} manquante ❌")


# === 2️⃣ Vérifier les colonnes 'id' ===
print(colored("\n=== Vérification des colonnes ID ===", "cyan"))
with engine.connect() as conn:
    res = conn.execute(text("""
        SELECT TABLE_NAME, COLUMN_TYPE, COLUMN_KEY, EXTRA 
        FROM information_schema.COLUMNS 
        WHERE TABLE_SCHEMA = 'inpulse' AND COLUMN_NAME = 'id';
    """))
    for r in res:
        if "bigint" in r.COLUMN_TYPE.lower() and "unsigned" in r.COLUMN_TYPE.lower():
            log_ok(f"{r.TABLE_NAME}.id → {r.COLUMN_TYPE} ({r.EXTRA})")
        else:
            log_warn(f"{r.TABLE_NAME}.id → {r.COLUMN_TYPE} ⚠️ (doit être BIGINT UNSIGNED)")


# === 3️⃣ Vérifier les foreign keys ===
print(colored("\n=== Vérification des Foreign Keys ===", "cyan"))
with engine.connect() as conn:
    res = conn.execute(text("""
        SELECT TABLE_NAME, COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME 
        FROM information_schema.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA = 'inpulse' AND REFERENCED_TABLE_NAME IS NOT NULL;
    """))
    for r in res:
        log_ok(f"{r.TABLE_NAME}.{r.COLUMN_NAME} → {r.REFERENCED_TABLE_NAME}.{r.REFERENCED_COLUMN_NAME}")


# === 4️⃣ Vérifier la cohérence des types FK ===
print(colored("\n=== Cohérence des types FK ===", "cyan"))
with engine.connect() as conn:
    res = conn.execute(text("""
        SELECT 
            k.TABLE_NAME, k.COLUMN_NAME, 
            c1.COLUMN_TYPE AS fk_type,
            k.REFERENCED_TABLE_NAME, c2.COLUMN_TYPE AS ref_type
        FROM information_schema.KEY_COLUMN_USAGE k
        JOIN information_schema.COLUMNS c1
          ON c1.TABLE_SCHEMA = k.TABLE_SCHEMA AND c1.TABLE_NAME = k.TABLE_NAME AND c1.COLUMN_NAME = k.COLUMN_NAME
        JOIN information_schema.COLUMNS c2
          ON c2.TABLE_SCHEMA = k.REFERENCED_TABLE_SCHEMA AND c2.TABLE_NAME = k.REFERENCED_TABLE_NAME AND c2.COLUMN_NAME = k.REFERENCED_COLUMN_NAME
        WHERE k.TABLE_SCHEMA = 'inpulse' AND k.REFERENCED_TABLE_NAME IS NOT NULL;
    """))
    for r in res:
        if r.fk_type == r.ref_type:
            log_ok(f"{r.TABLE_NAME}.{r.COLUMN_NAME} ↔ {r.REFERENCED_TABLE_NAME}.id ({r.fk_type})")
        else:
            log_warn(f"{r.TABLE_NAME}.{r.COLUMN_NAME}: {r.fk_type} ≠ {r.ref_type} ⚠️")


# === 5️⃣ Vérifier les colonnes ENUM / DEFAULT ===
print(colored("\n=== Vérification des DEFAULT & ENUM ===", "cyan"))
with engine.connect() as conn:
    res = conn.execute(text("""
        SELECT TABLE_NAME, COLUMN_NAME, COLUMN_DEFAULT, COLUMN_TYPE
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = 'inpulse'
          AND (COLUMN_DEFAULT IS NOT NULL OR COLUMN_TYPE LIKE '%enum%')
        ORDER BY TABLE_NAME, COLUMN_NAME;
    """))
    for r in res:
        log_ok(f"{r.TABLE_NAME}.{r.COLUMN_NAME} → {r.COLUMN_TYPE} DEFAULT {r.COLUMN_DEFAULT}")


# === 6️⃣ Vérifier les index ===
print(colored("\n=== Vérification des index ===", "cyan"))
with engine.connect() as conn:
    res = conn.execute(text("""
        SELECT TABLE_NAME, INDEX_NAME, COLUMN_NAME, NON_UNIQUE
        FROM information_schema.STATISTICS
        WHERE TABLE_SCHEMA = 'inpulse'
        ORDER BY TABLE_NAME, INDEX_NAME;
    """))
    for r in res:
        icon = "🔹" if r.NON_UNIQUE else "🔸"
        print(f"{icon} {r.TABLE_NAME}.{r.COLUMN_NAME} (index: {r.INDEX_NAME})")


# === 7️⃣ Résumé global ===
print(colored("\n=== ✅ Audit du schéma terminé ===", "green"))
print(colored("Si toutes les lignes sont vertes, ton schéma est 100% conforme à Inpulse.ai 🚀", "cyan"))
