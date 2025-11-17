#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 Dashboard : Customer Orders (Délice’Go v10.8.3 Stable ✅)
------------------------------------------------------------
Visualise et exporte les principales vues et agrégats :
 - Fournisseurs & Achats
 - Clients
 - Articles de menu
 - Inventaire
 - Recettes & Coûts matière
 - Marges
Génère un rapport Excel consolidé et envoie par email.
============================================================
"""

from __future__ import annotations
import os
from datetime import datetime
import pandas as pd
from tabulate import tabulate
import smtplib
from email.message import EmailMessage
from sqlalchemy import func
from dotenv import load_dotenv

# ============================================================
# 🧩 Imports projet (corrigés et stables)
# ============================================================
from backend.db import SessionLocal
from backend.models import (
    Supplier,
    Purchase,
    Customer,
    MenuItem,
    InventoryItem,
    Ingredient,
    Recipe,
)

# ============================================================
# ⚙️ Configuration générale
# ============================================================
load_dotenv()

EMAIL_SENDER = os.getenv("EMAIL_USER", "")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")
SMTP_SERVER = os.getenv("EMAIL_HOST", "smtp.mail.ovh.net")
SMTP_PORT = int(os.getenv("EMAIL_PORT", "465"))
EMAIL_TO = [e.strip() for e in os.getenv("EMAIL_TO", "").split(",") if e.strip()]

TODAY = datetime.now().strftime("%Y-%m-%d")
TIMESTAMP = datetime.now().strftime("%H-%M-%S")
EXPORT_DIR = os.path.join("exports", TODAY)
os.makedirs(EXPORT_DIR, exist_ok=True)

exports_dict: dict[str, pd.DataFrame] = {}
session = SessionLocal()

# ============================================================
# 💾 Fonctions utilitaires
# ============================================================
def save_export(df: pd.DataFrame, name: str) -> None:
    """Sauvegarde un DataFrame en CSV & Excel + ajoute au rapport global."""
    csv_path = os.path.join(EXPORT_DIR, f"{name}_{TIMESTAMP}.csv")
    xls_path = os.path.join(EXPORT_DIR, f"{name}_{TIMESTAMP}.xlsx")
    df.to_csv(csv_path, index=False)
    df.to_excel(xls_path, index=False)
    exports_dict[name] = df
    print(f"   ↳ Exporté : {csv_path} & {xls_path}")


def send_email_report(file_path: str, recipients: list[str]) -> None:
    """Envoie le rapport consolidé par email (SMTP SSL/TLS)."""
    if not EMAIL_SENDER or not EMAIL_PASSWORD:
        print("⚠️ Email non configuré : variables .env manquantes (EMAIL_USER / EMAIL_PASSWORD)")
        return

    msg = EmailMessage()
    msg["Subject"] = f"📊 Rapport Délice’Go – Inpulse-AI Clone ({TODAY})"
    msg["From"] = EMAIL_SENDER
    msg["To"] = ", ".join(recipients)
    msg.set_content(
        "Bonjour,\n\nVeuillez trouver ci-joint le rapport consolidé du jour.\n\n"
        "Cordialement,\nL’équipe Délice’Go 🍣"
    )

    with open(file_path, "rb") as f:
        msg.add_attachment(
            f.read(),
            maintype="application",
            subtype="vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename=os.path.basename(file_path),
        )

    try:
        if SMTP_PORT == 465:
            with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
                server.login(EMAIL_SENDER, EMAIL_PASSWORD)
                server.send_message(msg)
        else:
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(EMAIL_SENDER, EMAIL_PASSWORD)
                server.send_message(msg)
        print(f"📧 Rapport envoyé à {', '.join(recipients)}")
    except Exception as e:
        print("❌ Erreur lors de l’envoi du mail :", e)


# ============================================================
# 🧮 Fonction principale du Dashboard
# ============================================================
def print_dashboard() -> None:
    print("\n📊 Dashboard Délice’Go – Inpulse-AI Clone\n")

    # === Fournisseurs & Achats ===
    print("=== Fournisseurs & Achats ===")
    results = (
        session.query(
            Supplier.name,
            func.sum(Purchase.total_cost).label("total_spent"),
        )
        .join(Purchase, Supplier.id == Purchase.supplier_id)
        .group_by(Supplier.id)
        .order_by(func.sum(Purchase.total_cost).desc())
        .all()
    )
    if results:
        df = pd.DataFrame(results, columns=["Fournisseur", "Montant (€)"])
        print(tabulate(df, headers="keys", tablefmt="psql", showindex=False))
        save_export(df, "fournisseurs_achats")

    # === Clients ===
    print("\n=== Clients ===")
    customers = session.query(Customer).all()
    if customers:
        df = pd.DataFrame([(c.name, c.email) for c in customers], columns=["Nom", "Email"])
        print(tabulate(df, headers="keys", tablefmt="psql", showindex=False))
        save_export(df, "clients")

    # === Articles de menu ===
    print("\n=== Articles de menu ===")
    items = session.query(MenuItem).all()
    if items:
        df = pd.DataFrame(
            [(i.name, i.category, i.selling_price) for i in items],
            columns=["Article", "Catégorie", "Prix (€)"],
        )
        print(tabulate(df, headers="keys", tablefmt="psql", showindex=False))
        save_export(df, "articles_menu")

    # === Inventaire ===
    print("\n=== Inventaire ===")
    inventory = session.query(InventoryItem).all()
    if inventory:
        df = pd.DataFrame(
            [(inv.name, inv.ean, inv.unit, inv.unit_cost) for inv in inventory],
            columns=["Nom", "EAN", "Unité", "Prix Unitaire (€)"],
        )
        print(tabulate(df, headers="keys", tablefmt="psql", showindex=False))
        save_export(df, "inventaire")

    # === Recettes & Ingrédients ===
    print("\n=== Recettes & Ingrédients ===")
    recipes = (
        session.query(MenuItem.name, Ingredient.name, Recipe.quantity, Ingredient.unit)
        .join(Recipe, Recipe.menu_item_id == MenuItem.id)
        .join(Ingredient, Ingredient.id == Recipe.ingredient_id)
        .all()
    )
    if recipes:
        df = pd.DataFrame(recipes, columns=["Plat", "Ingrédient", "Quantité", "Unité"])
        print(tabulate(df, headers="keys", tablefmt="psql", showindex=False))
        save_export(df, "recettes_ingredients")

    # === Coût matière par recette ===
    print("\n=== Coût matière par recette ===")
    results = (
        session.query(
            MenuItem.name,
            (Recipe.quantity * Ingredient.unit_cost).label("ingredient_cost"),
        )
        .join(Recipe, Recipe.menu_item_id == MenuItem.id)
        .join(Ingredient, Ingredient.id == Recipe.ingredient_id)
        .all()
    )
    cost_by_recipe: dict[str, float] = {}
    for menu_item, cost in results:
        cost_by_recipe[menu_item] = cost_by_recipe.get(menu_item, 0) + float(cost)

    if cost_by_recipe:
        df = pd.DataFrame(
            [(menu_item, round(total_cost, 2)) for menu_item, total_cost in cost_by_recipe.items()],
            columns=["Plat", "Coût Matière (€)"],
        )
        print(tabulate(df, headers="keys", tablefmt="psql", showindex=False))
        save_export(df, "cout_matiere")

    # === Marge brute par recette ===
    print("\n=== Marge brute par recette ===")
    results = (
        session.query(
            MenuItem.name,
            MenuItem.selling_price,
            (Recipe.quantity * Ingredient.unit_cost).label("ingredient_cost"),
        )
        .join(Recipe, Recipe.menu_item_id == MenuItem.id)
        .join(Ingredient, Ingredient.id == Recipe.ingredient_id)
        .all()
    )
    recipe_costs: dict[str, float] = {}
    recipe_prices: dict[str, float] = {}
    for menu_item, selling_price, cost in results:
        recipe_costs[menu_item] = recipe_costs.get(menu_item, 0) + float(cost)
        recipe_prices[menu_item] = selling_price

    if recipe_costs:
        df = pd.DataFrame(
            [
                (
                    menu_item,
                    recipe_prices[menu_item],
                    round(recipe_costs[menu_item], 2),
                    round(
                        ((recipe_prices[menu_item] - recipe_costs[menu_item]) / recipe_prices[menu_item]) * 100, 1
                    ),
                )
                for menu_item in recipe_costs
            ],
            columns=["Plat", "Prix Vente (€)", "Coût Matière (€)", "Marge (%)"],
        )
        print(tabulate(df, headers="keys", tablefmt="psql", showindex=False))
        save_export(df, "marge_recettes")

    # === Rapport global Excel ===
    if exports_dict:
        global_report = os.path.join(EXPORT_DIR, f"rapport_global_{TIMESTAMP}.xlsx")
        with pd.ExcelWriter(global_report) as writer:
            for name, df in exports_dict.items():
                df.to_excel(writer, sheet_name=name[:30], index=False)
        print(f"\n📦 Rapport consolidé exporté : {global_report}")

        if EMAIL_TO:
            send_email_report(global_report, EMAIL_TO)


# ============================================================
# 🚀 Entrée principale
# ============================================================
if __name__ == "__main__":
    print_dashboard()
