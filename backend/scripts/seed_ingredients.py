#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================
🍱 Seed ingrédients & recettes — Inpulse-AI Clone (Délice’Go)
-------------------------------------------------------------
Ce script peuple automatiquement la base avec :
 - Fournisseurs de test
 - Ingrédients (nom, unité, coût, quantité, catégorie)
 - Recettes (ex: sushi, poke, california)
 - Liaisons recette ↔ ingrédients

Idempotent : si un enregistrement existe déjà → non dupliqué.
=============================================================
"""

import os
import sys
from dotenv import load_dotenv
from sqlalchemy.exc import IntegrityError

# === Import des modules backend ===
BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(BACKEND_DIR)

from db import SessionLocal
from backend.models import Supplier, Ingredient, Recipe, RecipeIngredient

# Charger .env
load_dotenv(os.path.join(BACKEND_DIR, ".env"))

# ============================================================
# 🧾 Données de seed
# ============================================================
SUPPLIERS = [
    {"name": "AsiaMarket", "contact": "contact@asiamarket.fr"},
    {"name": "FreshSea", "contact": "commande@freshsea.fr"},
    {"name": "VeggieFrance", "contact": "contact@veggiefrance.fr"},
]

INGREDIENTS = [
    {"name": "Riz Sushi", "unit": "kg", "quantity": 25, "cost": 2.5, "allergen": None, "category": "Céréale", "supplier_name": "AsiaMarket"},
    {"name": "Saumon frais", "unit": "kg", "quantity": 10, "cost": 18.0, "allergen": "Poisson", "category": "Poisson", "supplier_name": "FreshSea"},
    {"name": "Avocat", "unit": "unité", "quantity": 30, "cost": 1.2, "allergen": None, "category": "Légume", "supplier_name": "VeggieFrance"},
    {"name": "Feuille Nori", "unit": "paquet", "quantity": 50, "cost": 0.8, "allergen": None, "category": "Algue", "supplier_name": "AsiaMarket"},
    {"name": "Sauce soja", "unit": "L", "quantity": 15, "cost": 3.5, "allergen": "Soja", "category": "Condiment", "supplier_name": "AsiaMarket"},
    {"name": "Wasabi", "unit": "kg", "quantity": 5, "cost": 12.0, "allergen": None, "category": "Épice", "supplier_name": "AsiaMarket"},
    {"name": "Gingembre mariné", "unit": "kg", "quantity": 8, "cost": 6.0, "allergen": None, "category": "Condiment", "supplier_name": "FreshSea"},
    {"name": "Oignon frit", "unit": "kg", "quantity": 12, "cost": 5.5, "allergen": None, "category": "Légume", "supplier_name": "VeggieFrance"},
]

RECIPES = [
    {"name": "Sushi saumon avocat"},
    {"name": "California veggie"},
    {"name": "Poke saumon"},
]

RECIPE_INGREDIENTS = [
    ("Sushi saumon avocat", "Riz Sushi", 0.1, "kg"),
    ("Sushi saumon avocat", "Saumon frais", 0.08, "kg"),
    ("Sushi saumon avocat", "Avocat", 0.05, "unité"),
    ("Sushi saumon avocat", "Feuille Nori", 1, "feuille"),

    ("California veggie", "Riz Sushi", 0.1, "kg"),
    ("California veggie", "Feuille Nori", 1, "feuille"),
    ("California veggie", "Oignon frit", 0.02, "kg"),

    ("Poke saumon", "Saumon frais", 0.1, "kg"),
    ("Poke saumon", "Sauce soja", 0.02, "L"),
    ("Poke saumon", "Wasabi", 0.01, "kg"),
]

# ============================================================
# 🚀 Fonction principale
# ============================================================
def seed_ingredients():
    db = SessionLocal()
    try:
        # --- Fournisseurs ---
        print("📦 Insertion des fournisseurs...")
        supplier_map = {}
        for data in SUPPLIERS:
            supplier = db.query(Supplier).filter_by(name=data["name"]).first()
            if not supplier:
                supplier = Supplier(
                    name=data["name"],
                    email=data.get("contact")  # ✅ ton modèle utilise "email"
                )
                db.add(supplier)
                db.commit()
                print(f"✅ {data['name']} ajouté.")
            supplier_map[data["name"]] = supplier

        # --- Ingrédients ---
        print("🧂 Insertion des ingrédients...")
        for data in INGREDIENTS:
            ing = db.query(Ingredient).filter_by(name=data["name"]).first()
            if not ing:
                ing = Ingredient(
                    name=data["name"],
                    unit=data["unit"],
                    quantity=data["quantity"],
                    cost=data["cost"],
                    allergen=data["allergen"],
                    category=data["category"],  # ✅ champ ajouté dans la table
                    supplier_id=supplier_map[data["supplier_name"]].id
                )
                db.add(ing)
                print(f"✅ {data['name']} ajouté.")
        db.commit()

        # --- Recettes ---
        print("👨‍🍳 Insertion des recettes...")
        recipe_map = {}
        for data in RECIPES:
            recipe = db.query(Recipe).filter_by(name=data["name"]).first()
            if not recipe:
                recipe = Recipe(name=data["name"])
                db.add(recipe)
                db.commit()
                print(f"✅ {data['name']} ajoutée.")
            recipe_map[data["name"]] = recipe

        # --- Liaisons Recette ↔ Ingrédient ---
        print("🔗 Liaisons recettes ↔ ingrédients...")
        for recipe_name, ing_name, qty, unit in RECIPE_INGREDIENTS:
            recipe = recipe_map.get(recipe_name)
            ing = db.query(Ingredient).filter_by(name=ing_name).first()
            if recipe and ing:
                exists = db.query(RecipeIngredient).filter_by(
                    recipe_id=recipe.id, ingredient_id=ing.id
                ).first()
                if not exists:
                    db.add(RecipeIngredient(
                        recipe_id=recipe.id,
                        ingredient_id=ing.id,
                        quantity=qty,
                        unit=unit,
                        waste_rate=0
                    ))
                    print(f"🔗 {recipe_name} → {ing_name}")
        db.commit()

        print("\n✅ Seed ingrédients & recettes terminé avec succès.")

    except Exception as e:
        db.rollback()
        print(f"❌ Erreur pendant le seed : {e}")

    finally:
        db.close()

# ============================================================
# ▶️ Exécution directe
# ============================================================
if __name__ == "__main__":
    seed_ingredients()
