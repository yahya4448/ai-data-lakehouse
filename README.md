# 🏢 AI Data Lakehouse - E-Commerce Analytics Platform

> **Transform your business data into actionable intelligence with AI-powered analytics**

Ask questions in natural language → Get instant SQL-powered insights → Monitor KPIs in real-time

---

## 🎯 What is This?

A **complete analytics platform** combining:
- 🤖 **AI Agent** (Groq API) that converts natural language to SQL
- 📊 **Streamlit Dashboard** for interactive business intelligence  
- 🏗️ **Data Warehouse** with Medallion architecture (Bronze → Silver → Gold)
- ⭐ **Star Schema** for lightning-fast analytics queries

**Example:** User asks *"Who are my top 5 customers this month?"* → AI generates SQL → Results in <1s

---

## 🏗️ System Architecture

```
┌──────────────────────────────────────────────────────────┐
│            📊 Streamlit Dashboard                         │
│      Chat | KPIs | Analytics | Natural Language Input    │
└────────────────────┬─────────────────────────────────────┘
                     │ (Your Questions)
                     ↓
┌──────────────────────────────────────────────────────────┐
│         🤖 AI Agent (Groq + LLM)                         │
│  Converts Natural Language → SQL Queries                 │
│  Fallback: Pattern matching for predefined queries       │
└────────────────────┬─────────────────────────────────────┘
                     │ (Executes SQL)
                     ↓
┌──────────────────────────────────────────────────────────┐
│       🗄️ PostgreSQL Data Warehouse                       │
│  ┌────────────────────────────────────────────────────┐  │
│  │ 🔷 BRONZE: Raw data (CSV loaded as-is)            │  │
│  │ 🔶 SILVER: Cleaned dimensions & facts              │  │
│  │ ⭐ GOLD: Star schema (analytics-optimized)         │  │
│  └────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────┘
                     ↑
                     │ (Data Source)
                     ↓
┌──────────────────────────────────────────────────────────┐
│     💾 E-Commerce Sales Data (CSV)                       │
│   100K+ orders, customers, products indexed & loaded    │
└──────────────────────────────────────────────────────────┘
```

---

## ✨ Key Features

| Feature | Details |
|---------|---------|
| 🧠 **AI-Powered Queries** | Ask anything in natural language, Groq API translates to optimized SQL |
| 📈 **Instant Analytics** | Pre-built star schema for sub-second query performance |
| 🎯 **Interactive Dashboard** | Streamlit UI with real-time KPIs, charts, and chat interface |
| 🏗️ **Medallion Architecture** | Bronze → Silver → Gold layers for data quality & governance |
| 🐳 **Docker-Ready** | Complete infrastructure as code with Docker Compose |
| 🔒 **Production-Grade** | Error handling, logging, connection pooling, schema validation |

---

---

## 📋 Directory Structure

```
ai-data-lakehouse/
├── ai_agent/                      # 🤖 AI Agent & Dashboard
│   ├── app.py                     # Streamlit dashboard entry point
│   ├── agent_logic.py             # Groq API + SQL generation logic
│   └── prompts/                   # LLM prompt templates
├── data_warehouse/                # 🗄️ Data Warehouse
│   ├── dw_connection.py           # PostgreSQL connection pooling
│   ├── pipeline.py                # ETL orchestration
│   ├── init_dw.py                 # Initialize schema
│   └── models/                    # Data models
│       ├── bronze/                # 🔷 Raw data layer
│       ├── silver/                # 🔶 Cleaned dimensions
│       └── gold/                  # ⭐ Star schema & facts
├── data_ingestion/                # 📥 Data Loading
│   ├── load_csv_to_bronze.py      # CSV to database loader
│   └── raw_data/                  # Source CSV files
├── docker-compose.yml             # Infrastructure setup
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Streamlit | Interactive dashboard & chat UI |
| **AI/LLM** | Groq (Mixtral-8x7b) | Natural language → SQL translation |
| **Database** | PostgreSQL 15 | Data warehouse & OLAP engine |
| **ETL** | Python + Pandas | Data transformation & loading |
| **Infrastructure** | Docker Compose | Environment orchestration |
| **API Client** | psycopg2 + SQLAlchemy | Database connectivity |

---

## 📊 Data Layers (Medallion Architecture)

### 🔷 Bronze Layer (Raw Data)
- Stores CSV data as-is, no transformation
- Tracking columns: `loaded_at`, `source_file`
- Tables: `bronze.customers`, `bronze.products`, `bronze.sales_orders`

### 🔶 Silver Layer (Cleaned Data)
- Deduplication & validation applied
- Business keys and slowly-changing dimensions
- Tables: `silver.dim_customers`, `silver.dim_products`, `silver.dim_dates`

### ⭐ Gold Layer (Analytics-Ready)
- Star schema optimized for queries
- Fact table: `gold.fact_sales` (all transactions)
- Dimensions joined & indexed
- Pre-built views: `vw_top_customers`, `vw_product_performance`

---

## 💬 How the AI Agent Works

### 1. User asks a question (natural language)
```
"Who are my top 5 customers by revenue this month?"
```

### 2. AI Agent processes
```
Input: User question
  ↓
