from database import SessionLocal
from backend.models import Supplier, Purchase, Customer, MenuItem, InventoryItem, Ingredient, Recipe
import pandas as pd
from tabulate import tabulate
import os
from datetime import datetime
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

EMAIL_SENDER = os.getenv("EMAIL_USER", "")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")
SMTP_SERVER = os.getenv("EMAIL_HOST", "smtp.mail.ovh.net")
SMTP_PORT = int(os.getenv("EMAIL_PORT", "465"))
EMAIL_TO = os.getenv("EMAIL_TO", "").split(",")  # Plusieurs destinataires séparés par des virgules

# Nouvelle session DB
session = SessionLocal()

# Créer dossier exports/DATE/ s’il n’existe pas
TODAY = datetime.now().strftime("%Y-%m-%d")
TIMESTAMP = datetime.now().strftime("%H-%M-%S")
EXPORT_DIR = os.path.join("exports", TODAY)
os.makedirs(EXPORT_DIR, exist_ok=True)

# Dictionnaire pour stocker toutes les DataFrames -> pour Excel global
exports_dict = {}

def save_export(df: pd.DataFrame, name: str):
    """Sauvegarde un DataFrame en CSV, Excel et ajoute à l'export global"""
    csv_path = os.path.join(EXPORT_DIR, f"{name}_{TIMESTAMP}.csv")
    xls_path = os.path.join(EXPORT_DIR, f"{name}_{TIMESTAMP}.xlsx")
    df.to_csv(csv_path, index=False)
    df.to_excel(xls_path, index=False)
    exports_dict[name] = df
    print(f"   ↳ Exporté : {csv_path} & {xls_path}")

def send_email_report(file_path, recipients):
    """Envoie le rapport consolidé par email via SMTP"""
    if not EMAIL_SENDER or not EMAIL_PASSWORD:
        print("⚠️ Email non configuré (.env manquant EMAIL_USER / EMAIL_PASSWORD)")
        return

    msg = EmailMessage()
    msg["Subject"] = f"📊 Rapport Inpulse-AI Clone {TODAY}"
    msg["From"] = EMAIL_SENDER
    msg["To"] = ", ".join(recipients)
    msg.set_content(
        "Bonjour,\n\nVeuillez trouver ci-joint le rapport consolidé du jour.\n\n"
        "À bientôt,\nInpulse-AI Clone 🚀"
    )

    # Attacher le fichier Excel
    with open(file_path, "rb") as f:
        msg.add_attachment(
            f.read(),
            maintype="application",
            subtype="vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename=os.path.basename(file_path),
        )

    try:
        # OVH = SSL sur port 465 / Gmail = STARTTLS port 587
        if SMTP_PORT == 465:
            with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
                server.login(EMAIL_SENDER, EMAIL_PASSWORD)
                server.send_message(msg)
        else:
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(EMAIL_SENDER, EMAIL_PASSWORD)
                server.send_message(msg)
        print(f"📧 Rapport envoyé à {recipients}")
    except Exception as e:
        print("❌ Erreur envoi email:", e)

def print_dashboard():
    print("\n📊 Dashboard Inpulse-AI Clone\n")

    # === Fournisseurs & Achats ===
    results = (
        session.query(Supplier.name, Purchase.amount)
        .join(Purchase, Supplier.id == Purchase.supplier_id)
        .all()
    )
    print("=== Fournisseurs & Achats ===")
    if results:
        df = pd.DataFrame(results, columns=["Fournisseur", "Montant (€)"])
        print(tabulate(df, headers="keys", tablefmt="psql", showindex=False))
        save_export(df, "fournisseurs_achats")

    # === Clients ===
    customers = session.query(Customer).all()
    print("\n=== Clients ===")
    if customers:
        df = pd.DataFrame([(c.name, c.email) for c in customers], columns=["Nom", "Email"])
        print(tabulate(df, headers="keys", tablefmt="psql", showindex=False))
        save_export(df, "clients")

    # === Articles de menu ===
    items = session.query(MenuItem).all()
    print("\n=== Articles de menu ===")
    if items:
        df = pd.DataFrame(
            [(i.name, i.category, i.selling_price) for i in items],
            columns=["Article", "Catégorie", "Prix (€)"],
        )
        print(tabulate(df, headers="keys", tablefmt="psql", showindex=False))
        save_export(df, "articles_menu")

    # === Inventaire ===
    inventory = session.query(InventoryItem).all()
    print("\n=== Inventaire ===")
    if inventory:
        df = pd.DataFrame(
            [(inv.name, inv.ean, inv.unit, inv.unit_price) for inv in inventory],
            columns=["Nom", "EAN", "Unité", "Prix Unitaire (€)"],
        )
        print(tabulate(df, headers="keys", tablefmt="psql", showindex=False))
        save_export(df, "inventaire")

    # === Recettes & Ingrédients ===
    recipes = (
        session.query(MenuItem.name, Ingredient.name, Recipe.quantity, Ingredient.unit)
        .join(Recipe, Recipe.menu_item_id == MenuItem.id)
        .join(Ingredient, Ingredient.id == Recipe.ingredient_id)
        .all()
    )
    print("\n=== Recettes & Ingrédients ===")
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
    cost_by_recipe = {}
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

    recipe_costs, recipe_prices = {}, {}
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
                    round(((recipe_prices[menu_item] - recipe_costs[menu_item]) / recipe_prices[menu_item] * 100), 1),
                )
                for menu_item in recipe_costs
            ],
            columns=["Plat", "Prix Vente (€)", "Coût Matière (€)", "Marge (%)"],
        )
        print(tabulate(df, headers="keys", tablefmt="psql", showindex=False))
        save_export(df, "marge_recettes")

    # === Export consolidé ===
    if exports_dict:
        global_report = os.path.join(EXPORT_DIR, f"rapport_global_{TIMESTAMP}.xlsx")
        with pd.ExcelWriter(global_report) as writer:
            for name, df in exports_dict.items():
                df.to_excel(writer, sheet_name=name[:30], index=False)
        print(f"\n📦 Rapport global consolidé exporté : {global_report}")

        # Envoyer par email si config ok
        if EMAIL_TO and EMAIL_TO[0]:
            send_email_report(global_report, EMAIL_TO)

if __name__ == "__main__":
    print_dashboard()
