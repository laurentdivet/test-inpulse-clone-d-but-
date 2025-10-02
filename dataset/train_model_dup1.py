import os
import pandas as pd
import xgboost as xgb
import joblib
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()
DB_USER = os.getenv("DB_USER"); DB_PASS = os.getenv("DB_PASS")
DB_HOST = os.getenv("DB_HOST"); DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
engine = create_engine(f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

df = pd.read_sql("SELECT order_date, quantity FROM sales_fact", engine)
df["order_date"] = pd.to_datetime(df["order_date"])
df["day"] = df["order_date"].dt.day
df["month"] = df["order_date"].dt.month
df["weekday"] = df["order_date"].dt.weekday
df["year"] = df["order_date"].dt.year

X = df[["day","month","weekday","year"]]
y = df["quantity"]

model = xgb.XGBRegressor(n_estimators=150, learning_rate=0.08, max_depth=6)
model.fit(X, y)

os.makedirs("models", exist_ok=True)
joblib.dump(model, "models/sales_xgb.pkl")
print("✅ Modèle entraîné → models/sales_xgb.pkl")
