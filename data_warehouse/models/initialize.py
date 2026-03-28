"""
Initialize Data Warehouse Schema
Creates Bronze, Silver, and Gold layers
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dw_connection import DataWarehouseConnection


class DataWarehouseInitializer:
    def __init__(self):
        self.dw = DataWarehouseConnection()

    def initialize(self):
        """Create all schemas and tables"""
        self.create_schemas()
        self.create_bronze_tables()
        self.create_silver_tables()
        self.create_gold_tables()
        self.create_audit_tables()

    def create_schemas(self):
        """Create schema layers"""
        schemas = ["bronze", "silver", "gold", "audit"]
        with self.dw.get_cursor(commit=True) as cursor:
            for schema in schemas:
                cursor.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
                print(f"✓ Schema created: {schema}")

    def create_bronze_tables(self):
        """Bronze: Raw replica of Odoo tables"""
        bronze_tables = {
            "bronze.customers": """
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
            """,
            "bronze.products": """
                CREATE TABLE IF NOT EXISTS bronze.products (
                    product_id INTEGER PRIMARY KEY,
                    name VARCHAR(255),
                    category VARCHAR(100),
                    list_price DECIMAL(10, 2),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """,
            "bronze.sales_orders": """
                CREATE TABLE IF NOT EXISTS bronze.sales_orders (
                    order_id INTEGER PRIMARY KEY,
                    customer_id VARCHAR(16),
                    order_date DATE,
                    total_amount DECIMAL(10, 2),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (customer_id) REFERENCES bronze.customers(customer_id)
                )
            """,
            "bronze.sales_order_lines": """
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
            """,
        }

        with self.dw.get_cursor(commit=True) as cursor:
            for table_name, create_sql in bronze_tables.items():
                cursor.execute(create_sql)
                print(f"✓ Bronze table created: {table_name}")

    def create_silver_tables(self):
        """Silver: Cleaned and deduplicated data"""
        silver_tables = {
            "silver.dim_customers": """
                CREATE TABLE IF NOT EXISTS silver.dim_customers (
                    customer_key SERIAL PRIMARY KEY,
                    customer_id INTEGER UNIQUE,
                    name VARCHAR(255),
                    email VARCHAR(255),
                    phone VARCHAR(20),
                    total_purchases INTEGER DEFAULT 0,
                    total_spent DECIMAL(10, 2) DEFAULT 0,
                    created_date DATE,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """,
            "silver.dim_products": """
                CREATE TABLE IF NOT EXISTS silver.dim_products (
                    product_key SERIAL PRIMARY KEY,
                    product_id INTEGER UNIQUE,
                    name VARCHAR(255),
                    category VARCHAR(100),
                    list_price DECIMAL(10, 2),
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """,
            "silver.dim_dates": """
                CREATE TABLE IF NOT EXISTS silver.dim_dates (
                    date_key INTEGER PRIMARY KEY,
                    date DATE UNIQUE,
                    year INTEGER,
                    month INTEGER,
                    day INTEGER,
                    quarter INTEGER,
                    week_of_year INTEGER,
                    day_of_week INTEGER,
                    month_name VARCHAR(20),
                    quarter_name VARCHAR(10)
                )
            """,
        }

        with self.dw.get_cursor(commit=True) as cursor:
            for table_name, create_sql in silver_tables.items():
                cursor.execute(create_sql)
                print(f"✓ Silver table created: {table_name}")

    def create_gold_tables(self):
        """Gold: Star schema optimized for analytics"""
        gold_tables = {
            "gold.fact_sales": """
                CREATE TABLE IF NOT EXISTS gold.fact_sales (
                    sales_key SERIAL PRIMARY KEY,
                    customer_key INTEGER NOT NULL,
                    product_key INTEGER NOT NULL,
                    date_key INTEGER NOT NULL,
                    order_id INTEGER,
                    quantity INTEGER,
                    unit_price DECIMAL(10, 2),
                    total_amount DECIMAL(10, 2),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (customer_key) REFERENCES silver.dim_customers(customer_key),
                    FOREIGN KEY (product_key) REFERENCES silver.dim_products(product_key),
                    FOREIGN KEY (date_key) REFERENCES silver.dim_dates(date_key)
                )
            """,
        }

        with self.dw.get_cursor(commit=True) as cursor:
            for table_name, create_sql in gold_tables.items():
                cursor.execute(create_sql)
                print(f"✓ Gold table created: {table_name}")

    def create_audit_tables(self):
        """Audit: Track data pipeline executions"""
        audit_tables = {
            "audit.pipeline_runs": """
                CREATE TABLE IF NOT EXISTS audit.pipeline_runs (
                    run_id SERIAL PRIMARY KEY,
                    pipeline_name VARCHAR(100),
                    status VARCHAR(20),
                    start_time TIMESTAMP,
                    end_time TIMESTAMP,
                    rows_processed INTEGER,
                    rows_failed INTEGER,
                    error_message TEXT
                )
            """,
        }

        with self.dw.get_cursor(commit=True) as cursor:
            for table_name, create_sql in audit_tables.items():
                cursor.execute(create_sql)
                print(f"✓ Audit table created: {table_name}")


def main():
    print("\n🏗️  Initializing Data Warehouse...\n")
    initializer = DataWarehouseInitializer()
    initializer.initialize()
    print("\n✅ Data Warehouse initialized successfully!\n")


if __name__ == "__main__":
    main()
