import dash
from dash import dcc, html, dash_table, Input, Output, State
import plotly.express as px
import pandas as pd
import mysql.connector
import os
import io
from datetime import datetime
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer,
    Image as RLImage, PageBreak, TableOfContents
)
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import plotly.io as pio
import plotly.graph_objects as go

# ============ Connexion MySQL ============
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "inpulse_app")
DB_PASS = os.getenv("DB_PASS", "")
DB_NAME = os.getenv("DB_NAME", "inpulse")

def query_mysql(sql):
    conn = mysql.connector.connect(
        host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME
    )
    df = pd.read_sql(sql, conn)
    conn.close()
    return df

# ============ Charger données ============
df_global = query_mysql("SELECT * FROM dashboard_kpi_global;")
df_all = query_mysql("SELECT * FROM dashboard_all;")

# Périodes
periodes = sorted(df_all["period"].unique())
DEFAULT_PERIOD = [periodes[-1]] if len(periodes) > 0 else []

# Granularités
if "granularity" in df_all.columns:
    granularites = sorted(df_all["granularity"].unique())
else:
    granularites = ["jour", "semaine", "mois"]
DEFAULT_GRANULARITY = [granularites[0]]

# Traductions colonnes / labels / granularité
translations = {
    "fr": {
        "title": "Rapport Dashboard Prévisions & Réel",
        "subtitle": "Date du rapport",
        "graph_title": "CA Réel vs Prévision",
        "granularity_values": {"jour": "Jour", "semaine": "Semaine", "mois": "Mois"},
        "columns": {
            "period": "Période",
            "granularity": "Granularité",
            "supplier_name": "Fournisseur",
            "real_revenue": "CA Réel",
            "forecast_revenue": "CA Prévisionnel",
            "gross_margin": "Marge brute",
            "gross_margin_rate": "Taux de marge (%)"
        },
        "report": {
            "title": "📑 Rapport Complet",
            "intro": "Ce rapport contient une synthèse des indicateurs de performance, des comparaisons CA/Marge et une analyse météo.",
            "toc": "📖 Table des matières",
            "graph1": "Graphique 1 : CA Réel vs Prévision",
            "graph2": "Graphique 2 : CA et Marge brute",
            "graph3": "Graphique 3 : Ventes vs Température",
            "table": "Tableau Résumé"
        }
    },
    "en": {
        "title": "Dashboard Forecast & Actual Report",
        "subtitle": "Report Date",
        "graph_title": "Actual vs Forecast Revenue",
        "granularity_values": {"jour": "Day", "semaine": "Week", "mois": "Month"},
        "columns": {
            "period": "Period",
            "granularity": "Granularity",
            "supplier_name": "Supplier",
            "real_revenue": "Actual Revenue",
            "forecast_revenue": "Forecast Revenue",
            "gross_margin": "Gross Margin",
            "gross_margin_rate": "Margin Rate (%)"
        },
        "report": {
            "title": "📑 Full Report",
            "intro": "This report provides a summary of performance indicators, revenue/margin comparisons, and weather analysis.",
            "toc": "📖 Table of Contents",
            "graph1": "Chart 1: Actual vs Forecast Revenue",
            "graph2": "Chart 2: Revenue and Gross Margin",
            "graph3": "Chart 3: Sales vs Temperature",
            "table": "Summary Table"
        }
    }
}

# ============ App Dash ============
app = dash.Dash(__name__, suppress_callback_exceptions=True)
app.title = "Dashboard Prévisions & Réel"
server = app.server

