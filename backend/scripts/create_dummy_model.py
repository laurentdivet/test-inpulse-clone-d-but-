#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Crée un modèle XGBoost factice pour les tests

Ce script doit être robuste et ne jamais échouer.
S'il est impossible d'importer/entraîner XGBoost, il crée
un fichier JSON factice utilisable comme simple placeholder.
"""

import os
import sys

# Ajouter le répertoire backend au path
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

# Essaye d'importer xgboost/numpy, sinon bascule en mode factice
HAVE_XGB = True
try:
    import xgboost as xgb
    import numpy as np
except Exception as e:  # large net, environnement CI parfois limité
    print(f"⚠️ Impossible d'importer xgboost/numpy: {e}")
    HAVE_XGB = False

# Créer répertoire si nécessaire
model_dir = os.path.join(BACKEND_DIR, "models", "ml")
os.makedirs(model_dir, exist_ok=True)

model_path = os.path.join(model_dir, "xgb_model_latest.json")

if HAVE_XGB:
    try:
        print("🔧 Création d'un modèle XGBoost factice...")
        model = xgb.XGBRegressor(n_estimators=1, max_depth=1, random_state=42)

        # Entraîner avec des données factices
        # Features attendues par predict_sales : price, weekday, is_weekend, month, day
        X = np.array([
            [10.0, 1, 0, 1, 1],
            [15.0, 2, 1, 2, 2],
            [12.0, 3, 0, 3, 3],
            [8.0, 4, 0, 4, 4],
            [20.0, 5, 1, 5, 5]
        ])
        y = np.array([5.0, 7.0, 6.0, 4.0, 10.0])

        model.fit(X, y)
        model.save_model(model_path)
        print(f"✅ Modèle factice créé : {model_path}")
        try:
            print(f"   Prédiction test : {model.predict(X[:1])[0]:.2f}")
        except Exception:
            pass
    except Exception as e:
        # Environnement trop limité pour entraîner/sauvegarder un vrai modèle
        print(f"⚠️ Création du modèle XGBoost impossible: {e}")
        # Fallback: fichier JSON placeholder
        with open(model_path, "w", encoding="utf-8") as f:
            f.write("{\n  \"dummy\": true\n}\n")
        print(f"✅ Placeholder créé : {model_path}")
else:
    # Fallback: fichier JSON placeholder
    with open(model_path, "w", encoding="utf-8") as f:
        f.write("{\n  \"dummy\": true\n}\n")
    print(f"✅ Placeholder créé sans xgboost : {model_path}")

# Note: pas de sys.exit() car ce script peut être importé comme module
if __name__ == "__main__":
    sys.exit(0)

