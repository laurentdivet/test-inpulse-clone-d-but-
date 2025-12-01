DROP VIEW IF EXISTS dashboard_global;
DROP VIEW IF EXISTS dashboard_products_top5;
DROP VIEW IF EXISTS dashboard_suppliers_top5;
DROP VIEW IF EXISTS dashboard_totals;
DROP VIEW IF EXISTS dashboard_forecast_trend;
with engine.begin() as conn:
    for statement in sql_script.split(";"):
        if statement.strip():
            conn.exec_driver_sql(statement)
