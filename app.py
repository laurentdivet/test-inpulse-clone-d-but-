import dash
from dash import dcc, html, dash_table, Input, Output
import plotly.express as px
import pandas as pd
import mysql.connector
import os
import io
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import plotly.io as pio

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
        }
    }
}

# ============ App Dash ============
app = dash.Dash(__name__, suppress_callback_exceptions=True)
app.title = "Dashboard Prévisions & Réel"
server = app.server

app.layout = html.Div([
    dcc.Location(id="url", refresh=False),  # permet de capter infos navigateur

    html.H1("📊 Dashboard Prévisions & Réel"),

    # Sélecteur de langue (peut écraser la détection automatique)
    html.Div([
        html.Label("Langue du rapport :"),
        dcc.Dropdown(
            id="language-selector",
            options=[
                {"label": "Français", "value": "fr"},
                {"label": "English", "value": "en"}
            ],
            value="fr",  # sera remplacé automatiquement
            clearable=False
        )
    ], style={"width": "250px", "margin-bottom": "30px"}),

    # Sélecteur multi-granularités + boutons
    html.Div([
        html.Label("Sélectionnez une ou plusieurs granularités :"),
        dcc.Dropdown(
            id="granularity-selector",
            options=[{"label": g.capitalize(), "value": g} for g in granularites],
            value=DEFAULT_GRANULARITY,
            multi=True,
            clearable=False
        ),
        html.Div([
            html.Button("Tout sélectionner", id="select-all-granularity", n_clicks=0),
            html.Button("Tout désélectionner", id="deselect-all-granularity", n_clicks=0),
            html.Button("Réinitialiser", id="reset-granularity", n_clicks=0),
        ], style={"margin-top": "10px", "display": "flex", "gap": "10px"})
    ], style={"width": "500px", "margin-bottom": "30px"}),

    # Sélecteur multi-périodes + boutons
    html.Div([
        html.Label("Sélectionnez une ou plusieurs périodes :"),
        dcc.Dropdown(
            id="periode-selector",
            options=[{"label": p, "value": p} for p in periodes],
            value=DEFAULT_PERIOD,
            multi=True,
            clearable=False
        ),
        html.Div([
            html.Button("Tout sélectionner", id="select-all-period", n_clicks=0),
            html.Button("Tout désélectionner", id="deselect-all-period", n_clicks=0),
            html.Button("Réinitialiser", id="reset-period", n_clicks=0),
        ], style={"margin-top": "10px", "display": "flex", "gap": "10px"})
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
        html.Button("📥 Exporter en CSV", id="export-csv-btn", n_clicks=0),
        html.Button("📥 Exporter en Excel", id="export-excel-btn", n_clicks=0),
        html.Button("📥 Exporter en PDF", id="export-pdf-btn", n_clicks=0),
        dcc.Download(id="download-data")
    ], style={"margin-top": "20px", "display": "flex", "gap": "10px"}),

    # Script JS pour détecter la langue navigateur
    html.Script("""
        document.addEventListener('DOMContentLoaded', function() {
            const userLang = navigator.language || navigator.userLanguage;
            const lang = userLang.startsWith('fr') ? 'fr' : 'en';
            const langInput = document.querySelector('select[id="language-selector"]');
            if (langInput) {
                langInput.value = lang;
                langInput.dispatchEvent(new Event('change', { bubbles: true }));
            }
        });
    """)
])

# ============ Callbacks Sélecteurs ============
@app.callback(
    Output("periode-selector", "value"),
    [Input("select-all-period", "n_clicks"),
     Input("deselect-all-period", "n_clicks"),
     Input("reset-period", "n_clicks"),
     Input("periode-selector", "value")]
)
def update_period_selection(n_all, n_none, n_reset, current_value):
    ctx = dash.callback_context
    if not ctx.triggered:
        return current_value
    btn = ctx.triggered[0]["prop_id"].split(".")[0]
    if btn == "select-all-period":
        return periodes
    elif btn == "deselect-all-period":
        return DEFAULT_PERIOD
    elif btn == "reset-period":
        return DEFAULT_PERIOD
    return current_value

