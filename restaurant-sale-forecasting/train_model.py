import os
import json
import joblib
import pandas as pd
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import numpy as np

# === 1. Charger le dataset préparé ===
dataset_file = "data/dataset_sales_global.csv"  # version agrégée
if not os.path.exists(dataset_file):
    raise FileNotFoundError("❌ Dataset introuvable, exécute d'abord prepare_dataset.py")

df = pd.read_csv(dataset_file)
print(f"✅ Dataset chargé : {len(df)} lignes")

# === 2. Définir X et y ===
if "total_sales" not in df.columns:
    raise ValueError("❌ La colonne 'total_sales' est manquante dans le dataset global (target)")

y = df["total_sales"]
X = df.drop(columns=["total_sales", "date"], errors="ignore")

# === 3. Encodage des colonnes catégorielles ===
for col in X.select_dtypes(include=["object"]).columns:
    X[col] = X[col].astype("category").cat.codes

print(f"📋 Features utilisées : {list(X.columns)}")

# === 4. Split train/test ===
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# === 5. Entraînement du modèle ===
model = XGBRegressor(
    n_estimators=300,
    learning_rate=0.1,
    max_depth=6,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42
)
model.fit(X_train, y_train)

# === 6. Évaluation ===
y_pred = model.predict(X_test)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2 = r2_score(y_test, y_pred)

print(f"📊 RMSE : {rmse:.2f}")
print(f"📊 R²   : {r2:.3f}")

# === 7. Sauvegarde du modèle et des features ===
os.makedirs("models", exist_ok=True)
joblib.dump(model, "models/sales_forecast_model.pkl")

with open("models/feature_cols.json", "w") as f:
    json.dump(list(X.columns), f)

with open("models/metrics.json", "w") as f:
    json.dump({"rmse": rmse, "r2": r2}, f)

print("✅ Modèle, features et métriques sauvegardés dans /models")
