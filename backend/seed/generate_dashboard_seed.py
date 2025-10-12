#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================
📦 Script : generate_dashboard_seed.py
--------------------------------------------------------------
🎯 Génère un fichier SQL complet cohérent avec la base actuelle :
- Stores, Suppliers, Ingredients, Recipes, RecipeIngredients
- MenuItems (globaux, sans store_id)
- Sales (60j, saisonnalité, 3 stores)
- Forecasts (7j, saisonnalité, 3 stores)
==============================================================
"""

import os
import random
from datetime import datetime, timedelta

# ============================================================
# 📁 Configuration
# ============================================================

OUTPUT_DIR = os.path.join("backend", "seed")
os.makedirs(OUTPUT_DIR, exist_ok=True)
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "dashboard_seed.sql")

random.seed(42)

# ============================================================
# 🏪 Données fixes
# ============================================================

stores = [
    (1, "Paris", "75"),
    (2, "Bordeaux", "33"),
    (3, "Lyon", "69"),
]

suppliers = [
    (1, "FreshUp", "contact@freshup.fr"),
    (2, "TokyoSea", "order@tokyosea.jp"),
    (3, "Fromagerie Centrale", "vente@fromagerie-centrale.fr"),
    (4, "Pépinière du Sud", "contact@pepinieresud.fr"),
]

ingredients = [
    (1, "Saumon frais", "kg", 18.50, 2, "Poisson"),
    (2, "Thon rouge", "kg", 22.00, 2, "Poisson"),
    (3, "Riz sushi", "kg", 2.40, 1, "Céréales"),
    (4, "Avocat", "kg", 4.10, 4, "Légume"),
    (5, "Burrata", "pc", 1.80, 3, "Fromage"),
    (6, "Tomates cerises", "kg", 3.20, 4, "Légume"),
]

recipes = [
    (1, "Poke Saumon", "Saumon, riz, avocat"),
    (2, "Poke Thon", "Thon, riz, avocat"),
    (3, "Pizza Burrata", "Pizza napolitaine burrata et tomates cerises"),
    (4, "Sushi Mix", "Assortiment de sushis saumon et thon"),
]

recipe_ingredients = [
    (1, 1, 120), (1, 3, 150), (1, 4, 50),
    (2, 2, 120), (2, 3, 150), (2, 4, 50),
    (3, 5, 1),   (3, 6, 80),
    (4, 1, 60),  (4, 2, 60),  (4, 3, 150),
]

menu_items = [
    (1, "Poke Saumon", 1, 4.00, 11.90),
    (2, "Poke Thon",   2, 4.20, 12.50),
    (3, "Pizza Burrata", 3, 2.80, 9.90),
    (4, "Sushi Mix",     4, 3.50, 10.90),
]

avg_sales = {1: 45, 2: 32, 3: 28, 4: 38}
store_factors = {1: 1.00, 2: 0.85, 3: 0.75}
weekday_factors = {0: 0.8, 1: 0.9, 2: 1.0, 3: 1.05, 4: 1.2, 5: 1.25, 6: 1.1}

# ============================================================
# 🔢 Helpers
# ============================================================

def sell_price_for(mid: int) -> float:
    """Retourne le prix de vente d’un menu_item selon son ID."""
    return next(m[4] for m in menu_items if m[0] == mid)

# ============================================================
# 🧮 Génération des ventes réelles (60 jours)
# ============================================================

def generate_sales(days=60):
    lines = []
    today = datetime.now().date()
    for d in range(days):
        sales_date = today - timedelta(days=days - d)
        wd_factor = weekday_factors.get(sales_date.weekday(), 1.0)
        for store_id, s_factor in store_factors.items():
            for mid, _, __, ___, sell_price in menu_items:
                avg_qty = avg_sales[mid]
                qty = int(avg_qty * s_factor * wd_factor * random.uniform(0.9, 1.1))
                total = round(qty * sell_price, 2)
                lines.append(f"({store_id}, {mid}, '{sales_date}', {qty}, {sell_price}, {total})")
    return lines

# ============================================================
# 🔮 Génération des prévisions (7 jours)
# ============================================================

def generate_forecasts(forecast_id=1, horizon=7):
    lines = []
    today = datetime.now().date()
    for h in range(1, horizon + 1):
        f_date = today + timedelta(days=h)
        wd_factor = weekday_factors.get(f_date.weekday(), 1.0)
        for store_id, s_factor in store_factors.items():
            for mid, _, __, ___, sell_price in menu_items:
                avg_qty = avg_sales[mid]
                pred_qty = round(avg_qty * s_factor * wd_factor * random.uniform(0.95, 1.10))
                pred_rev = round(pred_qty * sell_price, 2)
                lines.append(f"({forecast_id}, {store_id}, {mid}, '{f_date}', {pred_qty}, {pred_rev})")
    return lines

# ============================================================
# 🧾 Construction du SQL final
# ============================================================

sql_lines = [
    "-- 🌱 dashboard_seed.sql (v1.0-stable, aligné avec schéma actuel)",
    "START TRANSACTION;",
    "",
    "-- 🏪 Stores",
    "INSERT IGNORE INTO stores (id, code, name, city, address, postal_code) VALUES",
    ",\n".join([
        f"({i}, '{c}', '{n}', '{n}', 'Adresse {n}', '{c}000')" for i, n, c in stores
    ]) + ";",
    "",
    "-- 🧑‍💼 Suppliers",
    "INSERT IGNORE INTO suppliers (id, name, email) VALUES",
    ",\n".join([f"({i}, '{n}', '{e}')" for i, n, e in suppliers]) + ";",
    "",
    "-- 🧂 Ingredients",
    "INSERT IGNORE INTO ingredients (id, name, category, unit, quantity, cost, supplier_id) VALUES",
    ",\n".join([
        f"({i}, '{n}', '{cat}', '{u}', 0, {p}, {sid})"
        for i, n, u, p, sid, cat in ingredients
    ]) + ";",
    "",
    "-- 👨‍🍳 Recipes",
    "INSERT IGNORE INTO recipes (id, name, description) VALUES",
    ",\n".join([f"({i}, '{n}', '{d}')" for i, n, d in recipes]) + ";",
    "",
    "-- 🧩 Recipe Ingredients",
    "INSERT IGNORE INTO recipe_ingredients (recipe_id, ingredient_id, quantity, unit, waste_rate) VALUES",
    ",\n".join([
        f"({r}, {ing}, {q}, 'g', 0)" for r, ing, q in recipe_ingredients
    ]) + ";",
    "",
    "-- 🍱 Menu Items (globaux, sans store_id)",
    "INSERT IGNORE INTO menu_items (id, name, category, cost_price, selling_price, recipe_id, supplier_id) VALUES",
    ",\n".join([
        f"({mid}, '{name}', 'Plats préparés', {cp}, {sp}, {rid}, NULL)"
        for mid, name, rid, cp, sp in menu_items
    ]) + ";",
    "",
    "-- 💰 Sales (60 jours, 3 stores, saisonnalité)",
    "INSERT IGNORE INTO sales (store_id, menu_item_id, sales_date, quantity, unit_price, total_price) VALUES",
    ",\n".join(generate_sales()) + ";",
    "",
    "-- 📈 Forecasts (7 jours, 3 stores)",
    "INSERT IGNORE INTO sales_forecasts (id, created_at, horizon_days) VALUES (1, NOW(), 7);",
    "",
    "INSERT IGNORE INTO forecast_details (forecast_id, store_id, menu_item_id, forecast_date, predicted_qty, predicted_revenue) VALUES",
    ",\n".join(generate_forecasts()) + ";",
    "",
    "COMMIT;",
]

# ============================================================
# 💾 Écriture du fichier
# ============================================================

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write("\n".join(sql_lines))

print(f"✅ Fichier SQL généré : {OUTPUT_FILE}")
