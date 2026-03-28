#!/bin/bash
# Setup Data Warehouse Database and User in PostgreSQL

echo "🚀 Setting up Data Warehouse User and Database..."

# Connect to PostgreSQL and create user + database
docker exec odoo_lakehouse_postgres psql -U odoo -d postgres << EOF
-- Create dw_user if not exists
CREATE USER dw_user WITH PASSWORD 'dw_password';

-- Create data_lakehouse database
CREATE DATABASE data_lakehouse OWNER odoo;

-- Grant privileges
GRANT CONNECT ON DATABASE data_lakehouse TO dw_user;
GRANT USAGE ON SCHEMA public TO dw_user;
GRANT ALL PRIVILEGES ON SCHEMA public TO dw_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO dw_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO dw_user;

-- Alter defaults for future objects
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO dw_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO dw_user;

EOF

echo "✅ Data Warehouse setup complete!"
echo "User: dw_user"
echo "Password: dw_password"
echo "Database: data_lakehouse"