Groq API (Mixtral-8x7b LLM)
  ↓
SQL Generation: SELECT ... FROM gold.fact_sales ... ORDER BY revenue DESC LIMIT 5
  ↓
Query Execution on PostgreSQL
  ↓
Results formatted & displayed
```

### 3. Agent has two modes
- **Groq Mode (Preferred)**: Uses LLM for any question → dynamic SQL
- **Pattern Mode (Fallback)**: Pre-defined query templates if API unavailable

---

## 🚀 Getting Started

### Prerequisites
```
✅ Python 3.11+
✅ PostgreSQL 15+ OR Docker (for containerized PostgreSQL)
✅ 2GB+ RAM
✅ Groq API key (free at console.groq.com)
```

### 1. Clone & Setup

```bash
git clone <repo-url>
cd ai-data-lakehouse

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

Create `.env` file:
```env
GROQ_API_KEY=your-key-here
GROQ_MODEL=mixtral-8x7b-32768
DB_HOST=localhost
DB_PORT=5432
DB_NAME=data_lakehouse
DB_USER=dw_user
DB_PASSWORD=dw_password
```

### 3. Start Database

```bash
docker-compose up -d postgres
```

### 4. Initialize Data Warehouse

```bash
python data_warehouse/init_dw.py
python data_ingestion/load_csv_to_bronze.py
python data_warehouse/pipeline.py
```

### 5. Launch Dashboard

```bash
streamlit run ai_agent/app.py
```

Visit `http://localhost:8501`

---

## 📈 Example Queries

Try these questions in the dashboard:

```
Q: "Who are my top 10 customers?"
Q: "Show me revenue by product"
Q: "What are sales trends this month?"
Q: "Which products are underperforming?"
Q: "List all orders from customer X"
```

---

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| API key error | Check `.env` file & Groq dashboard |
| Database connection failed | Ensure PostgreSQL is running: `docker-compose ps` |
| No data displayed | Run `python data_warehouse/pipeline.py` to load data |
| Slow queries | Check indexes in gold layer: `SELECT * FROM pg_stat_user_indexes` |

---

## 📚 Full Documentation

See [PROJECT_DOCUMENTATION.md](PROJECT_DOCUMENTATION.md) for:
- Detailed architecture
- SQL schema reference
- API endpoints
- Performance tuning
- Deployment guide

---

## 📄 License

This project is provided as-is for educational and commercial use.

---

**Questions?** Check the docs or open an issue! 🚀
```

Wait for services to start:
- Odoo: http://localhost:8069
- PostgreSQL: Ready on port 5432

### 4️⃣ Ingest Data (2 minutes)

```powershell
python data_ingestion/upload_to_odoo.py
```

This loads your CSV data into Odoo:
```
✓ Created customer: Customer_81af1248 (Odoo ID: 123)
✓ Created product: audience ($766.85)
✓ Created sales order ...
✅ INGESTION SUMMARY
   Customers created: 487
   Products created: 49
   Sales Orders created: 3582
```

### 5️⃣ Build Data Warehouse (3 minutes)

```powershell
python data_warehouse/pipeline.py
```

This creates your analytics layer:
```
🚀 DATA LAKEHOUSE PIPELINE
[1/3] Initialize Data Warehouse...
     ✓ Schema created: bronze, silver, gold
[2/3] Extract Bronze Layer...
     ✓ Extracted 487 customers
     ✓ Extracted 49 products
[3/3] Transform Silver & Gold Layers...
     ✓ Customer dimension populated
     ✓ Star schema populated
