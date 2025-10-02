CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade  -> f641017caab7

INSERT INTO alembic_version (version_num) VALUES ('f641017caab7');

-- Running upgrade f641017caab7 -> 6f5de89a38d3

DROP TABLE recipes;

DROP TABLE sales;

DROP TABLE inventory;

DROP TABLE orders;

DROP TABLE purchases;

DROP INDEX name ON ingredients;

DROP TABLE ingredients;

DROP INDEX email ON customers;

DROP TABLE customers;

DROP INDEX name ON menu_items;

DROP TABLE menu_items;

DROP TABLE order_items;

DROP TABLE supplier_items;

DROP INDEX ean ON inventory_items;

DROP TABLE inventory_items;

DROP TABLE supplier_orders;

DROP INDEX name ON suppliers;

DROP TABLE suppliers;

DROP TABLE forecast_sales;

UPDATE alembic_version SET version_num='6f5de89a38d3' WHERE alembic_version.version_num = 'f641017caab7';