app.layout = html.Div([
    dcc.Location(id="url", refresh=False),

    html.H1("📊 Dashboard Prévisions & Réel"),

    # Sélecteur de langue
    html.Div([
        html.Label("Langue du rapport :"),
        dcc.Dropdown(
            id="language-selector",
            options=[
                {"label": "Français", "value": "fr"},
                {"label": "English", "value": "en"}
            ],
            value="fr",
            clearable=False
        )
    ], style={"width": "250px", "margin-bottom": "30px"}),

    # Sélecteur granularités
    html.Div([
        html.Label("Sélectionnez une ou plusieurs granularités :"),
        dcc.Dropdown(
            id="granularity-selector",
            options=[{"label": g.capitalize(), "value": g} for g in granularites],
            value=DEFAULT_GRANULARITY,
            multi=True,
            clearable=False
        )
    ], style={"width": "500px", "margin-bottom": "30px"}),

    # Sélecteur périodes
    html.Div([
        html.Label("Sélectionnez une ou plusieurs périodes :"),
        dcc.Dropdown(
            id="periode-selector",
            options=[{"label": p, "value": p} for p in periodes],
            value=DEFAULT_PERIOD,
            multi=True,
            clearable=False
        )
    ], style={"width": "500px", "margin-bottom": "30px"}),

    # Graphique
    dcc.Graph(id="ca-vs-pred-graph"),

    # Tableau
    dash_table.DataTable(
        id="data-table",
        columns=[{"name": i, "id": i} for i in df_all.columns],
        data=df_all.to_dict("records"),
        page_size=15,
        style_table={"overflowX": "auto"},
    ),

    # Boutons export
    html.Div([
        html.Button("📥 CSV", id="export-csv-btn", n_clicks=0),
        html.Button("📥 Excel", id="export-excel-btn", n_clicks=0),
        html.Button("📥 PDF simple", id="export-pdf-btn", n_clicks=0),
        html.Button("🖼 PNG graphique", id="export-png-btn", n_clicks=0),
        html.Button("📑 Rapport complet", id="export-report-btn", n_clicks=0),
        dcc.Download(id="download-data")
    ], style={"margin-top": "20px", "display": "flex", "gap": "10px"})
])

# ============ Callback Dashboard ============
@app.callback(
    [Output("ca-vs-pred-graph", "figure"),
     Output("data-table", "data")],
    [Input("periode-selector", "value"),
     Input("granularity-selector", "value"),
     Input("language-selector", "value")]
)
def update_dashboard(selected_periods, selected_granularities, lang):
    if not selected_periods:
        selected_periods = DEFAULT_PERIOD
    if not selected_granularities:
        selected_granularities = DEFAULT_GRANULARITY

    df_filtered = df_all[df_all["period"].isin(selected_periods)]
    if "granularity" in df_filtered.columns:
        df_filtered = df_filtered[df_filtered["granularity"].isin(selected_granularities)]

    T = translations.get(lang, translations["fr"])
    col_map = T["columns"]
    gran_map = T["granularity_values"]

    df_display = df_filtered.copy()
    if "granularity" in df_display.columns:
        df_display["granularity"] = df_display["granularity"].replace(gran_map)
    df_display = df_display.rename(columns=col_map)

    if "real_revenue" in df_filtered.columns and "forecast_revenue" in df_filtered.columns:
        fig = px.bar(
            df_filtered,
            x="supplier_name" if "supplier_name" in df_filtered.columns else "period",
            y=["real_revenue", "forecast_revenue"],
            color="period",
            barmode="group",
            labels={k: v for k, v in col_map.items()},
            title=f"{T['graph_title']} - {', '.join([gran_map.get(g, g) for g in selected_granularities])}"
        )
    else:
        fig = px.scatter(title="Colonnes manquantes")

    return fig, df_display.to_dict("records")

