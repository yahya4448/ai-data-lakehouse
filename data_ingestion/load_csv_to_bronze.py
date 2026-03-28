"""
CSV to Bronze Layer Loader
Loads ecommerce_sales_data.csv directly into PostgreSQL Bronze layer
"""

import csv
import sys
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from data_warehouse.dw_connection import DataWarehouseConnection


class CSVToBronzeLoader:
    def __init__(self):
        self.dw = DataWarehouseConnection()
        self.csv_path = Path(__file__).resolve().parent / "raw_data" / "ecommerce_sales_data.csv"
        self.customers = {}  # Track unique customers
        self.products = {}   # Track unique products

    def load_csv(self):
        """Load CSV data into Bronze tables"""
        print("\n" + "="*60)
        print("DATA LOADING INTO BRONZE LAYER")
        print("="*60)

        if not self.csv_path.exists():
            raise FileNotFoundError(f"CSV not found: {self.csv_path}")

        print(f"\nReading CSV: {self.csv_path}")

        # Read CSV and collect unique entities
        rows = []
        with open(self.csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(row)
                # Track customers and products
                self.customers[row['Customer ID']] = {
                    'age': row['Customer Age'],
                    'gender': row['Customer Gender']
                }
                self.products[row['Product Name']] = {
                    'category': row['Category'],
                    'price': float(row['Price'])
                }

        print(f"[OK] Read {len(rows)} orders from CSV")

        # Load data into Bronze
        customer_count = self.load_customers()
        product_count = self.load_products()
        order_count = self.load_orders(rows)

        print("\n" + "="*60)
        print("[SUCCESS] BRONZE LAYER LOADED SUCCESSFULLY")
        print("="*60)
        print(f"  Customers: {customer_count}")
        print(f"  Products: {product_count}")
        print(f"  Orders: {order_count}")
        print()

        return {
            'customers': customer_count,
            'products': product_count,
            'orders': order_count
        }

    def load_customers(self):
        """Load unique customers into bronze.customers"""
        print("\n[1/3] Loading customers...")
        
        with self.dw.get_cursor(commit=True) as cursor:
            for customer_id, data in self.customers.items():
                cursor.execute("""
                    INSERT INTO bronze.customers (customer_id, name, email, phone, age, gender, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (customer_id) DO NOTHING
                """, (
                    customer_id[:16],  # Use first 16 chars as ID (UUID truncated)
                    f"Customer_{customer_id[:8]}",
                    f"customer_{customer_id[:8]}@ecommerce.local",
                    f"+1-{abs(hash(customer_id)) % 10000000:07d}",
                    data['age'],
                    data['gender'],
                    datetime.now()
                ))

        customer_count = len(self.customers)
        print(f"  [OK] Loaded {customer_count} customers")
        return customer_count

    def load_products(self):
        """Load unique products into bronze.products"""
        print("\n[2/3] Loading products...")
        
        product_id = 1
        with self.dw.get_cursor(commit=True) as cursor:
            for product_name, data in self.products.items():
                cursor.execute("""
                    INSERT INTO bronze.products (product_id, name, category, list_price, created_at)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (product_id) DO NOTHING
                """, (
                    product_id,
                    product_name,
                    data['category'],
                    data['price'],
                    datetime.now()
                ))
                product_id += 1

        product_count = len(self.products)
        print(f"  [OK] Loaded {product_count} products")
        return product_count

    def load_orders(self, rows):
        """Load orders and order lines"""
        print("\n[3/3] Loading orders and order lines...")

        order_id_map = {}  # Map CSV Order ID to DB order ID
        db_order_id = 1
        
        with self.dw.get_cursor(commit=True) as cursor:
            for row in rows:
                order_uuid = row['Order ID']
                
                # Create order if not exists
                if order_uuid not in order_id_map:
                    customer_id = row['Customer ID'][:16]
                    order_date = datetime.strptime(row['Purchase Date'], "%d/%m/%Y").date()
                    
                    cursor.execute("""
                        INSERT INTO bronze.sales_orders (order_id, customer_id, order_date, total_amount, created_at)
                        VALUES (%s, %s, %s, %s, %s)
                        ON CONFLICT (order_id) DO NOTHING
                    """, (
                        db_order_id,
                        customer_id,
                        order_date,
                        float(row['Total Sales']),
                        datetime.now()
                    ))
                    order_id_map[order_uuid] = db_order_id
                    db_order_id += 1
                
                # Load order line
                order_db_id = order_id_map[order_uuid]
                product_name = row['Product Name']
                product_id = list(self.products.keys()).index(product_name) + 1
                
                cursor.execute("""
                    INSERT INTO bronze.sales_order_lines (order_id, product_id, quantity, price_unit, subtotal, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    order_db_id,
                    product_id,
                    int(row['Quantity']),
                    float(row['Price']),
                    float(row['Total Sales']),
                    datetime.now()
                ))

        order_count = len(order_id_map)
        print(f"  [OK] Loaded {order_count} orders with {len(rows)} order lines")
        return order_count


def main():
    try:
        loader = CSVToBronzeLoader()
        loader.load_csv()
        print("[SUCCESS] CSV loading completed successfully!")
    except Exception as e:
        print(f"\n[ERROR] Error loading CSV: {str(e)}")
        raise


if __name__ == "__main__":
    main()
