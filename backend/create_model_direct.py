#!/usr/bin/env python3
import os

model_dir = "models/ml"
os.makedirs(model_dir, exist_ok=True)
model_path = os.path.join(model_dir, "xgb_model_latest.json")

try:
    import xgboost as xgb
    import numpy as np
    
    print("🔧 Création modèle XGBoost...")
    model = xgb.XGBRegressor(n_estimators=1, max_depth=1, random_state=42)
    X = np.array([[10.0, 1, 0, 1, 1], [15.0, 2, 1, 2, 2], [12.0, 3, 0, 3, 3]])
    y = np.array([5.0, 7.0, 6.0])
    model.fit(X, y)
    model.save_model(model_path)
    print(f"✅ Modèle créé : {model_path}")
except Exception as e:
    print(f"⚠️ Erreur : {e}")
    print(f"📝 Création placeholder...")
    with open(model_path, "w") as f:
        f.write('{"dummy": true}\n')
    print(f"✅ Placeholder créé : {model_path}")

if os.path.exists(model_path):
    size = os.path.getsize(model_path)
    print(f"📄 Fichier: {model_path} ({size} bytes)")
else:
    print(f"❌ Fichier non créé: {model_path}")
