CREATE OR REPLACE VIEW dashboard_kpi_global AS
SELECT
    DATE(sf.order_date) AS period,
    'daily' AS granularity,
    SUM(sf.quantity) AS real_quantity,
    SUM(sf.total) AS real_revenue,
    COALESCE(SUM(pf.predicted_quantity), 0) AS predicted_quantity,
    COALESCE(SUM(pf.predicted_total), 0) AS predicted_revenue,
    SUM(r.quantity_per_unit * i.unit_price * sf.quantity) AS food_cost,
    (SUM(sf.total) - SUM(r.quantity_per_unit * i.unit_price * sf.quantity)) AS gross_margin
FROM sales_fact sf
LEFT JOIN predictions_fact pf
       ON sf.menu_item = pf.menu_item
      AND DATE(sf.order_date) = pf.date
LEFT JOIN recipes r
       ON sf.menu_item = r.menu_item
LEFT JOIN ingredients i
       ON r.ingredient_id = i.id
GROUP BY DATE(sf.order_date)

UNION ALL

SELECT
    STR_TO_DATE(CONCAT(YEARWEEK(sf.order_date, 1), ' Monday'), '%X%V %W') AS period,
    'weekly' AS granularity,
    SUM(sf.quantity),
    SUM(sf.total),
    COALESCE(SUM(pf.predicted_quantity), 0),
    COALESCE(SUM(pf.predicted_total), 0),
    SUM(r.quantity_per_unit * i.unit_price * sf.quantity),
    (SUM(sf.total) - SUM(r.quantity_per_unit * i.unit_price * sf.quantity))
FROM sales_fact sf
LEFT JOIN predictions_fact pf
       ON sf.menu_item = pf.menu_item
      AND DATE(sf.order_date) = pf.date
LEFT JOIN recipes r
       ON sf.menu_item = r.menu_item
LEFT JOIN ingredients i
       ON r.ingredient_id = i.id
GROUP BY YEARWEEK(sf.order_date, 1)

UNION ALL

SELECT
    STR_TO_DATE(CONCAT(YEAR(sf.order_date), '-', LPAD(MONTH(sf.order_date), 2, '0'), '-01'), '%Y-%m-%d') AS period,
    'monthly' AS granularity,
    SUM(sf.quantity),
    SUM(sf.total),
    COALESCE(SUM(pf.predicted_quantity), 0),
    COALESCE(SUM(pf.predicted_total), 0),
    SUM(r.quantity_per_unit * i.unit_price * sf.quantity),
    (SUM(sf.total) - SUM(r.quantity_per_unit * i.unit_price * sf.quantity))
FROM sales_fact sf
LEFT JOIN predictions_fact pf
       ON sf.menu_item = pf.menu_item
      AND DATE(sf.order_date) = pf.date
LEFT JOIN recipes r
       ON sf.menu_item = r.menu_item
LEFT JOIN ingredients i
       ON r.ingredient_id = i.id
GROUP BY YEAR(sf.order_date), MONTH(sf.order_date)

UNION ALL

SELECT
    STR_TO_DATE(CONCAT(YEAR(sf.order_date), '-01-01'), '%Y-%m-%d') AS period,
    'yearly' AS granularity,
    SUM(sf.quantity),
    SUM(sf.total),
    COALESCE(SUM(pf.predicted_quantity), 0),
    COALESCE(SUM(pf.predicted_total), 0),
    SUM(r.quantity_per_unit * i.unit_price * sf.quantity),
    (SUM(sf.total) - SUM(r.quantity_per_unit * i.unit_price * sf.quantity))
FROM sales_fact sf
LEFT JOIN predictions_fact pf
       ON sf.menu_item = pf.menu_item
      AND DATE(sf.order_date) = pf.date
LEFT JOIN recipes r
       ON sf.menu_item = r.menu_item
LEFT JOIN ingredients i
       ON r.ingredient_id = i.id
GROUP BY YEAR(sf.order_date);