@app.callback(
    Output("granularity-selector", "value"),
    [Input("select-all-granularity", "n_clicks"),
     Input("deselect-all-granularity", "n_clicks"),
     Input("reset-granularity", "n_clicks"),
     Input("granularity-selector", "value")]
)
def update_granularity_selection(n_all, n_none, n_reset, current_value):
    ctx = dash.callback_context
    if not ctx.triggered:
        return current_value
    btn = ctx.triggered[0]["prop_id"].split(".")[0]
    if btn == "select-all-granularity":
        return granularites
    elif btn == "deselect-all-granularity":
        return DEFAULT_GRANULARITY
    elif btn == "reset-granularity":
        return DEFAULT_GRANULARITY
    return current_value

# ============ Callback Dashboard ============
@app.callback(
    [Output("ca-vs-pred-graph", "figure"),
     Output("data-table", "data"),
     Output("download-data", "data")],
    [Input("periode-selector", "value"),
     Input("granularity-selector", "value"),
     Input("language-selector", "value"),
     Input("export-csv-btn", "n_clicks"),
     Input("export-excel-btn", "n_clicks"),
     Input("export-pdf-btn", "n_clicks")],
    prevent_initial_call=False
)
def update_dashboard(selected_periods, selected_granularities, lang, n_csv, n_excel, n_pdf):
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

    # Traduction des colonnes et granularité
    df_display = df_filtered.copy()
    if "granularity" in df_display.columns:
        df_display["granularity"] = df_display["granularity"].replace(gran_map)
    df_display = df_display.rename(columns=col_map)

    # Graphique traduit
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

    # Nom de fichier personnalisé
    today_str = datetime.today().strftime("%Y%m%d")
    filename_base = f"dashboard_export_{lang}_{today_str}"

    # Export
    ctx = dash.callback_context
    if ctx.triggered:
        btn = ctx.triggered[0]["prop_id"].split(".")[0]
        if btn == "export-csv-btn":
            return fig, df_display.to_dict("records"), dcc.send_data_frame(
                df_display.to_csv, f"{filename_base}.csv", index=False
            )
        elif btn == "export-excel-btn":
            return fig, df_display.to_dict("records"), dcc.send_data_frame(
                df_display.to_excel, f"{filename_base}.xlsx", index=False
            )
        elif btn == "export-pdf-btn":
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4)
            elements = []

            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                "TitleStyle",
                parent=styles["Title"],
                fontSize=18,
                textColor=colors.HexColor("#003366"),
                alignment=1
            )
            subtitle_style = ParagraphStyle(
                "SubtitleStyle",
                parent=styles["Normal"],
                fontSize=12,
                textColor=colors.grey,
                alignment=1
            )

            elements.append(Paragraph(T["title"], title_style))
            elements.append(Paragraph(f"{T['subtitle']}: {datetime.today().strftime('%d/%m/%Y')}", subtitle_style))
            elements.append(Spacer(1, 20))

            # Graphique
            img_bytes = pio.to_image(fig, format="png", width=700, height=400)
            img_buffer = io.BytesIO(img_bytes)
            elements.append(RLImage(img_buffer, width=450, height=250))
            elements.append(Spacer(1, 20))

            # Tableau traduit
            if not df_display.empty:
                data = [list(df_display.columns)] + df_display.astype(str).values.tolist()
                table = Table(data, repeatRows=1)
                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#003366")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.black),
                ]))
                for i in range(1, len(data)):
                    if i % 2 == 0:
                        table.setStyle(TableStyle([("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F2F2F2"))]))
                elements.append(table)

            doc.build(elements)
            buffer.seek(0)
            return fig, df_display.to_dict("records"), dcc.send_bytes(buffer.getvalue, f"{filename_base}.pdf")

    return fig, df_display.to_dict("records"), None


if __name__ == "__main__":
    app.run(debug=True)
