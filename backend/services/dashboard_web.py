# dashboard_web.py — Dashboard Dash + login token + exports sécurisés (CSV / XLSX)
import os
import io
from datetime import datetime
from dotenv import load_dotenv
import pandas as pd
from dash import Dash, dcc, html, Input, Output, dash_table
import plotly.express as px
from flask import send_file, Response, request, session, redirect, url_for, render_template_string

load_dotenv()

# ----------------------
# Config / Auth
# ----------------------
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
EXPORT_TOKEN = os.getenv("EXPORT_TOKEN", "changeme")
APP_PORT = int(os.getenv("APP_PORT", 8050))

# --- Flask/Dash app ---
app = Dash(__name__, title="Inpulse Clone - Dashboard")
server = app.server
server.secret_key = SECRET_KEY

# ----------------------
# Simple login page (token)
# ----------------------
LOGIN_HTML = """
<!doctype html>
<title>Login - Inpulse Clone</title>
<h2>Se connecter</h2>
<form method="post">
  <label>Token : <input type="password" name="token" /></label>
  <button type="submit">Se connecter</button>
</form>
<p>
  <small>Utilise le token défini dans la variable d'environnement <code>EXPORT_TOKEN</code>.</small>
</p>
"""

@server.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        token = request.form.get("token", "")
        if token == EXPORT_TOKEN:
            session["authed"] = True
            return redirect("/")
        else:
            return render_template_string(LOGIN_HTML + "<p style='color:red'>Token invalide</p>")
    if session.get("authed"):
        return render_template_string("<p>Déjà connecté. <a href='/logout'>Déconnexion</a></p>")
    return render_template_string(LOGIN_HTML)

@server.route("/logout")
def logout():
    session.pop("authed", None)
    return redirect("/")

def require_auth_check():
    """Retourne True si la requête est autorisée :
       - session['authed'] == True OR
       - token query param matches EXPORT_TOKEN
    """
    if session.get("authed"):
        return True
    token = request.args.get("token") or request.form.get("token")
    if token and token == EXPORT_TOKEN:
        return True
    return False

# ----------------------
# DB reading (fallbacks)
# ----------------------
USE_DB = True
try:
    from database import SessionLocal
    session_db = SessionLocal()
    try:
        engine = session_db.get_bind()
    except Exception:
        engine = getattr(session_db, "bind", None)
except Exception as e:
    print("⚠️ database.SessionLocal introuvable — le dashboard utilisera des données d'exemple.")
    print("   (Erreur import DB: {})".format(e))
    USE_DB = False
    engine = None

def read_view_safe(view_name):
    """Lit une vue SQL si la DB est dispo; sinon DataFrame vide."""
    if not USE_DB or engine is None:
        return pd.DataFrame()
    try:
        sql = f"SELECT * FROM {view_name}"
        df = pd.read_sql(sql, con=engine)
        return df
    except Exception as e:
        print(f"⚠️ Impossible de lire la vue {view_name}: {e}")
        return pd.DataFrame()

# ----------------------
# Charger données / fallback
# ----------------------
df_orders = read_view_safe("dashboard_orders")
df_suppliers = read_view_safe("dashboard_supplier_orders")
df_margins = read_view_safe("dashboard_margins")

# fallback via dashboard_sales_margin si vide
if df_margins.empty:
    df_sales_margin = read_view_safe("dashboard_sales_margin")
    if not df_sales_margin.empty and "period" in df_sales_margin.columns:
        df = df_sales_margin.copy()
        agg = df.groupby("period").agg({
            "total_sales": "sum",
            "total_cost": "sum"
        }).reset_index()
        agg["period"] = pd.to_datetime(agg["period"]).dt.date
        agg["gross_margin"] = agg["total_sales"] - agg["total_cost"]
        agg["gross_margin_rate"] = (agg["gross_margin"] / agg["total_sales"]).fillna(0) * 100
        df_margins = agg.rename(columns={"total_sales":"total_revenue", "total_cost":"total_purchases"})

# jeux d’exemple si vide
if df_orders.empty:
    df_orders = pd.DataFrame([{
        "order_id": 1, "customer_name": "Jean Dupont",
        "created_at": "2025-10-01 17:14:50",
        "items": "2x Pizza Margherita, 1x Tiramisu",
        "total_qty": 3, "total_amount": 31.0
    }])
    df_orders["created_at"] = pd.to_datetime(df_orders["created_at"])

