#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🎨 Template Inpulse-AI Clone – Phase 9.15.6-UI Fidelity
------------------------------------------------------------
Structure :
 • Sidebar fixe avec logo, icônes, hover & lien actif
 • Header compact avec titre et sous-titre
 • Conteneur central clair et aéré
 • Compatible avec sidebar_responsive.js
------------------------------------------------------------
Utilisation :
    from backend.dashboards.utils.template import apply_base_template
    app.layout = apply_base_template(content, title="📊 Overview")
============================================================
"""

from dash import html, dcc

# ============================================================
# 🎨 Styles globaux
# ============================================================
STYLE_SIDEBAR = {
    "position": "fixed",
    "top": 0,
    "left": 0,
    "bottom": 0,
    "width": "260px",
    "background": "linear-gradient(180deg,#1e3a8a 0%,#1e40af 50%,#2563eb 100%)",
    "color": "white",
    "padding": "28px 18px",
    "display": "flex",
    "flexDirection": "column",
    "justifyContent": "space-between",
    "zIndex": 1000,
    "boxShadow": "2px 0 8px rgba(0,0,0,0.25)",
    "fontFamily": "Inter, sans-serif",
}

STYLE_LINK = {
    "display": "flex",
    "alignItems": "center",
    "gap": "10px",
    "padding": "10px 14px",
    "borderRadius": "8px",
    "color": "rgba(255,255,255,0.85)",
    "textDecoration": "none",
    "fontSize": "15px",
    "fontWeight": "500",
    "transition": "all 0.2s ease-in-out",
}

STYLE_ACTIVE = {
    "backgroundColor": "rgba(255,255,255,0.25)",
    "color": "#fff",
    "fontWeight": "600",
    "borderLeft": "4px solid #fff",
    "paddingLeft": "10px",
}


# ============================================================
# 🧩 Fonction principale
# ============================================================
def apply_base_template(content, title: str = "Dashboard", subtitle: str | None = None):
    """Enveloppe un contenu Dash avec le layout complet Inpulse-style."""
    return html.Div(
        [
            # ===== Sidebar =====
            html.Div(
                [
                    html.Div(
                        [
                            html.H2(
                                "Délice'Go",
                                style={
                                    "fontWeight": "800",
                                    "fontSize": "20px",
                                    "marginBottom": "28px",
                                    "color": "white",
                                    "letterSpacing": "0.3px",
                                    "textAlign": "left",
                                },
                            ),
                            html.Hr(
                                style={
                                    "borderColor": "rgba(255,255,255,0.15)",
                                    "marginBottom": "20px",
                                }
                            ),
                            html.Div(
                                [
                                    _nav_link("📊", "Overview", "/dashboard/overview/"),
                                    _nav_link("💰", "Ventes", "/dashboard/sales/"),
                                    _nav_link("⚙️", "Pipeline", "/dashboard/pipeline/"),
                                    _nav_link("🧠", "Monitoring", "/dashboard/monitoring/"),
                                ],
                                style={
                                    "display": "flex",
                                    "flexDirection": "column",
                                    "gap": "8px",
                                },
                            ),
                        ]
                    ),
                    html.Div(
                        [
                            html.Small(
                                "v9.15.6-UI Fidelity",
                                className="sidebar-version",
                                style={
                                    "fontSize": "12px",
                                    "opacity": 0.6,
                                    "marginTop": "auto",
                                    "textAlign": "left",
                                },
                            )
                        ]
                    ),
                ],
                style=STYLE_SIDEBAR,
            ),

            # ===== Contenu principal =====
            html.Div(
                [
                    html.Div(
                        [
                        html.H1(
                            title,
                            style={
                                "fontSize": "24px",
                                "marginBottom": "2px",
                                "color": "#111827",
                                "fontWeight": "700",
                            },
                        ),
                        html.P(
                            subtitle or "Visualisation des performances globales",
                            style={
                                "color": "#6b7280",
                                "marginTop": 0,
                                "fontSize": "14px",
                            },
                        ),
                        ],
                        style={
                            "borderBottom": "1px solid #e5e7eb",
                            "marginBottom": "22px",
                            "paddingBottom": "10px",
                        },
                    ),
                    html.Div(content, className="dashboard-content"),
                ],
                style={
                    "marginLeft": "260px",
                    "padding": "28px 48px",
                    "backgroundColor": "#f3f4f6",
                    "minHeight": "100vh",
                    "fontFamily": "Inter, sans-serif",
                    "transition": "margin-left 0.3s ease",
                },
            ),
        ]
    )


# ============================================================
# 🧠 Composant interne : lien de navigation
# ============================================================
def _nav_link(icon: str, label: str, href: str):
    """Crée un lien de navigation stylé avec icône."""
    return dcc.Link(
        html.Span(
            [
                html.Span(icon, style={"fontSize": "17px"}),
                html.Span(label),
            ],
            style={"display": "flex", "alignItems": "center", "gap": "10px"},
        ),
        href=href,
        className="nav-link",
        style=STYLE_LINK,
    )
