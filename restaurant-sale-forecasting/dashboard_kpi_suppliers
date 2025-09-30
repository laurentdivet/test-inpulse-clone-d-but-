CREATE OR REPLACE VIEW dashboard_kpi_suppliers AS
SELECT 
    d.period,
    d.granularity,
    s.name AS supplier_name,

    -- Ventes réelles
    SUM(d.real_quantity) AS real_quantity,
    SUM(d.real_revenue) AS real_revenue,

    -- Prévisions
    SUM(d.predicted_quantity) AS predicted_quantity,
    SUM(d.predicted_revenue) AS predicted_revenue,

    -- Food cost consolidé par fournisseur
    SUM(d.food_cost) AS food_cost,

    -- Marge brute consolidée
    SUM(d.gross_margin) AS gross_margin,

    -- Écarts absolus
    (SUM(d.real_quantity) - SUM(d.predicted_quantity)) AS quantity_gap,
    (SUM(d.real_revenue) - SUM(d.predicted_revenue)) AS revenue_gap,

    -- Écarts en %
    CASE WHEN SUM(d.predicted_quantity) > 0
         THEN ROUND((SUM(d.real_quantity) - SUM(d.predicted_quantity)) / SUM(d.predicted_quantity) * 100, 2)
         ELSE NULL END AS quantity_gap_pct,

    CASE WHEN SUM(d.predicted_revenue) > 0
         THEN ROUND((SUM(d.real_revenue) - SUM(d.predicted_revenue)) / SUM(d.predicted_revenue) * 100, 2)
         ELSE NULL END AS revenue_gap_pct,

    -- Taux de marge brute (%)
    CASE WHEN SUM(d.real_revenue) > 0
         THEN ROUND(SUM(d.gross_margin) / SUM(d.real_revenue) * 100, 2)
         ELSE NULL END AS gross_margin_rate

FROM dashboard_all d
JOIN recipes r
      ON d.menu_item = r.menu_item
JOIN ingredients i
      ON r.ingredient_id = i.id
JOIN suppliers s
      ON i.supplier_id = s.id
GROUP BY d.period, d.granularity, s.name;
