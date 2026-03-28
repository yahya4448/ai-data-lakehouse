"""
Streamlit Dashboard for Odoo AI Lakehouse
Interactive business intelligence interface
"""

import sys
from pathlib import Path
import streamlit as st

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent_logic import get_agent

# Configure Streamlit
st.set_page_config(
    page_title="AI Data Lakehouse",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .metric-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .chat-input {
        background-color: #white;
        padding: 15px;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Title and description
st.title("📊 AI Data Lakehouse")
st.markdown("Transform your business data into actionable insights with AI")

# Initialize session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Sidebar
with st.sidebar:
    st.header("📊 Dashboard Controls")
    
    feature_mode = st.radio(
        "Select Feature",
        ["💬 Chat with AI", "📈 KPI Dashboard", "ℹ️ About"],
        key="feature_mode"
    )
    
    st.markdown("---")
    st.markdown("""
    ### Quick Questions
    
    *Try asking:*
    - "Who are my top customers?"
    - "Show revenue by product"
    - "What are sales trends?"
    """)

# Main content based on selected feature
if feature_mode == "💬 Chat with AI":
    st.header("💬 Conversational Analytics")
    st.markdown("Ask questions about your business data in natural language")
    
    # Chat history
    chat_container = st.container()
    
    # Input
    col1, col2 = st.columns([0.9, 0.1])
    with col1:
        question = st.text_input(
            "Your Question",
            placeholder="e.g., 'Who are my top 5 customers by revenue?'",
            key="question_input"
        )
    with col2:
        ask_button = st.button("🔍 Ask", use_container_width=True)
    
    # Process question
    if ask_button and question.strip():
        with st.spinner("🤔 Analyzing your data..."):
            agent = get_agent()
            response = agent.answer_question(question)
            
            # Add to history
            st.session_state.chat_history.append({
                "question": question,
                "response": response,
                "type": "text"
            })
    
    # Display chat history
    if st.session_state.chat_history:
        st.markdown("---")
        st.subheader("📋 Conversation History")
        
        for i, msg in enumerate(st.session_state.chat_history):
            with st.chat_message("user"):
                st.write(f"**Q:** {msg['question']}")
            
            with st.chat_message("assistant"):
                st.write(f"**A:**\n```\n{msg['response']}\n```")

elif feature_mode == "📈 KPI Dashboard":
    st.header("📈 Key Performance Indicators")
    st.markdown("Real-time metrics from your data lakehouse")
    
    try:
        agent = get_agent()
        dw = agent.dw
        
        # Row 1: Top metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_sales = dw.execute_query(
                "SELECT SUM(total_amount) as total FROM gold.fact_sales"
            )
            total = total_sales[0]['total'] if total_sales and total_sales[0]['total'] else 0
            st.metric("💰 Total Revenue", f"${total:,.2f}")
        
        with col2:
            order_count = dw.execute_query(
                "SELECT COUNT(DISTINCT order_id) as count FROM gold.fact_sales"
            )
            count = order_count[0]['count'] if order_count and order_count[0]['count'] else 0
            st.metric("📦 Total Orders", f"{count:,}")
        
        with col3:
            customer_count = dw.execute_query(
                "SELECT COUNT(*) as count FROM silver.dim_customers"
            )
            count = customer_count[0]['count'] if customer_count else 0
            st.metric("👥 Customers", f"{count:,}")
        
        with col4:
            product_count = dw.execute_query(
                "SELECT COUNT(*) as count FROM silver.dim_products"
            )
            count = product_count[0]['count'] if product_count else 0
            st.metric("📦 Products", f"{count:,}")
        
        # Row 2: Top customers
        st.subheader("🏆 Top Customers by Revenue")
        top_customers = dw.execute_query(
            """SELECT name, order_count, total_revenue 
               FROM gold.vw_top_customers LIMIT 10"""
        )
        if top_customers:
            st.dataframe(top_customers, use_container_width=True)
        else:
            st.info("No customer data available yet")
        
        # Row 3: Top products
        st.subheader("⭐ Best-Selling Products")
        top_products = dw.execute_query(
            """SELECT name, category, quantity_sold, total_revenue 
               FROM gold.vw_product_sales LIMIT 10"""
        )
        if top_products:
            st.dataframe(top_products, use_container_width=True)
        else:
            st.info("No product data available yet")
        
        # Row 4: Sales trend
        st.subheader("📊 Daily Sales Trend")
        daily_sales = dw.execute_query(
            """SELECT date, orders, items_sold, revenue 
               FROM gold.vw_daily_sales 
               ORDER BY date DESC LIMIT 30"""
        )
        if daily_sales:
            # Convert to DataFrame for chart
            import pandas as pd
            df = pd.DataFrame(daily_sales)
            df['date'] = pd.to_datetime(df['date'])
            
            st.line_chart(df.set_index('date')[['revenue']])
            st.dataframe(daily_sales, use_container_width=True)
        else:
            st.info("No sales data available yet")
    
    except Exception as e:
        st.error(f"❌ Could not load KPI data: {str(e)}")
        st.info("💡 Tip: Make sure the data warehouse pipeline has been run")

elif feature_mode == "ℹ️ About":
    st.header("ℹ️ About This Project")
    
    st.markdown("""
    ### 🚀 AI Data Lakehouse
    
    An intelligent analytics platform that transforms your business data 
    into a center of decision-making by leveraging AI and a modern data architecture.
    
    #### 🏗️ Architecture
    
    ```
    Odoo ERP (Source)
          ↓
    Bronze Layer (Raw Data)
          ↓
    Silver Layer (Cleaned Data)
          ↓
    Gold Layer (Star Schema)
          ↓
    AI Agent (Natural Language Queries)
          ↓
    Streamlit Dashboard (Visualization)
    ```
    
    #### 📚 Key Components
    
    - **Data Source**: CSV or cloud data feeds
    - **PostgreSQL**: Data storage and analytics database
    - **Data Lakehouse**: Medallion architecture (Bronze/Silver/Gold)
    - **Groq LLM**: AI for natural language query generation (Mixtral 8x7b)
    - **Streamlit**: Interactive dashboard interface
    - **Docker**: Container orchestration
    
    #### 🎯 Capabilities
    
    1. **Natural Language Queries**: Ask questions about your business in plain English
    2. **Real-time Analytics**: KPI dashboards with live data
    3. **Smart Insights**: AI-powered pattern detection and recommendations
    4. **Scalable Architecture**: Handle millions of transactions
    
    #### 📖 Getting Started
    
    1. **Setup Pipeline**
       ```bash
       python data_ingestion/load_csv_fast.py    # Load CSV data
       python data_warehouse/load_silver_gold_direct.py  # Create analytics layer
       ```
    
    2. **Configure AI** (Optional)
       ```bash
       # Add GROQ_API_KEY to .env for full AI capabilities (free from https://console.groq.com)
       ```
    
    3. **Start Dashboard**
       ```bash
       streamlit run ai_agent/app.py
       ```
    
    #### 🔗 Learn More
    
    - [Odoo Documentation](https://www.odoo.com/documentation)
    - [Data Lakehouse Concept](https://www.databricks.com/blog/2020/01/30/what-is-a-data-lakehouse.html)
    - [LangGraph](https://github.com/langchain-ai/langgraph)
    
    ---
    
    **Built with ❤️ for intelligent ERP systems**
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p>Odoo AI Lakehouse | Powered by Streamlit | Data-Driven Decisions</p>
</div>
""", unsafe_allow_html=True)
