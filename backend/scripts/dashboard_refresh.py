VIEWS_SQL = [
    # ============================================================
    # 1️⃣ Vue : dashboard_sales_summary
    # ------------------------------------------------------------
    # Résumé quotidien des ventes par produit.
    # Utilisée pour visualiser l’évolution des ventes réelles.
    # ============================================================
    (
        "dashboard_sales_summary",
        """
        CREATE OR REPLACE VIEW dashboard_sales_summary AS
        SELECT 
            DATE(s.sale_date) AS day,
            mi.name AS menu_item_name,
            mi.category AS menu_item_category,
            SUM(s.qty) AS total_qty,
            ROUND(SUM(s.qty * s.price), 2) AS revenue
        FROM sales s
        JOIN menu_items mi ON s.menu_item_id = mi.id
        GROUP BY DATE(s.sale_date), mi.name, mi.category
        ORDER BY day DESC;
        """
    ),

    # ============================================================
    # 2️⃣ Vue : dashboard_forecast_vs_actual
    # ------------------------------------------------------------
    # Compare les ventes prédites et réelles, calcule le delta
    # et permet de suivre la précision des prévisions.
    # ============================================================
    (
        "dashboard_forecast_vs_actual",
        """
        CREATE OR REPLACE VIEW dashboard_forecast_vs_actual AS
        SELECT 
            f.forecast_date AS day,
            mi.name AS menu_item_name,
            mi.category AS menu_item_category,
            f.predicted_sales AS predicted_sales,
            COALESCE(SUM(s.qty), 0) AS actual_sales,
            ROUND(f.predicted_sales - COALESCE(SUM(s.qty), 0), 2) AS delta
        FROM forecast_details f
        LEFT JOIN sales s 
            ON f.menu_item_id = s.menu_item_id 
           AND DATE(f.forecast_date) = DATE(s.sale_date)
        LEFT JOIN menu_items mi ON f.menu_item_id = mi.id
        GROUP BY f.forecast_date, mi.name, mi.category, f.predicted_sales
        ORDER BY f.forecast_date DESC, mi.name ASC;
        """
    ),
]