if df_suppliers.empty:
    df_suppliers = pd.DataFrame([{
        "period": "2025-10-01", "supplier_name": "Maraîcher Paris",
        "total_order_amount": 750.0, "nb_orders": 2
    }])
    df_suppliers["period"] = pd.to_datetime(df_suppliers["period"]).dt.date

if df_margins.empty:
    df_margins = pd.DataFrame([{
        "period": pd.to_datetime("2025-10-01").date(),
        "total_revenue": 1200.0, "total_purchases": 600.0,
        "gross_margin": 600.0, "gross_margin_rate": 50.0
    }])

# ----------------------
# Layout Dash
# ----------------------
app.layout = html.Div([
    html.H1("📊 Inpulse-AI Clone — Dashboard"),
    dcc.Tabs(id="tabs", value="tab-orders", children=[
        dcc.Tab(label="Commandes Clients", value="tab-orders"),
        dcc.Tab(label="Commandes Fournisseurs", value="tab-suppliers"),
        dcc.Tab(label="Marge Brute", value="tab-margins"),
    ]),
    html.Div(id="content", style={"paddingTop": "20px"})
])

def make_table(df, page_size=10):
    return dash_table.DataTable(
        data=df.to_dict("records"),
        columns=[{"name": c, "id": c} for c in df.columns],
        page_size=page_size,
        style_table={"overflowX": "auto"},
        style_cell={"textAlign": "left", "padding": "6px"},
        style_header={"backgroundColor": "rgb(230,230,230)", "fontWeight":"bold"},
    )

# ----------------------
# Callbacks Dash
# ----------------------
@app.callback(Output("content", "children"), Input("tabs", "value"))
def render_tab(tab_value):
    if tab_value == "tab-orders":
        fig = px.bar(df_orders, x="created_at", y="total_amount",
                     color="customer_name", hover_data=["items"], title="Commandes clients")
        return html.Div([
            dcc.Graph(figure=fig),
            html.Button("📥 Export CSV", id="btn-orders-csv"),
            html.Button("📥 Export Excel", id="btn-orders-xlsx"),
            make_table(df_orders.sort_values("created_at", ascending=False))
        ])

    elif tab_value == "tab-suppliers":
        fig = px.bar(df_suppliers, x="period", y="total_order_amount",
                     color="supplier_name", title="Commandes fournisseurs")
        return html.Div([
            dcc.Graph(figure=fig),
            html.Button("📥 Export CSV", id="btn-suppliers-csv"),
            html.Button("📥 Export Excel", id="btn-suppliers-xlsx"),
            make_table(df_suppliers.sort_values("period", ascending=False))
        ])

    elif tab_value == "tab-margins":
        fig = px.line(df_margins, x="period", y="gross_margin_rate",
                      title="Taux de marge brute (%)")
        return html.Div([
            dcc.Graph(figure=fig),
            html.Button("📥 Export CSV", id="btn-margins-csv"),
            html.Button("📥 Export Excel", id="btn-margins-xlsx"),
            make_table(df_margins.sort_values("period", ascending=False))
        ])

    return html.Div("Onglet inconnu")

# ----------------------
# Exports sécurisés
# ----------------------
def make_csv_response(df, filename):
    df = df.copy()
    for col in df.select_dtypes(include=["datetime64[ns]", "datetime64[ns, UTC]"]):
        df[col] = df[col].astype(str)
    csv_data = df.to_csv(index=False)
    return Response(csv_data, mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment;filename={filename}"})

def make_xlsx_response(df, filename):
    df = df.copy()
    for col in df.select_dtypes(include=["datetime64[ns]", "datetime64[ns, UTC]"]):
        df[col] = df[col].astype(str)
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="export")
    output.seek(0)
    return send_file(output, as_attachment=True, download_name=filename,
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

@server.route("/export/<string:what>.<string:fmt>", methods=["GET"])
def export_data(what, fmt):
    if not require_auth_check():
        return Response("Unauthorized", status=401)

    if what == "orders":
        df = df_orders
    elif what == "suppliers":
        df = df_suppliers
    elif what == "margins":
        df = df_margins
    else:
        return Response("Not found", status=404)

    if fmt == "csv":
        return make_csv_response(df, f"{what}.csv")
    elif fmt in ("xls", "xlsx"):
        return make_xlsx_response(df, f"{what}.xlsx")
    return Response("Format non supporté", status=400)

# ----------------------
# Run
# ----------------------
if __name__ == "__main__":
    print(f"Dashboard en ligne : http://127.0.0.1:{APP_PORT}/")
    app.run(debug=True, port=APP_PORT)
