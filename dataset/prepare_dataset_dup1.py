# prepare_dataset.py — extrait sales_fact et prépare dataset_sales.csv
import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Charger variables d'environnement
load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

# Connexion MySQL
engine = create_engine(
    f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

print("✅ Connecté à MySQL")

# Lire la table sales_fact
query = """
SELECT 
    id,
    order_id,
    menu_item,
    quantity,
    total,
    order_date
FROM sales_fact
ORDER BY order_date
"""
df = pd.read_sql(query, engine)

if df.empty:
    print("⚠️ Aucune donnée trouvée dans sales_fact")
else:
    print(f"📦 {len(df)} lignes chargées depuis sales_fact")

# Transformation minimale
df["order_date"] = pd.to_datetime(df["order_date"])
df = df.sort_values("order_date")

# Exemple d’agrégation : ventes par jour
df_daily = df.groupby(df["order_date"].dt.date).agg({
    "total": "sum",
    "quantity": "sum"
}).reset_index()

df_daily = df_daily.rename(columns={
    "order_date": "date",
    "total": "daily_sales",
    "quantity": "daily_qty"
})

# Sauvegarde CSV
output_path = "dataset_sales.csv"
df_daily.to_csv(output_path, index=False)
print(f"✅ Dataset sauvegardé → {output_path}")