✅ PIPELINE COMPLETED SUCCESSFULLY!
```

### 6️⃣ Launch Dashboard (1 minute)

```powershell
streamlit run ai_agent/app.py
```

Open http://localhost:8501 in your browser 🎉

---

## 📁 Project Structure

```
odoo-ai-lakehouse/
├── 📄 README.md                    # This file
├── 📄 ROADMAP.md                   # Detailed execution guide
├── 📄 requirements.txt             # Python dependencies
├── .env                            # Configuration file
├── docker-compose.yml              # Docker services
├── preflight_check.py              # Pre-flight checks
├── setup.ps1                       # Windows setup script
│
├── data_ingestion/                 # CSV → Odoo
│   ├── odoo_client.py             # Odoo XML-RPC wrapper
│   ├── upload_to_odoo.py          # Data ingestion script
│   └── raw_data/
│       └── ecommerce_sales_data.csv
│
├── data_warehouse/                 # Analytics layer
│   ├── dw_connection.py           # PostgreSQL connection
│   ├── pipeline.py                # Main orchestrator
│   └── models/
│       ├── initialize.py          # Schema creation
│       ├── bronze/
│       │   └── extract.py         # Raw extraction
│       ├── silver/
│       │   └── transform.py       # Data cleaning
│       └── gold/
│           └── (star schema views)
│
├── ai_agent/                       # Intelligence layer
│   ├── app.py                     # Streamlit dashboard
│   ├── agent_logic.py             # AI query engine
│   └── prompts/
│       └── (LangGraph configs)
│
└── odoo_config/                    # Odoo configuration
```

---

## 🔌 API Endpoints

### Odoo XML-RPC
```
Common: http://localhost:8069/xmlrpc/2/common
Objects: http://localhost:8069/xmlrpc/2/object
```

### Streamlit Dashboard
```
http://localhost:8501
```

### PostgreSQL (Data Warehouse)
```
Host: localhost
Port: 5432
Database: data_lakehouse
User: dw_user
Password: dw_password
```

---

## 📊 Data Lakehouse Schema

### Bronze Layer (Raw)
| Table | Purpose |
|-------|---------|
| `bronze.customers` | Raw customer data from Odoo |
| `bronze.products` | Raw product catalog |
| `bronze.sales_orders` | Raw sales orders |
| `bronze.sales_order_lines` | Raw order line items |

### Silver Layer (Cleaned)
| Table | Purpose |
|-------|---------|
| `silver.dim_customers` | Deduplicated customers with metrics |
| `silver.dim_products` | Products with categories |
| `silver.dim_dates` | Calendar dimension (2020-2026) |

### Gold Layer (Analytics-Ready)
| Table | Purpose |
|-------|---------|
| `gold.fact_sales` | ⭐ Star schema fact table |
| `gold.vw_top_customers` | Top customers by revenue |
| `gold.vw_product_sales` | Product sales metrics |
| `gold.vw_daily_sales` | Daily sales summary |

---

## 🤖 AI Queries

### Example Questions

```
"Who are my top 5 customers by revenue?"
→ Retrieves from gold.vw_top_customers

"Show revenue by product category"
→ Generated SQL to gold.fact_sales + dim_products

"What are the daily sales trends?"
→ Executes gold.vw_daily_sales query

"How many orders in May?"
→ Filtered query on date dimension
```

### Enable Full AI with Groq + HuggingFace (Free)

1. Get a **free** Groq API key (no payment required): https://console.groq.com
2. Add to `.env`:
   ```
   GROQ_API_KEY=gsk_...
   GROQ_MODEL=mixtral-8x7b-32768
   HUGGINGFACE_API_KEY=
   ```
3. Restart Streamlit

**Why Groq?** Groq provides free access to high-performance LLMs (Mixtral, Llama) with excellent speed and zero API costs!

---

## 🛠️ Troubleshooting

### Docker Services Won't Start
```powershell
docker-compose down -v
docker-compose up -d
docker logs odoo_lakehouse_odoo
```

### PostgreSQL Connection Error
```powershell
# Check if service is running
docker ps | findstr postgres

# Check logs
docker logs odoo_lakehouse_postgres
```

### Python Dependencies Missing
```powershell
pip install -r requirements.txt
```

### Odoo Takes Long to Start
- First startup takes 2-3 minutes
- Check status: `docker logs odoo_lakehouse_odoo`

---

## 📈 Scaling & Performance

### For Production

1. **Database Optimization**
   ```sql
   CREATE INDEX idx_fact_sales_customer ON gold.fact_sales(customer_key);
   CREATE INDEX idx_fact_sales_product ON gold.fact_sales(product_key);
   ```

2. **Data Retention**
   ```sql
   -- Archive old data
   DELETE FROM gold.fact_sales WHERE date_key < 20200101;
   ```

3. **Parallel Processing**
   - Use Airflow or dbt for orchestration
   - Parallel SQL extraction

---

## 🔐 Security Best Practices

1. ⚠️ **Change Default Passwords**
   - Update `.env` with strong credentials
   - Don't commit sensitive data

2. 🔒 **Network Isolation**
   - Run Docker on private network
   - Restrict Odoo port access

3. 🔐 **API Keys**
   - Store Groq API key in .env (not in code)
   - Rotate keys regularly

---

## 📚 Learning Resources

- **Odoo**: https://www.odoo.com/documentation/17.0
- **Data Warehouse Concept**: https://www.databricks.com/blog/2020/01/30/what-is-a-data-lakehouse.html
- **Medallion Architecture**: https://www.databricks.com/blog/2020/01/30/what-is-a-data-lakehouse.html
- **LangGraph**: https://github.com/langchain-ai/langgraph
- **Streamlit**: https://docs.streamlit.io

---

## 🤝 Contributing

This is a template project. Feel free to:
- Extend the data model
- Add custom SQL views
- Integrate additional data sources
- Build your own AI workflows

---

## 📝 License

MIT License - Use freely for your projects!

---

## 🎓 What You Get

✅ **Complete Data Pipeline** - CSV to analytics in 5 commands
✅ **Production Architecture** - Medallion pattern with star schema
✅ **AI-Ready** - Text-to-SQL integration points
✅ **Real Data** - 500+ customers, 50+ products, 3000+ orders
✅ **Interactive Dashboard** - KPIs + AI chat
✅ **Docker Ready** - Deploy anywhere
✅ **Documented** - Code comments & guides

---

**Made with ❤️ for intelligent ERP systems** 🚀

*Transform your data. Make better decisions. Grow faster.*
