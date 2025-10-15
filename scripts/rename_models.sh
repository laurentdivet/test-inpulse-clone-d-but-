#!/usr/bin/env bash
set -e
echo "🔧 Harmonisation des noms de fichiers modèles (singulier)..."

cd backend/models

# --- Commandes de renommage ---
mv orders.py order.py 2>/dev/null || true
mv order_items.py order_item.py 2>/dev/null || true
mv sales.py sale.py 2>/dev/null || true
mv ingredients.py ingredient.py 2>/dev/null || true
mv recipes.py recipe.py 2>/dev/null || true
mv recipe_ingredients.py recipe_ingredient.py 2>/dev/null || true
mv inventory_items.py inventory_item.py 2>/dev/null || true
mv supplier_items.py supplier_item.py 2>/dev/null || true

echo "✅ Renommage terminé avec succès."

# --- Vérification rapide ---
echo
echo "📂 Liste finale des modèles :"
ls -1 *.py | sort