# ============ Callback Exports ============
@app.callback(
    Output("download-data", "data"),
    [Input("export-csv-btn", "n_clicks"),
     Input("export-excel-btn", "n_clicks"),
     Input("export-pdf-btn", "n_clicks"),
     Input("export-png-btn", "n_clicks"),
     Input("export-report-btn", "n_clicks")],
    [State("language-selector", "value"),
     State("data-table", "data"),
     State("ca-vs-pred-graph", "figure")],
    prevent_initial_call=True
)
def export_data(n_csv, n_excel, n_pdf, n_png, n_report, lang, table_data, fig_json):
    df_display = pd.DataFrame(table_data)
    today_str = datetime.today().strftime("%Y%m%d")
    filename_base = f"dashboard_export_{lang}_{today_str}"

    ctx = dash.callback_context
    if not ctx.triggered:
        return None
    btn = ctx.triggered[0]["prop_id"].split(".")[0]

    # CSV
    if btn == "export-csv-btn":
        return dcc.send_data_frame(df_display.to_csv, f"{filename_base}.csv", index=False)

    # Excel
    elif btn == "export-excel-btn":
        return dcc.send_data_frame(df_display.to_excel, f"{filename_base}.xlsx", index=False)

    # PDF simple
    elif btn == "export-pdf-btn":
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        T = translations[lang]
        styles = getSampleStyleSheet()
        elements.append(Paragraph(T["title"], styles["Title"]))
        elements.append(Paragraph(f"{T['subtitle']}: {datetime.today().strftime('%d/%m/%Y')}", styles["Normal"]))
        elements.append(Spacer(1, 20))

        if fig_json:
            fig = go.Figure(fig_json)
            img = pio.to_image(fig, format="png", width=700, height=400)
            elements.append(RLImage(io.BytesIO(img), width=450, height=250))
            elements.append(Spacer(1, 20))

        if not df_display.empty:
            data = [list(df_display.columns)] + df_display.astype(str).values.tolist()
            table = Table(data, repeatRows=1)
            elements.append(table)

        doc.build(elements)
        buffer.seek(0)
        return dcc.send_bytes(buffer.getvalue, f"{filename_base}.pdf")

    # PNG du graphique
    elif btn == "export-png-btn" and fig_json:
        fig = go.Figure(fig_json)
        img_bytes = pio.to_image(fig, format="png", width=1200, height=800, scale=2)
        return dcc.send_bytes(img_bytes, f"{filename_base}.png")

    # Rapport PDF complet
    elif btn == "export-report-btn":
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        T = translations[lang]["report"]
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle("TitleStyle", parent=styles["Title"], fontSize=18, textColor=colors.HexColor("#003366"), alignment=1)

        # Page de garde
        elements.append(Paragraph(T["title"], title_style))
        elements.append(Paragraph(f"Généré le {datetime.today().strftime('%d/%m/%Y')}", styles["Normal"]))
        elements.append(Spacer(1, 40))
        elements.append(Paragraph(T["intro"], styles["Normal"]))
        elements.append(PageBreak())

        # Table des matières
        toc = TableOfContents()
        elements.append(Paragraph(T["toc"], styles["Heading1"]))
        elements.append(toc)
        elements.append(PageBreak())

        # Graphique 1
        if fig_json:
            fig1 = go.Figure(fig_json)
            img1 = pio.to_image(fig1, format="png", width=700, height=400)
            elements.append(Paragraph(T["graph1"], styles["Heading1"]))
            elements.append(RLImage(io.BytesIO(img1), width=450, height=250))
            elements.append(PageBreak())

        # Graphique 2
        if "CA Réel" in df_display.columns and "Marge brute" in df_display.columns:
            fig2 = px.line(df_display, x=df_display.columns[0], y=["CA Réel", "Marge brute"])
            img2 = pio.to_image(fig2, format="png", width=700, height=400)
            elements.append(Paragraph(T["graph2"], styles["Heading1"]))
            elements.append(RLImage(io.BytesIO(img2), width=450, height=250))
            elements.append(PageBreak())

        # Graphique 3
        if "CA Réel" in df_display.columns and "temperature" in df_display.columns:
            fig3 = px.scatter(df_display, x="temperature", y="CA Réel", trendline="ols")
            img3 = pio.to_image(fig3, format="png", width=700, height=400)
            elements.append(Paragraph(T["graph3"], styles["Heading1"]))
            elements.append(RLImage(io.BytesIO(img3), width=450, height=250))
            elements.append(PageBreak())

        # Tableau final
        if not df_display.empty:
            elements.append(Paragraph(T["table"], styles["Heading1"]))
            data = [list(df_display.columns)] + df_display.astype(str).values.tolist()
            table = Table(data, repeatRows=1)
            elements.append(table)

        doc.build(elements)
        buffer.seek(0)
        return dcc.send_bytes(buffer.getvalue, f"{filename_base}_report.pdf")

    return None


if __name__ == "__main__":
    app.run(debug=True)
