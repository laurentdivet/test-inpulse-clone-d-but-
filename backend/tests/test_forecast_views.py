from sqlalchemy import text

def test_dashboard_views_accessible(db_session):
    views = [
        "dashboard_global",
        "dashboard_products_top5",
        "dashboard_suppliers_top5",
        "dashboard_totals",
        "dashboard_forecast_trend",
    ]

    for view in views:
        result = db_session.execute(text(f"SELECT COUNT(*) FROM {view}")).scalar()
        assert result >= 0, f"La vue {view} devrait exister et retourner un résultat."
