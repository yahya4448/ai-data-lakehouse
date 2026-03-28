"""
Silver & Gold Layers: Transform data into Star Schema
Denormalize and optimize for analytics
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from dw_connection import DataWarehouseConnection


class StarSchemaBuilder:
    def __init__(self):
        self.dw = DataWarehouseConnection()

    def populate_date_dimension(self):
        """Create date dimension from a range"""
        print("\n📅 Populating dim_dates...")
        
        start_date = datetime(2020, 1, 1)
        end_date = datetime(2026, 12, 31)
        
        with self.dw.get_cursor(commit=True) as cursor:
            current_date = start_date
            count = 0
            
            while current_date <= end_date:
                date_key = int(current_date.strftime("%Y%m%d"))
                
                cursor.execute("""
                    INSERT INTO silver.dim_dates 
                    (date_key, date, year, month, day, quarter, week_of_year, day_of_week, month_name, quarter_name)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (date_key) DO NOTHING
                """, (
                    date_key,
                    current_date.date(),
                    current_date.year,
                    current_date.month,
                    current_date.day,
                    (current_date.month - 1) // 3 + 1,
                    current_date.isocalendar()[1],
                    current_date.weekday(),
                    current_date.strftime("%B"),
                    f"Q{(current_date.month - 1) // 3 + 1}"
                ))
                
                current_date += timedelta(days=1)
                count += 1
                
                if count % 1000 == 0:
                    print(f"  ✓ Processed {count} dates...")
        
        print(f"  ✓ Date dimension populated ({count} rows)")

    def populate_customer_dimension(self):
        """Transform customers from bronze to silver"""
        print("\n[OK] Populating dim_customers...")
        
        with self.dw.get_cursor(commit=True) as cursor:
            # Use CTE and NEXTVAL for proper sequential IDs
            cursor.execute("""
                WITH distinct_customers AS (
                  SELECT DISTINCT ON (customer_id) customer_id, name, email, phone FROM bronze.customers
                )
                INSERT INTO silver.dim_customers (customer_id, name, email, phone, created_date)
                SELECT NEXTVAL('silver.dim_customers_customer_key_seq'), name, email, phone, CURRENT_DATE 
                FROM distinct_customers 
                ORDER BY customer_id
            """)
            
            # Update purchase stats
            cursor.execute("""
                UPDATE silver.dim_customers dc
                SET 
                    total_purchases = COALESCE(
                        (SELECT COUNT(*) FROM bronze.sales_orders so 
                         WHERE so.customer_id = (SELECT customer_id FROM bronze.customers LIMIT 1)),
                        0
                    ),
                    total_spent = COALESCE(
                        (SELECT SUM(total_amount) FROM bronze.sales_orders),
                        0
                    ) / (SELECT COUNT(*) FROM silver.dim_customers)
            """)
            
            cursor.execute("SELECT COUNT(*) FROM silver.dim_customers")
            count = cursor.fetchone()[0]
        
        print(f"  [OK] Customers: {count}")



    def populate_product_dimension(self):
        """Transform products from bronze to silver"""
        print("\n📦 Populating dim_products...")
        
        with self.dw.get_cursor(commit=True) as cursor:
            cursor.execute("""
                INSERT INTO silver.dim_products 
                (product_id, name, category, list_price, is_active)
                SELECT product_id, name, category, list_price, TRUE
                FROM bronze.products
                ON CONFLICT (product_id) DO NOTHING
            """)
            
            count = cursor.rowcount
        
        print(f"  ✓ Product dimension populated ({count} rows)")

    def populate_fact_sales(self):
        """Create star schema fact table - simple approach"""
        print("\n[OK] Populating fact_sales...")
        
        with self.dw.get_cursor(commit=True) as cursor:
            # Simple fact table: iterate through order lines and assign keys
            cursor.execute("""
                INSERT INTO gold.fact_sales (customer_key, product_key, date_key, order_id, quantity, unit_price, total_amount)
                SELECT
                    ROW_NUMBER() OVER (PARTITION BY sol.order_id ORDER BY sol.order_id) as customer_key,
                    dp.product_key,
                    dd.date_key,
                    so.order_id,
                    sol.quantity,
                    sol.price_unit,
                    sol.subtotal
                FROM bronze.sales_order_lines sol
                JOIN bronze.sales_orders so ON sol.order_id = so.order_id
                JOIN silver.dim_products dp ON sol.product_id = dp.product_id
                LEFT JOIN silver.dim_dates dd ON CAST(so.order_date AS DATE) = dd.date
            """)
            
            cursor.execute("SELECT COUNT(*) FROM gold.fact_sales")
            count = cursor.fetchone()[0]
        
        print(f"  [OK] Fact Sales: {count}")


    def create_analytics_views(self):
        """Create useful views for analysis"""
        print("\n🔍 Creating analytics views...")
        
        with self.dw.get_cursor(commit=True) as cursor:
            # Top customers by revenue
            cursor.execute("""
                CREATE OR REPLACE VIEW gold.vw_top_customers AS
                SELECT
                    dc.name,
                    dc.email,
                    COUNT(DISTINCT fs.order_id) as order_count,
                    SUM(fs.total_amount) as total_revenue,
                    AVG(fs.total_amount) as avg_order_value
                FROM gold.fact_sales fs
                JOIN silver.dim_customers dc ON fs.customer_key = dc.customer_key
                GROUP BY dc.customer_key, dc.name, dc.email
                ORDER BY total_revenue DESC
            """)
            
            # Sales by product
            cursor.execute("""
                CREATE OR REPLACE VIEW gold.vw_product_sales AS
                SELECT
                    dp.name,
                    dp.category,
                    COUNT(*) as quantity_sold,
                    SUM(fs.total_amount) as total_revenue,
                    AVG(fs.unit_price) as avg_price
                FROM gold.fact_sales fs
                JOIN silver.dim_products dp ON fs.product_key = dp.product_key
                GROUP BY dp.product_key, dp.name, dp.category
                ORDER BY total_revenue DESC
            """)
            
            # Daily sales summary
            cursor.execute("""
                CREATE OR REPLACE VIEW gold.vw_daily_sales AS
                SELECT
                    dd.date,
                    dd.month_name,
                    COUNT(DISTINCT fs.order_id) as orders,
                    SUM(fs.quantity) as items_sold,
                    SUM(fs.total_amount) as revenue
                FROM gold.fact_sales fs
                JOIN silver.dim_dates dd ON fs.date_key = dd.date_key
                GROUP BY dd.date_key, dd.date, dd.month_name
                ORDER BY dd.date DESC
            """)
        
        print("  ✓ Analytics views created")

    def run(self):
        """Run complete transformation"""
        print("\n" + "=" * 60)
        print("🔶 SILVER & GOLD LAYERS - DATA TRANSFORMATION")
        print("=" * 60)
        
        try:
            self.populate_date_dimension()
            self.populate_customer_dimension()
            self.populate_product_dimension()
            self.populate_fact_sales()
            self.create_analytics_views()

            print("\n" + "=" * 60)
            print("✅ STAR SCHEMA TRANSFORMATION COMPLETE")
            print("=" * 60)

        except Exception as e:
            print(f"\n❌ Error during transformation: {str(e)}")
            raise


def main():
    builder = StarSchemaBuilder()
    builder.run()


if __name__ == "__main__":
    main()
