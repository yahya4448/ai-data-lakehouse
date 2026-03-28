#!/usr/bin/env python
"""
Initialize Bronze tables directly
"""

import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime

# Connect as odoo user (has creation privileges)
conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="data_lakehouse",
    user="odoo",
    password="odoo"
)

cursor = conn.cursor()

print("\n" + "="*60)
print("🗂️  CREATING BRONZE TABLES")
print("="*60 + "\n")

# Create bronze.customers
try:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bronze.customers (
            customer_id VARCHAR(16) PRIMARY KEY,
            name VARCHAR(255),
            email VARCHAR(255),
            phone VARCHAR(20),
            age INTEGER,
            gender VARCHAR(10),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("✓ Created: bronze.customers")
except Exception as e:
    print(f"✗ Error creating bronze.customers: {e}")

# Create bronze.products
try:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bronze.products (
            product_id INTEGER PRIMARY KEY,
            name VARCHAR(255),
            category VARCHAR(100),
            list_price DECIMAL(10, 2),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    print("✓ Created: bronze.products")
except Exception as e:
    print(f"✗ Error creating bronze.products: {e}")

# Create bronze.sales_orders
try:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bronze.sales_orders (
            order_id INTEGER PRIMARY KEY,
            customer_id VARCHAR(16),
            order_date DATE,
            total_amount DECIMAL(10, 2),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES bronze.customers(customer_id)
        )
    """)
    print("✓ Created: bronze.sales_orders")
except Exception as e:
    print(f"✗ Error creating bronze.sales_orders: {e}")

# Create bronze.sales_order_lines
try:
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bronze.sales_order_lines (
            line_id SERIAL PRIMARY KEY,
            order_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            price_unit DECIMAL(10, 2),
            subtotal DECIMAL(10, 2),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (order_id) REFERENCES bronze.sales_orders(order_id),
            FOREIGN KEY (product_id) REFERENCES bronze.products(product_id)
        )
    """)
    print("✓ Created: bronze.sales_order_lines")
except Exception as e:
    print(f"✗ Error creating bronze.sales_order_lines: {e}")

conn.commit()
cursor.close()
conn.close()

print("\n" + "="*60)
print("✅ BRONZE TABLES CREATED SUCCESSFULLY")
print("="*60 + "\n")
