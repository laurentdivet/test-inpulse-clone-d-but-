VIEWS_SQL = [
    (
        "dashboard_sales_summary",
        """
        CREATE OR REPLACE VIEW dashboard_sales_summary AS
        SELECT 
            DATE(date) AS day,
            sku,
            SUM(qty) AS total_qty,
            SUM(qty * price) AS revenue
        FROM sales
        GROUP BY DATE(date), sku
        ORDER BY day DESC;
        """
    ),
    (
        "dashboard_forecast_vs_actual",
        """
        CREATE OR REPLACE VIEW dashboard_forecast_vs_actual AS
        SELECT 
            f.date,
            f.sku,
            f.predicted_sales,
            s.qty AS actual_sales,
            (f.predicted_sales - s.qty) AS delta
        FROM forecast_details f
        LEFT JOIN sales s 
        ON f.date = s.date AND f.sku = s.sku;
        """
    ),
]
