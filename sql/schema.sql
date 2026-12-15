-- Coffee Sales Analysis: dedicated schema, no destructive DDL.
CREATE SCHEMA IF NOT EXISTS coffee_sales;

CREATE TABLE IF NOT EXISTS coffee_sales.stores (
    store_id INTEGER PRIMARY KEY CHECK (store_id > 0),
    store_location TEXT NOT NULL CHECK (btrim(store_location) <> '')
);

CREATE TABLE IF NOT EXISTS coffee_sales.products (
    product_id INTEGER PRIMARY KEY CHECK (product_id > 0),
    product_category TEXT NOT NULL CHECK (btrim(product_category) <> ''),
    product_type TEXT NOT NULL CHECK (btrim(product_type) <> ''),
    product_detail TEXT NOT NULL CHECK (btrim(product_detail) <> '')
);

CREATE TABLE IF NOT EXISTS coffee_sales.transactions (
    transaction_id INTEGER PRIMARY KEY CHECK (transaction_id > 0),
    transaction_date DATE NOT NULL,
    transaction_time TIME(0) NOT NULL CHECK (transaction_time < TIME '24:00:00'),
    transaction_qty INTEGER NOT NULL CHECK (transaction_qty > 0),
    store_id INTEGER NOT NULL REFERENCES coffee_sales.stores(store_id),
    product_id INTEGER NOT NULL REFERENCES coffee_sales.products(product_id),
    unit_price NUMERIC(12,2) NOT NULL CHECK (unit_price > 0)
);

CREATE INDEX IF NOT EXISTS coffee_transactions_date_idx
    ON coffee_sales.transactions(transaction_date);
CREATE INDEX IF NOT EXISTS coffee_transactions_store_idx
    ON coffee_sales.transactions(store_id);
CREATE INDEX IF NOT EXISTS coffee_transactions_product_idx
    ON coffee_sales.transactions(product_id);

CREATE OR REPLACE VIEW coffee_sales.v_sales AS
SELECT t.transaction_id, t.transaction_date, t.transaction_time,
       t.transaction_qty, t.store_id, s.store_location, t.product_id,
       t.unit_price, p.product_category, p.product_type, p.product_detail,
       t.transaction_qty * t.unit_price AS revenue
FROM coffee_sales.transactions t
JOIN coffee_sales.stores s USING (store_id)
JOIN coffee_sales.products p USING (product_id);
