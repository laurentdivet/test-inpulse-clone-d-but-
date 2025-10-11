#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🧾 Ingestion des ventes réelles -> forecast_details.actual_sales
------------------------------------------------------------
Lit un CSV et met à jour la colonne `actual_sales` de la table
`forecast_details` en se basant sur la clé
(store_id, menu_item_id, forecast_date).

Usage :
  PYTHONPATH=. python3 backend/scripts/ingest_actuals.py \
    --csv data/real_sales.csv \
    --date-col date \
    --store-col store_id \
    --item-col menu_item_id \
    --actual-col actual_sales \
    --dry-run

Options utiles :
  --dry-run       : ne met rien à jour, affiche seulement le plan d’update
  --verbose       : logs détaillés
  --date-format   : format si la colonne date est en string (ex: "%Y-%m-%d")
============================================================
"""

from __future__ import annotations

import os
import sys
import argparse
from typing import Optional, Tuple

import pandas as pd
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv

# --- Chemins & env
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))      # backend/scripts
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
PROJECT_ROOT = os.path.abspath(os.path.join(BACKEND_DIR, ".."))

dotenv_backend = os.path.join(BACKEND_DIR, ".env")
dotenv_root = os.path.join(PROJECT_ROOT, ".env")
load_dotenv(dotenv_backend if os.path.exists(dotenv_backend) else dotenv_root)

# --- Imports backend (DB session)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

try:
    from backend.db import SessionLocal
except Exception as e:
    print(f"❌ Impossible d’importer backend.db / SessionLocal : {e}")
    sys.exit(1)


def _log(msg: str, verbose: bool = False):
    if verbose:
        print(msg)


def load_csv(
    path: str,
    date_col: str,
    store_col: str,
    item_col: str,
    actual_col: str,
    date_format: Optional[str],
    verbose: bool = False,
) -> pd.DataFrame:
    if not os.path.exists(path):
        raise FileNotFoundError(f"CSV introuvable : {path}")

    df = pd.read_csv(path)
    if df.empty:
        raise ValueError("CSV chargé mais vide.")

    # Normalise colonnes
    df.columns = [c.strip() for c in df.columns]

    required = [date_col, store_col, item_col, actual_col]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise KeyError(f"Colonnes manquantes dans le CSV : {missing}. Colonnes dispo={list(df.columns)}")

    # Typage
    if date_format:
        df[date_col] = pd.to_datetime(df[date_col], format=date_format, errors="coerce")
    else:
        df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df = df.dropna(subset=[date_col]).copy()

    df[store_col] = pd.to_numeric(df[store_col], errors="coerce").astype("Int64")
    df[item_col] = pd.to_numeric(df[item_col], errors="coerce").astype("Int64")
    df[actual_col] = pd.to_numeric(df[actual_col], errors="coerce").fillna(0.0)

    # Canonicalise pour la jointure SQL (noms cibles)
    out = pd.DataFrame({
        "forecast_date": df[date_col].dt.date,  # on joint sur DATE (sans heure)
        "store_id": df[store_col].astype("Int64"),
        "menu_item_id": df[item_col].astype("Int64"),
        "actual_sales": df[actual_col].astype(float),
    })

    # Agrège si doublons par clé
    out = (
        out.groupby(["store_id", "menu_item_id", "forecast_date"], dropna=False)["actual_sales"]
        .sum()
        .reset_index()
    )

    _log(f"📥 CSV chargé : {len(out)} lignes agrégées pour mise à jour.", verbose)
    return out


def ensure_indexes(verbose: bool = False):
    """
    Ajoute un index composite si absent pour accélérer les updates.
    Sans effet si l’index existe déjà.
    """
    idx_sql = """
    CREATE INDEX IF NOT EXISTS ix_fdet_s_m_d
    ON forecast_details (store_id, menu_item_id, forecast_date);
    """
    # MySQL ne supporte pas IF NOT EXISTS pour INDEX avant 8.0.13 avec contraintes — on ignore erreurs silencieusement.
    db = SessionLocal()
    try:
        db.execute(text(idx_sql))
        db.commit()
        _log("🔧 Index (store_id, menu_item_id, forecast_date) vérifié/créé.", verbose)
    except Exception:
        db.rollback()
        _log("ℹ️ Index déjà présent (ou CREATE non supporté/no-op).", verbose)
    finally:
        db.close()


def perform_updates(df_updates: pd.DataFrame, dry_run: bool, verbose: bool) -> Tuple[int, int]:
    """
    Met à jour forecast_details.actual_sales en se basant sur (store_id, menu_item_id, forecast_date).
    Retourne (matchs_trouvés, lignes_mises_a_jour)
    """
    if df_updates.empty:
        _log("⚠️ Rien à mettre à jour (DF vide).", verbose)
        return 0, 0

    db = SessionLocal()
    try:
        # Prépare un temp table (accélère le bulk join update)
        db.execute(text("DROP TEMPORARY TABLE IF EXISTS tmp_actuals"))
        db.execute(text("""
            CREATE TEMPORARY TABLE tmp_actuals (
                store_id BIGINT,
                menu_item_id BIGINT,
                forecast_date DATE,
                actual_sales FLOAT
            ) ENGINE=MEMORY
        """))

        # Insert bulk dans la temp table
        rows = list(df_updates.itertuples(index=False, name=None))  # tuples
        db.execute(
            text("INSERT INTO tmp_actuals (store_id, menu_item_id, forecast_date, actual_sales) VALUES (:s, :m, :d, :a)"),
            [{"s": int(s) if pd.notna(s) else None,
              "m": int(m) if pd.notna(m) else None,
              "d": str(d),
              "a": float(a)} for (s, m, d, a) in rows]
        )
        db.commit()

        # Compter les lignes qui vont matcher (diagnostic)
        res_cnt = db.execute(text("""
            SELECT COUNT(*) AS cnt
            FROM forecast_details fd
            JOIN tmp_actuals t
              ON fd.store_id = t.store_id
             AND fd.menu_item_id = t.menu_item_id
             AND fd.forecast_date = t.forecast_date
        """)).mappings().first()
        matches = int(res_cnt["cnt"] if res_cnt and res_cnt["cnt"] is not None else 0)
        _log(f"🔎 Matches prévus : {matches}", verbose)

        updated = 0
        if matches > 0 and not dry_run:
            # Update join
            upd = db.execute(text("""
                UPDATE forecast_details fd
                JOIN tmp_actuals t
                  ON fd.store_id = t.store_id
                 AND fd.menu_item_id = t.menu_item_id
                 AND fd.forecast_date = t.forecast_date
                SET fd.actual_sales = t.actual_sales
            """))
            db.commit()
            updated = int(getattr(upd, "rowcount", 0) or 0)
            _log(f"💾 Lignes mises à jour : {updated}", verbose)
        elif dry_run:
            _log("🧪 Dry-run : aucune mise à jour exécutée.", verbose)

        return matches, updated

    except SQLAlchemyError as e:
        db.rollback()
        print(f"💥 Erreur SQL lors des mises à jour : {e}")
        return 0, 0
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(description="Ingestion des ventes réelles → forecast_details.actual_sales")
    parser.add_argument("--csv", required=True, help="Chemin du fichier CSV des ventes réelles.")
    parser.add_argument("--date-col", default="date", help="Nom de la colonne date dans le CSV (défaut: date)")
    parser.add_argument("--store-col", default="store_id", help="Nom de la colonne store_id dans le CSV")
    parser.add_argument("--item-col", default="menu_item_id", help="Nom de la colonne item dans le CSV")
    parser.add_argument("--actual-col", default="actual_sales", help="Nom de la colonne quantités réelles dans le CSV")
    parser.add_argument("--date-format", default=None, help="Format de la date si string (ex: %%Y-%%m-%%d)")
    parser.add_argument("--dry-run", action="store_true", help="N’exécute pas les updates (aperçu uniquement)")
    parser.add_argument("--verbose", action="store_true", help="Logs détaillés")
    args = parser.parse_args()

    try:
        ensure_indexes(verbose=args.verbose)
        df = load_csv(
            path=args.csv,
            date_col=args.date_col,
            store_col=args.store_col,
            item_col=args.item_col,
            actual_col=args.actual_col,
            date_format=args.date_format,
            verbose=args.verbose,
        )
        matches, updated = perform_updates(df, dry_run=args.dry_run, verbose=args.verbose)
        print("✅ Ingestion terminée.",
              f"matches={matches}, updated={updated}, dry_run={args.dry_run}")
    except Exception as e:
        print(f"❌ Ingestion échouée : {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
