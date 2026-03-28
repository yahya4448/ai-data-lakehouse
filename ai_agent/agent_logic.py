"""AI Agent Logic with Groq + HuggingFace Integration
Handles natural language queries to SQL conversion and execution
"""

import os
import sys
from pathlib import Path
from typing import Optional
from groq import Groq

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from data_warehouse.dw_connection import DataWarehouseConnection


SYSTEM_PROMPT = """You are an assistant for an Odoo AI Lakehouse project. 
Your role is to help users understand their sales data by:
1. Answering questions about customers, products, and sales
2. Providing insights based on the gold layer star schema
3. Executing SQL queries against the data warehouse

Available tables:
- gold.fact_sales: All transactions with customer, product, and date keys
- silver.dim_customers: Customer information and purchase history
- silver.dim_products: Product details
- silver.dim_dates: Calendar dimension

Be helpful and accurate with business metrics."""


class AIAgent:
    def __init__(self):
        self.dw = DataWarehouseConnection()
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        self.model = os.getenv("GROQ_MODEL", "mixtral-8x7b-32768")
        if self.groq_api_key:
            self.groq_client = Groq(api_key=self.groq_api_key)
        else:
            self.groq_client = None

    def build_context(self, question: str) -> dict:
        """Build context for the AI agent"""
        schema_info = self._get_schema_info()
        
        return {
            "question": question,
            "schema": schema_info,
            "groq_configured": bool(self.groq_api_key),
        }

    def _get_schema_info(self) -> str:
        """Get gold layer schema information"""
        try:
            results = self.dw.execute_query("""
                SELECT table_name, column_name, data_type
                FROM information_schema.columns
                WHERE table_schema IN ('gold', 'silver')
                ORDER BY table_name, ordinal_position
            """)
            
            schema_lines = []
            current_table = None
            
            for row in results:
                table = row['table_name']
                if table != current_table:
                    schema_lines.append(f"\nTable: {table}")
                    current_table = table
                
                schema_lines.append(f"  - {row['column_name']} ({row['data_type']})")
            
            return "\n".join(schema_lines)
        
        except Exception as e:
            return f"Schema unavailable: {str(e)}"

    def generate_sql_query(self, question: str) -> Optional[str]:
        """Generate SQL query from natural language question"""
        
        question_lower = question.lower()
        
        # Pattern matching for common queries
        if "top customer" in question_lower or "best customer" in question_lower:
            return """
            SELECT 
                f.customer_key,
                COUNT(DISTINCT f.order_id) as total_orders,
                SUM(f.total_amount) as total_revenue,
                AVG(f.total_amount) as avg_order_value
            FROM gold.fact_sales f
            GROUP BY f.customer_key
            ORDER BY total_revenue DESC
            LIMIT 10
            """
        
        elif "revenue" in question_lower and "product" in question_lower:
            return """
            SELECT 
                f.product_key,
                COUNT(DISTINCT f.order_id) as total_orders,
                SUM(f.total_amount) as total_revenue,
                SUM(f.quantity) as items_sold,
                AVG(f.unit_price) as avg_price
            FROM gold.fact_sales f
            GROUP BY f.product_key
            ORDER BY total_revenue DESC
            LIMIT 15
            """
        
        elif "daily" in question_lower or "sales trend" in question_lower or "trend" in question_lower:
            return """
            SELECT 
                f.date_key,
                COUNT(DISTINCT f.order_id) as order_count,
                COUNT(*) as line_items,
                SUM(f.total_amount) as daily_revenue,
                AVG(f.total_amount) as avg_order_value
            FROM gold.fact_sales f
            WHERE f.date_key > 0
            GROUP BY f.date_key
            ORDER BY f.date_key DESC
            LIMIT 30
            """
        
        else:
            return None

    def execute_sql(self, sql_query: str) -> list:
        """Execute SQL query and return results"""
        try:
            return self.dw.execute_query(sql_query)
        except Exception as e:
            return [{"error": f"Failed to execute query: {str(e)}"}]

    def format_results(self, results: list) -> str:
        """Format query results for display"""
        if not results:
            return "No results found."
        
        if len(results) == 1 and "error" in results[0]:
            return f"❌ {results[0]['error']}"
        
        # Format as table
        if len(results) > 0 and isinstance(results[0], dict):
            headers = list(results[0].keys())
            
            # Calculate column widths
            col_widths = {h: max(len(h), max(len(str(r.get(h, ""))) for r in results)) for h in headers}
            
            # Build table
            lines = []
            header_line = " | ".join(f"{h:^{col_widths[h]}}" for h in headers)
            lines.append(header_line)
            lines.append("-" * len(header_line))
            
            for row in results[:10]:  # Limit to 10 rows for display
                values = [str(row.get(h, "")) for h in headers]
                line = " | ".join(f"{v:^{col_widths[h]}}" for v, h in zip(values, headers))
                lines.append(line)
            
            if len(results) > 10:
                lines.append(f"\n... and {len(results) - 10} more rows")
            
            return "\n".join(lines)
        
        return str(results)

    def query_groq(self, question: str, schema: str) -> str:
        """Query Groq API with HuggingFace model (Mixtral)"""
        try:
            system_prompt = f"""{SYSTEM_PROMPT}

Database Schema:
{schema}

Your task: Generate a SQL query to answer the user's question. Return ONLY the SQL query, no explanation."""
            
            message = self.groq_client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": question}
                ]
            )
            return message.content[0].text.strip()
        except Exception as e:
            return f"Error calling Groq: {str(e)}"

    def answer_question(self, question: str) -> str:
        """Main method: answer a business question"""
        
        context = self.build_context(question)
        
        # Check if API key is configured
        if not context["groq_configured"]:
            # Fallback to pattern matching
            sql_query = self.generate_sql_query(question)
            
            if sql_query:
                results = self.execute_sql(sql_query)
                return self.format_results(results)
            
            return (
                "⚠️ GROQ_API_KEY is not configured.\n\n"
                "To use full AI capabilities with Groq + HuggingFace:\n"
                "1. Get a free API key from https://console.groq.com\n"
                "2. Add it to your .env: GROQ_API_KEY=gsk_...\n"
                "3. Restart the app\n\n"
                "For now, I can answer these questions:\n"
                "- 'Who are my top customers?'\n"
                "- 'Show revenue by product'\n"
                "- 'What are the daily sales trends?'"
            )
        
        # Use Groq + HuggingFace LLM (Mixtral-8x7b)
        try:
            sql_query = self.query_groq(question, context["schema"])
            
            # Clean up the response (remove markdown code blocks if present)
            if "```sql" in sql_query:
                sql_query = sql_query.split("```sql")[1].split("```")[0].strip()
            elif "```" in sql_query:
                sql_query = sql_query.split("```")[1].split("```")[0].strip()
            
            if sql_query and not sql_query.lower().startswith("error"):
                results = self.execute_sql(sql_query)
                return self.format_results(results)
            else:
                return sql_query  # Return the error message from Groq
        except Exception as e:
            return f"Error: {str(e)}. Falling back to pattern matching...\n\n{self.answer_question(question)}"


# Global agent instance
_agent = None


def get_agent() -> AIAgent:
    """Get or create the global agent instance"""
    global _agent
    if _agent is None:
        _agent = AIAgent()
    return _agent


def answer_question(question: str) -> str:
    """Convenience function for backward compatibility"""
    agent = get_agent()
    return agent.answer_question(question)
