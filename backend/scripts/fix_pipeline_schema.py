#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Script : fix_pipeline_schema.py
------------------------------------------------------------
🧰 Répare automatiquement la cohérence du pipeline :

1️⃣ Applique les migrations Alembic (fusion auto si nécessaire)
2️⃣ Recrée la vue `sales_aggregates` (auto-détection des colonnes)
3️⃣ Exécute la validation du schéma complet (`validate_schema.py`)
4️⃣ Vérifie et régénère le modèle XGBoost si nécessaire
============================================================
"""

import os
import subprocess
from sqlalchemy import text
from backend.db import engine


# ============================================================
# ⚙️ Utilitaires
# ============================================================
def run_cmd(cmd: str) -> int:
    """Exécute une commande shell et affiche proprement sa sortie."""
    print(f"\n➡️  {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout.strip())
    if result.returncode != 0:
        print(result.stderr.strip())
    return result.returncode


# ============================================================
# 1️⃣ — Application des migrations Alembic
# ============================================================
def apply_migrations():
    print("\n🔧 Application des migrations Alembic…")
    ret = run_cmd("PYTHONPATH=. alembic upgrade head")
    if ret != 0:
        print("⚠️  Erreur de migration : tentative de fusion automatique des heads Alembic…")
        run_cmd("alembic merge heads -m 'auto merge heads'")
        run_cmd("PYTHONPATH=. alembic upgrade head")
    else:
        print("✅ Migrations appliquées avec succès.")


# ============================================================
# 2️⃣ — Recréation de la vue sales_aggregates
# ============================================================
def recreate_sales_aggregates():
    print("\n🏗️  Recréation de la vue SQL `sales_aggregates`…")

    with engine.connect() as conn:
        result = conn.execute(text("SHOW COLUMNS FROM sales;"))
        cols = [row[0] for row in result]
        if "qty" in cols:
            qty_col = "qty"
        elif "quantity" in cols:
            qty_col = "quantity"
        elif "sold_qty" in cols:
            qty_col = "sold_qty"
        else:
            raise RuntimeError(
                f"❌ Impossible de trouver la colonne de quantité dans `sales` (trouvé: {cols})"
            )

        sql = f"""
        CREATE OR REPLACE VIEW sales_aggregates AS
        SELECT
            DATE(s.date) AS sale_date,
            s.store_id,
            mi.id AS menu_item_id,
            mi.name AS menu_item_name,
            SUM(s.{qty_col}) AS total_qty,
            ROUND(SUM(s.revenue), 2) AS total_revenue
        FROM sales s
        LEFT JOIN menu_items mi ON mi.id = s.menu_item_id
        GROUP BY DATE(s.date), s.store_id, mi.id, mi.name
        ORDER BY sale_date DESC;
        """
        conn.execute(text(sql))
        conn.commit()

    print(f"✅ Vue `sales_aggregates` recréée avec succès (colonne utilisée : `{qty_col}`).")


# ============================================================
# 3️⃣ — Validation du schéma
# ============================================================
def validate_schema():
    print("\n🧠 Validation du schéma SQLAlchemy ↔ MySQL…")
    script_path = "backend/scripts/validate_schema.py"
    if not os.path.exists(script_path):
        print(f"⚠️  Script {script_path} introuvable — validation sautée.")
        return
    run_cmd(f"PYTHONPATH=. python3 {script_path} --export-json")


# ============================================================
# 4️⃣ — Vérification / Réentraînement du modèle ML
# ============================================================
def retrain_model_if_corrupted():
    print("\n🤖 Vérification du modèle XGBoost…")
    model_path = "backend/models/ml/xgb_model_latest.json"

    if not os.path.exists(model_path):
        print("⚠️  Modèle introuvable — réentraînement forcé.")
        run_cmd("PYTHONPATH=. python3 backend/scripts/train_model.py")
        return

    try:
        with open(model_path, "r", encoding="utf-8") as f:
            first_char = f.read(1)
            if first_char != "{":
                print("💥 Modèle corrompu — régénération…")
                os.remove(model_path)
                run_cmd("PYTHONPATH=. python3 backend/scripts/train_model.py")
            else:
                print("✅ Modèle valide.")
    except Exception as e:
        print(f"⚠️  Erreur lecture modèle : {e}")
        run_cmd("PYTHONPATH=. python3 backend/scripts/train_model.py")


# ============================================================
# 🚀 MAIN
# ============================================================
def main():
    print("============================================================")
    print("🛠️  FIX PIPELINE SCHEMA - Inpulse-AI Clone")
    print("============================================================")

    apply_migrations()
    recreate_sales_aggregates()
    validate_schema()
    retrain_model_if_corrupted()

    print("\n🏁 Réparation terminée avec succès.\n")


if __name__ == "__main__":
    main()
