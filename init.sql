CREATE EXTENSION IF NOT EXISTS vector;

CREATE SCHEMA IF NOT EXISTS retail;

CREATE TABLE IF NOT EXISTS retail.customers (
    customer_id INT PRIMARY KEY,
    name VARCHAR(100),
    tier VARCHAR(20),
    city VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS retail.orders (
    order_id INT PRIMARY KEY,
    customer_id INT REFERENCES retail.customers(customer_id),
    amount DECIMAL(10,2),
    status VARCHAR(20),
    created_at DATE
);

CREATE TABLE IF NOT EXISTS retail.products (
    product_id INT PRIMARY KEY,
    name VARCHAR(100),
    category VARCHAR(100),
    price DECIMAL(10,2)
);

CREATE TABLE IF NOT EXISTS retail.order_items (
    order_id INT REFERENCES retail.orders(order_id),
    product_id INT REFERENCES retail.products(product_id),
    quantity INT,
    PRIMARY KEY (order_id, product_id)
);

CREATE TABLE IF NOT EXISTS retail.payments (
    payment_id INT PRIMARY KEY,
    order_id INT REFERENCES retail.orders(order_id),
    amount DECIMAL(10,2),
    status VARCHAR(20)
);

INSERT INTO retail.customers VALUES
(1, 'Aman', 'Premium', 'Delhi'),
(2, 'Rahul', 'Standard', 'Mumbai'),
(3, 'Karan', 'Premium', 'Kanpur'),
(4, 'Mira', 'Standard', 'Delhi'),
(5, 'Isha', 'Premium', 'Pune')
ON CONFLICT DO NOTHING;

INSERT INTO retail.orders VALUES
(101, 1, 1200, 'completed', '2026-07-01'),
(102, 2, 700, 'completed', '2026-08-01'),
(103, 3, 3000, 'completed', '2026-08-20'),
(104, 1, 800, 'completed', '2026-09-30'),
(105, 3, 9000, 'cancelled', '2026-09-01'),
(106, 3, 400, 'completed', '2026-10-01'),
(107, 4, 500, 'completed', '2026-12-01'),
(108, 5, 600, 'completed', '2026-06-30'),
(109, 2, 100, 'pending', '2026-12-10'),
(110, 5, 800, 'completed', '2026-12-15')
ON CONFLICT DO NOTHING;

INSERT INTO retail.products VALUES
(1, 'Notebook', 'Stationery', 100),
(2, 'Desk Lamp', 'Home', 600),
(3, 'Backpack', 'Accessories', 800),
(4, 'Keyboard', 'Electronics', 3000),
(5, 'Mouse', 'Electronics', 500)
ON CONFLICT DO NOTHING;

INSERT INTO retail.order_items VALUES
(101, 2, 2),
(102, 1, 7),
(103, 4, 1),
(104, 3, 1),
(105, 4, 3),
(106, 1, 4),
(107, 5, 1),
(108, 2, 1),
(109, 1, 1),
(110, 3, 1)
ON CONFLICT DO NOTHING;

INSERT INTO retail.payments VALUES
(1, 101, 1200, 'paid'),
(2, 102, 700, 'paid'),
(3, 103, 3000, 'paid'),
(4, 104, 800, 'paid'),
(5, 105, 9000, 'refunded'),
(6, 106, 400, 'paid'),
(7, 107, 500, 'paid'),
(8, 108, 600, 'paid'),
(9, 109, 100, 'pending'),
(10, 110, 800, 'paid')
ON CONFLICT DO NOTHING;


GRANT USAGE ON SCHEMA retail TO ledger_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA retail TO ledger_reader;
ALTER ROLE ledger_reader SET default_transaction_read_only = on;
