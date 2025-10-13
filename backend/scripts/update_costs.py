#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
💰 Script : update_costs.py (version paramétrable)
------------------------------------------------------------
Met à jour les coûts des produits et des ventes :
 - Calcule le cost_price (≈ ratio * selling_price)
 - Met à jour total_cost dans la table sales
 - Supporte les options :
     --ratio <valeur>  (ex: 0.65)
     --dry-run         (aucune modification, juste simulation)
============================================================
"""

import os
import sys
import logging
from sqlalchemy import text
from dotenv import load_dotenv
from backend.db import SessionLocal, init_db

# ============================================================
# ⚙️ Initialisation
# ============================================================
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(ENV_PATH)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("update_costs")


# ============================================================
# 🚀 Fonction principale
# ============================================================
def main(ratio: float = 0.7, dry_run: bool = False):
    """
    Met à jour les coûts des produits et des ventes.
    ratio : pourcentage du prix de vente utilisé comme coût.
    dry_run : si True, affiche les requêtes sans les exécuter.
    """
    db = SessionLocal()
    init_db()

    try:
        logger.info(f"⚙️ Lancement update_costs (ratio={ratio}, dry_run={dry_run})")

        # Étape 1 - Totaux avant
        before = db.execute(text("""
            SELECT 
                ROUND(SUM(total_cost), 2) AS total_cost,
                ROUND(SUM(total_price), 2) AS total_sales
            FROM sales;
        """)).mappings().first()
        logger.info(f"🔍 Avant update → cost={before['total_cost']} | sales={before['total_sales']}")

        # Étape 2 - Mise à jour cost_price
        if dry_run:
            logger.info(f"[DRY RUN] 💰 Mise à jour simulée des cost_price = selling_price * {ratio}")
        else:
            logger.info("💰 Mise à jour des cost_price dans menu_items...")
            db.execute(text(f"""
                UPDATE menu_items
                SET cost_price = selling_price * {ratio}
                WHERE selling_price > 0;
            """))
            db.commit()

        # Étape 3 - Recalcul total_cost
        if dry_run:
            logger.info("[DRY RUN] 🧮 Simulation du recalcul des total_cost dans sales.")
        else:
            logger.info("🧮 Recalcul de total_cost dans sales...")
            db.execute(text("""
                UPDATE sales sa
                JOIN menu_items mi ON sa.menu_item_id = mi.id
                SET sa.total_cost = sa.quantity * mi.cost_price;
            """))
            db.commit()

        # Étape 4 - Totaux après
        after = db.execute(text("""
            SELECT 
                ROUND(SUM(total_cost), 2) AS total_cost,
                ROUND(SUM(total_price), 2) AS total_sales
            FROM sales;
        """)).mappings().first()
        logger.info(f"📊 Après update → cost={after['total_cost']} | sales={after['total_sales']}")

        # Étape 5 - Exemple
        logger.info("🧾 Exemple de lignes mises à jour :")
        sample = db.execute(text("""
            SELECT 
                mi.name, 
                mi.selling_price, 
                mi.cost_price, 
                sa.quantity, 
                sa.total_price, 
                sa.total_cost
            FROM sales sa
            JOIN menu_items mi ON sa.menu_item_id = mi.id
            LIMIT 5;
        """)).mappings().all()

        for row in sample:
            logger.info(
                f"{row['name']}: vente={row['selling_price']}€, coût={row['cost_price']}€, "
                f"total_cost={row['total_cost']}€"
            )

        if dry_run:
            logger.info("✅ Simulation terminée (aucune modification enregistrée).")
        else:
            logger.info("✅ Mise à jour terminée avec succès.")

    except Exception as e:
        db.rollback()
        logger.error(f"❌ Erreur lors de la mise à jour des coûts : {e}")
        raise
    finally:
        db.close()


# ============================================================
# 🏁 Exécution directe
# ============================================================
if __name__ == "__main__":
    ratio = 0.7
    dry_run = False

    # Lecture des arguments CLI
    if "--ratio" in sys.argv:
        try:
            ratio_index = sys.argv.index("--ratio") + 1
            ratio = float(sys.argv[ratio_index])
        except (IndexError, ValueError):
            logger.warning("⚠️ Utilisation invalide de --ratio (ex: --ratio 0.65)")

    if "--dry-run" in sys.argv:
        dry_run = True

    main(ratio=ratio, dry_run=dry_run)
