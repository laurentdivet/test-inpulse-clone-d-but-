import datetime
import pandas as pd
import joblib

_model = None

def _load():
    global _model
    if _model is None:
        _model = joblib.load("models/sales_xgb.pkl")
    return _model

def predict_sales(days=7):
    model = _load()
    today = datetime.date.today()
    future = [today + datetime.timedelta(days=i) for i in range(1, days+1)]
    df = pd.DataFrame({
        "day": [d.day for d in future],
        "month": [d.month for d in future],
        "weekday": [d.weekday() for d in future],
        "year": [d.year for d in future],
    })
    y = model.predict(df)
    return [{"date": d.isoformat(), "sales": round(float(p), 2)} for d, p in zip(future, y)]
