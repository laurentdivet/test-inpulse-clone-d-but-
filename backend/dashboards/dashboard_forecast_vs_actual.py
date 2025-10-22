from dash import Dash, html, dcc
import plotly.express as px
import pandas as pd
from backend.db import SessionLocal
from backend.models import SalesForecast, Sale, MenuItem, Store

def create_dashboard():
    app = Dash(__name__, requests_pathname_prefix="/dashboard/forecast-vs-actual/")
    session = SessionLocal()

    data = session.execute("""
        SELECT sf.forecast_date, mi.name AS product, s.name AS store,
               SUM(sf.predicted_sales) AS predicted, SUM(sa.quantity) AS actual
        FROM sales_forecasts sf
        JOIN menu_items mi ON sf.menu_item_id = mi.id
        JOIN stores s ON sf.store_id = s.id
        LEFT JOIN sales sa ON sa.menu_item_id = mi.id AND sa.store_id = s.id AND DATE(sa.sale_date) = sf.forecast_date
        GROUP BY sf.forecast_date, mi.name, s.name
        ORDER BY sf.forecast_date DESC
        LIMIT 300
    """).mappings().all()

    df = pd.DataFrame(data)
    fig = px.line(df, x="forecast_date", y=["predicted", "actual"], color="product", title="Prévisions vs Réel")

    app.layout = html.Div([
        html.H2("📈 Comparatif Prévisions vs Réel (Délice’Go)"),
        dcc.Graph(figure=fig)
    ])

    return app
