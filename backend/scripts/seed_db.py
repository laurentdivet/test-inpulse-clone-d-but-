#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
Script : seed_db.py
------------------------------------------------------------
Peuple la base de données Inpulse-AI Clone / DéliceGo
avec des données de base idempotentes (pas de doublons).

Utilise safe_create_or_replace() pour garantir la cohérence
et affiche un résumé final (Inpulse-style) des produits.
============================================================
"""

import os
import sys
from datetime import datetime
from tabulate import tabulate  # ✅ Pour affichage structuré

# === S'assurer que backend/ est dans le PYTHONPATH ===
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from backend.db import SessionLocal
from backend.models import Store, Supplier, Recipe, MenuItem
from backend.utils.db_helpers import safe_create_or_replace


# ============================================================
# 🚀 Lancement du seed
# ============================================================
def main():
    db = SessionLocal()
    print("🌱 Initialisation du seed idempotent...\n")

    try:
        # --------------------------------------------------------
        # 1️⃣ Stores (points de vente)
        # --------------------------------------------------------
        store1 = safe_create_or_replace(
            db,
            Store,
            "name",
            "DéliceGo Paris Orly",
            city="Athis-Mons",
            address="123 Avenue de l’Aéroport",
            postal_code="91200",
            country="France",
            is_active=True,
        )

        store2 = safe_create_or_replace(
            db,
            Store,
            "name",
            "DéliceGo Bordeaux Centre",
            city="Bordeaux",
            address="45 Rue Sainte-Catherine",
            postal_code="33000",
            country="France",
            is_active=True,
        )

        # --------------------------------------------------------
        # 2️⃣ Suppliers (fournisseurs)
        # --------------------------------------------------------
        supplier1 = safe_create_or_replace(
            db,
            Supplier,
            "name",
            "Poissonnerie Atlantique",
            contact_name="Jean Dupont",
            email="contact@poissonnerie-atlantique.fr",
            phone="01 23 45 67 89",
            address="Quai des Pêcheurs",
            postal_code="17000",
            city="La Rochelle",
            country="France",
            siret="12345678900045",
            is_active=True,
        )

        supplier2 = safe_create_or_replace(
            db,
            Supplier,
            "name",
            "Primeur du Marché",
            contact_name="Marie Leblanc",
            email="primeur@marchebio.fr",
            phone="05 67 89 01 23",
            address="Marché Victor Hugo",
            postal_code="31000",
            city="Toulouse",
            country="France",
            siret="98765432100012",
            is_active=True,
        )

        # --------------------------------------------------------
        # 3️⃣ Recipes (recettes)
        # --------------------------------------------------------
        recipe1 = safe_create_or_replace(
            db,
            Recipe,
            "name",
            "Poke Bowl Saumon",
            description="Saumon frais, riz vinaigré, avocat, sésame et sauce soja maison",
        )

        recipe2 = safe_create_or_replace(
            db,
            Recipe,
            "name",
            "Curry de Légumes",
            description="Mélange de légumes de saison dans une sauce curry coco légère",
        )

        # --------------------------------------------------------
        # 4️⃣ Menu Items (produits vendus)
        # --------------------------------------------------------
        poke_saumon = safe_create_or_replace(
            db,
            MenuItem,
            "name",
            "Poke Bowl Saumon",
            category="Poke",
            selling_price=12.5,
            recipe_id=recipe1.id,
            supplier_id=supplier1.id,
        )

        curry_legumes = safe_create_or_replace(
            db,
            MenuItem,
            "name",
            "Curry de Légumes",
            category="Plat chaud",
            selling_price=10.9,
            recipe_id=recipe2.id,
            supplier_id=supplier2.id,
        )

        # --------------------------------------------------------
        # 5️⃣ Vérification finale (Inpulse-style)
        # --------------------------------------------------------
        print("\n📊 Vérification finale — Produits + Recettes + Fournisseurs :\n")

        query = (
            db.query(
                MenuItem.name.label("Produit"),
                Recipe.name.label("Recette"),
                Supplier.name.label("Fournisseur"),
                MenuItem.selling_price.label("Prix (€)")
            )
            .join(Recipe, MenuItem.recipe_id == Recipe.id)
            .join(Supplier, MenuItem.supplier_id == Supplier.id)
            .order_by(MenuItem.name)
            .all()
        )

        if query:
            table = [
                [row.Produit, row.Recette, row.Fournisseur, f"{row._mapping['Prix (€)']:.2f} €"]
                for row in query
            ]
            print(tabulate(table, headers=["Produit", "Recette", "Fournisseur", "Prix (€)"], tablefmt="rounded_grid"))
        else:
            print("⚠️ Aucun produit trouvé dans la base.")

        print("\n✅ Seed terminé avec succès.\n")

    except Exception as e:
        print(f"❌ Erreur pendant le seed : {e}")
        db.rollback()
        raise
    finally:
        db.close()


# ============================================================
# 🏁 Exécution CLI
# ============================================================
if __name__ == "__main__":
    main()
