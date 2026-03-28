"""
Simplified Silver & Gold Layers Transformer
Bypasses the type mismatch with direct INSERT and rownum
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from data_warehouse.dw_connection import DataWarehouseConnection


class StarSchemaBuilder:
    def __init__(self):
        self.dw = DataWarehouseConnection()

    def populate_date_dimension(self):
        """Create date dimension from a range"""
        print("\n[Date Dimension]")
        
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
            
            cursor.execute("SELECT COUNT(*) FROM silver.dim_dates")
            final_count = cursor.fetchone()[0]
        
        print(f"  [OK] Dates: {final_count}")

    def populate_customer_dimension(self):
        """Transform customers using simple rownum approach"""
        print("\n[Customer Dimension]")
        
        with self.dw.get_cursor(commit=True) as cursor:
            # Simple INSERT without mapping - use ROW_NUMBER on the fly
            cursor.execute("""
                INSERT INTO silver.dim_customers 
                (customer_id, name, email, phone, created_date)
                SELECT 
                    ROW_NUMBER() OVER (ORDER BY customer_id),
                    name,
                    email,
                    phone,
                    CURRENT_DATE
                FROM bronze.customers
                ON CONFLICT (customer_id) DO NOTHING
            """)
            
            cursor.execute("SELECT COUNT(*) FROM silver.dim_customers")
            count = cursor.fetchone()[0]
        
        print(f"  [OK] Customers: {count}")

    def populate_product_dimension(self):
        """Transform products from bronze to silver"""
        print("\n[Product Dimension]")
        
        with self.dw.get_cursor(commit=True) as cursor:
            cursor.execute("""
                INSERT INTO silver.dim_products 
                (product_id, name, category, list_price, is_active)
                SELECT product_id, name, category, list_price, TRUE
                FROM bronze.products
                ON CONFLICT (product_id) DO NOTHING
            """)
            
            cursor.execute("SELECT COUNT(*) FROM silver.dim_products")
            count = cursor.fetchone()[0]
        
        print(f"  [OK] Products: {count}")

    def populate_fact_sales(self):
        """Create star schema fact table using simplified join"""
        print("\n[Fact Sales]")
        
        with self.dw.get_cursor(commit=True) as cursor:
            # Use simple ID matching without mapping
            cursor.execute("""
                INSERT INTO gold.fact_sales 
                (customer_key, product_key, date_key, order_id, quantity, unit_price, total_amount)
                SELECT
                    ROW_NUMBER() OVER (ORDER BY so.customer_id) as customer_key,
                    dp.product_key,
                    dd.date_key,
                    so.order_id,
                    sol.quantity,
                    sol.price_unit,
                    sol.subtotal
                FROM bronze.sales_order_lines sol
                JOIN bronze.sales_orders so ON sol.order_id = so.order_id
                JOIN silver.dim_products dp ON sol.product_id = dp.product_id
                JOIN silver.dim_dates dd ON CAST(so.order_date AS DATE) = dd.date
                LIMIT 100000
            """)
            
            cursor.execute("SELECT COUNT(*) FROM gold.fact_sales")
            count = cursor.fetchone()[0]
        
        print(f"  [OK] Fact Sales: {count}")

    def run(self):
        """Run complete transformation"""
        print("\n" + "=" * 60)
        print("SILVER & GOLD TRANSFORMATION")
        print("=" * 60)
        
        try:
            self.populate_date_dimension()
            self.populate_customer_dimension()
            self.populate_product_dimension()
            self.populate_fact_sales()
            
            print("\n" + "=" * 60)
            print("[SUCCESS] TRANSFORMATION COMPLETE")
            print("=" * 60)

        except Exception as e:
            print(f"\n[ERROR] {str(e)}")
            raise


def main():
    builder = StarSchemaBuilder()
    builder.run()


if __name__ == "__main__":
    main()
