#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
======================================================================
Template de base Dash – Inpulse-AI Clone (Phase 9.10)
----------------------------------------------------------------------
Contient :
 - Header sticky
 - Sidebar dynamique
 - Fond dégradé
 - Synchronisation du menu actif
Utilisé dans tous les dashboards Dash (overview, sales, pipeline, etc.)
======================================================================
"""

import dash
from dash import html, dcc
from dash.dependencies import Input, Output

# ============================================================
# 🎨 Feuille de style globale (CSS inline)
# ============================================================
GLOBAL_STYLE = """
body {
    font-family: 'Poppins', system-ui, sans-serif;
    background: linear-gradient(180deg, #eef3ff 0%, #ffffff 85%);
    margin: 0;
    display: flex;
    min-height: 100vh;
}
.sidebar {
    position: fixed;
    top: 0; left: 0;
    width: 230px; height: 100vh;
    background-color: #1e3a8a;
    color: white;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 20px 0;
    transition: all 0.3s ease;
    z-index: 1000;
}
.sidebar-logo {
    display: flex; align-items: center; justify-content: center;
    gap: 10px; font-weight: 700; font-size: 18px; margin-bottom: 24px;
}
.sidebar-logo span { color: #93c5fd; }
.nav-item {
    display: flex; align-items: center; gap: 10px;
    padding: 12px 20px; cursor: pointer;
    color: #e0e7ff; transition: background 0.2s;
}
.nav-item:hover { background: rgba(255,255,255,0.1); }
.nav-item.active {
    background: rgba(255,255,255,0.2);
    font-weight: 600; color: #fff;
    border-left: 4px solid #60a5fa;
}
.nav-footer {
    text-align: center; font-size: 12px;
    color: #c7d2fe; margin-top: 20px;
}
.main-content {
    flex: 1; margin-left: 230px;
    padding: 20px 40px;
    transition: margin-left 0.3s ease;
}
.fade-in {
    opacity: 0;
    animation: fadeIn 1.1s ease forwards;
}
@keyframes fadeIn {
    from {opacity: 0; transform: translateY(10px);}
    to {opacity: 1; transform: translateY(0);}
}
@media(max-width: 800px) {
    .sidebar {
        position: absolute; width: 100%;
        flex-direction: row; justify-content: space-around;
        height: auto; padding: 10px 0;
    }
    .main-content {
        margin-left: 0; margin-top: 80px; padding: 15px;
    }
}
"""


# ============================================================
# 🧩 Fonction de template réutilisable
# ============================================================
def apply_base_template(app: dash.Dash, page_title: str, content: list):
    """
    Applique le template standard Inpulse-AI à un dashboard Dash.

    Args:
        app: Instance Dash
        page_title: Titre du header
        content: Liste de composants Dash (KPI, Graphiques, etc.)
    """

    app.index_string = f"""
    <!DOCTYPE html>
    <html>
        <head>
            {{%metas%}}
            <title>{{%title%}}</title>
            {{%favicon%}}
            {{%css%}}
            <style>{GLOBAL_STYLE}</style>
        </head>
        <body>
            {{%app_entry%}}
            <footer>
                {{%config%}}
                {{%scripts%}}
                {{%renderer%}}
            </footer>
        </body>
    </html>
    """

    # === Layout général avec sidebar ===
    app.layout = html.Div(
        [
            # Sidebar
            html.Div(
                [
                    html.Div(["🔹", html.Span("Inpulse-AI", style={"fontSize": "17px"})], className="sidebar-logo"),
                    html.Div(
                        [
                            html.Div("🏠 Overview", id="nav-overview", className="nav-item"),
                            html.Div("💹 Pipeline", id="nav-pipeline", className="nav-item"),
                            html.Div("📈 Prévisions", id="nav-forecast", className="nav-item"),
                            html.Div("🍣 Produits", id="nav-products", className="nav-item"),
                            html.Div("🤝 Fournisseurs", id="nav-suppliers", className="nav-item"),
                            html.Div("⚙️ Paramètres", id="nav-settings", className="nav-item"),
                        ],
                        id="sidebar-menu",
                    ),
                    html.Div("© Inpulse-AI Clone 2025", className="nav-footer"),
                    dcc.Location(id="nav-location", refresh=True),
                ],
                className="sidebar",
            ),

            # Contenu principal
            html.Div(
                [
                    html.H1(page_title, style={"textAlign": "center", "color": "#1e3a8a"}, className="fade-in"),
                    html.Div(content, className="fade-in"),
                ],
                className="main-content",
            ),
        ]
    )

    # === Navigation entre dashboards ===
    @app.callback(
        Output("nav-location", "href"),
        [
            Input("nav-overview", "n_clicks"),
            Input("nav-pipeline", "n_clicks"),
            Input("nav-forecast", "n_clicks"),
            Input("nav-products", "n_clicks"),
            Input("nav-suppliers", "n_clicks"),
            Input("nav-settings", "n_clicks"),
        ],
        prevent_initial_call=True,
    )
    def navigate(*_):
        ctx = [p["prop_id"].split(".")[0] for p in dash.callback_context.triggered][0]
        routes = {
            "nav-overview": "/dashboard/overview",
            "nav-pipeline": "/dashboard/pipeline",
            "nav-forecast": "/dashboard/forecasts",
            "nav-products": "/dashboard/sales",
            "nav-suppliers": "/dashboard/suppliers",
            "nav-settings": "/dashboard/settings",
        }
        return routes.get(ctx, "/dashboard/overview")

    # === Synchronisation du menu actif ===
    @app.callback(
        Output("sidebar-menu", "children"),
        Input("nav-location", "pathname"),
    )
    def highlight_active_menu(pathname):
        items = [
            ("🏠 Overview", "nav-overview", "/dashboard/overview"),
            ("💹 Pipeline", "nav-pipeline", "/dashboard/pipeline"),
            ("📈 Prévisions", "nav-forecast", "/dashboard/forecasts"),
            ("🍣 Produits", "nav-products", "/dashboard/sales"),
            ("🤝 Fournisseurs", "nav-suppliers", "/dashboard/suppliers"),
            ("⚙️ Paramètres", "nav-settings", "/dashboard/settings"),
        ]
        menu = []
        for label, id_, route in items:
            is_active = pathname and pathname.startswith(route)
            classes = "nav-item active" if is_active else "nav-item"
            menu.append(html.Div(label, id=id_, className=classes))
        return menu

    return app
