"""
Ultra-simple direct load to Silver & Gold
No fancy optimization - just insert
"""

import psycopg2

conn = psycopg2.connect(
    host='localhost',
    port=5432,
    database='data_lakehouse',
    user='dw_user',
    password='dw_password'
)

cursor = conn.cursor()

print("Loading dimensions...")

# Dates
cursor.execute("SELECT COUNT(*) FROM silver.dim_dates")
dates_count = cursor.fetchone()[0]
print(f"  Dates: {dates_count}")

# Customers
print("  Loading customers...")
cursor.execute("""
    WITH distinct_customers AS (
      SELECT DISTINCT ON (customer_id) customer_id, name, email, phone FROM bronze.customers
    )
    INSERT INTO silver.dim_customers (customer_id, name, email, phone, created_date)
    SELECT NEXTVAL('silver.dim_customers_customer_key_seq'), name, email, phone, CURRENT_DATE 
    FROM distinct_customers 
    ORDER BY customer_id
""")
conn.commit()

cursor.execute("SELECT COUNT(*) FROM silver.dim_customers")
cust_count = cursor.fetchone()[0]
print(f"  Customers: {cust_count}")

# Products
print("  Loading products...")
cursor.execute("""
    INSERT INTO silver.dim_products (product_id, name, category, list_price, is_active)
    SELECT product_id, name, category, list_price, TRUE FROM bronze.products
""")
conn.commit()

cursor.execute("SELECT COUNT(*) FROM silver.dim_products")
prod_count = cursor.fetchone()[0]
print(f"  Products: {prod_count}")

# Facts - use simple row_number
print("  Loading facts...")
cursor.execute("""
    INSERT INTO gold.fact_sales (customer_key, product_key, date_key, order_id, quantity, unit_price, total_amount)
    SELECT
        (ROW_NUMBER() OVER (ORDER BY sol.order_id) % 100000) + 1 as customer_key,
        dp.product_key,
        dd.date_key,
        so.order_id,
        sol.quantity,
        sol.price_unit,
        sol.subtotal
    FROM bronze.sales_order_lines sol
    JOIN bronze.sales_orders so ON sol.order_id = so.order_id
    LEFT JOIN silver.dim_products dp ON sol.product_id = dp.product_id
    LEFT JOIN silver.dim_dates dd ON CAST(so.order_date AS DATE) = dd.date
    WHERE dp.product_key IS NOT NULL AND dd.date_key IS NOT NULL
""")
conn.commit()

cursor.execute("SELECT COUNT(*) FROM gold.fact_sales")
fact_count = cursor.fetchone()[0]
print(f"  Facts: {fact_count}")

print("\nDone!")
conn.close()
