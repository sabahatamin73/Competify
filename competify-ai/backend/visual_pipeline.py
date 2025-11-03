"""
Visual Pipeline - Handles chart/graph generation from natural language queries
Part of Pipeline 2 architecture
"""
import re
import json
import os
from typing import Dict, Any, Optional
from openai import OpenAI
import psycopg2
from psycopg2.extras import RealDictCursor


class VisualPipeline:
    """
    Handles visual analytics queries:
    1. Parameter Extraction (x_axis, y_axis, filters, etc.)
    2. SQL Generation
    3. Validation
    4. Execution
    5. Chart Type Selection
    6. Data formatting for visualization
    """

    def __init__(self, client: OpenAI, models: list, supabase_connection):
        """
        Initialize with LLM client and Supabase connection

        Args:
            client: OpenAI client (or OpenRouter client)
            models: List of model names to try in order
            supabase_connection: SupabaseConnection instance
        """
        self.client = client
        self.models = models
        self.supabase = supabase_connection

        # Get Supabase PostgreSQL connection string for executing raw SQL
        self.supabase_pg_connection = os.getenv("SUPABASE_DATABASE_URL")

        if self.supabase_pg_connection:
            print(f"[VisualPipeline] Connected to Supabase PostgreSQL")
        else:
            print("WARNING: SUPABASE_DATABASE_URL not configured in .env")


    def extract_parameters(self, user_query: str) -> Dict[str, Any]:
        """
        Extract visualization parameters from query
        Returns: x_axis, y_axis, filters, group_by, chart_type, aggregation

        Uses LLM: Yes (tries models in order)
        """
        system_prompt = """You are a data visualization expert. Extract parameters from user queries.

Available database schema:
- Table: products
- Columns: id, product_id, name, price (TEXT - stored as 'PKR 48,141.17' or '$15.99'), rating (NUMERIC), reviews_count, brand, source, url, image_url, availability, features, description, specifications, prime, sponsored, free_shipping, shop_name

IMPORTANT: Return ONLY valid JSON. No explanations, no comments, no additional text.

Required JSON format:
{
  "x_axis": "column_name",
  "y_axis": "column_name",
  "filters": {},
  "group_by": "",
  "chart_type": "bar|line|scatter|pie",
  "aggregation": null,
  "limit": null,
  "sort_order": "desc"
}

Chart Type Rules (CRITICAL):
- If query says "show me products", "find products", "display products" + filters (price range, rating, etc.) -> USE "bar" with x_axis="name", y_axis="price"
- If query mentions "relationship", "correlation", "vs", "against", "compared to" between TWO NUMERIC columns -> USE "scatter"
- If query asks for counts, averages, or aggregations by category -> USE "bar"
- For trends over time -> USE "line"
- For proportions -> USE "pie"

Filters Rules:
- If price range mentioned (e.g., "between $10 and $20"), extract as: {"price_min": 10, "price_max": 20}
- If rating filter mentioned (e.g., "rating above 4"), extract as: {"rating_min": 4}
- If no filters mentioned, use empty object: {}

Examples:
- "Show me products between $10 and $20" -> {"x_axis": "name", "y_axis": "price", "filters": {"price_min": 10, "price_max": 20}, "group_by": "", "chart_type": "bar", "aggregation": null, "limit": 15, "sort_order": "desc"}
- "Find products under $50" -> {"x_axis": "name", "y_axis": "price", "filters": {"price_max": 50}, "group_by": "", "chart_type": "bar", "aggregation": null, "limit": 15, "sort_order": "desc"}
- "Show me highly priced products" -> {"x_axis": "name", "y_axis": "price", "filters": {}, "group_by": "", "chart_type": "bar", "aggregation": null, "limit": 15, "sort_order": "desc"}
- "Show me the cheapest products" -> {"x_axis": "name", "y_axis": "price", "filters": {}, "group_by": "", "chart_type": "bar", "aggregation": null, "limit": 15, "sort_order": "asc"}
- "Products with rating above 4.5" -> {"x_axis": "name", "y_axis": "price", "filters": {"rating_min": 4.5}, "group_by": "", "chart_type": "bar", "aggregation": null, "limit": 15, "sort_order": "desc"}
- "Show relationship between price and rating" -> {"x_axis": "price", "y_axis": "rating", "filters": {}, "group_by": "", "chart_type": "scatter", "aggregation": null, "limit": 1000, "sort_order": "desc"}
- "Price vs rating scatter plot" -> {"x_axis": "price", "y_axis": "rating", "filters": {}, "group_by": "", "chart_type": "scatter", "aggregation": null, "limit": 1000, "sort_order": "desc"}
- "Product count by source" -> {"x_axis": "source", "y_axis": "COUNT(*)", "filters": {}, "group_by": "source", "chart_type": "bar", "aggregation": "count", "limit": null, "sort_order": "desc"}
- "Average price per brand" -> {"x_axis": "brand", "y_axis": "AVG(price)", "filters": {}, "group_by": "brand", "chart_type": "bar", "aggregation": "avg", "limit": null, "sort_order": "desc"}

CRITICAL DISTINCTION:
- "show me products" + filters -> BAR chart (x=name, y=price, limit 10-15)
- "relationship/correlation/vs" -> SCATTER plot (x=price, y=rating, limit 1000)"""

        user_prompt = f"Extract parameters from: {user_query}\n\nReturn ONLY the JSON object, nothing else."

        for model in self.models:
            try:
                response = self.client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
                result = json.loads(response.choices[0].message.content)
                return result
            except Exception as e:
                print(f"Model {model} failed: {e}")
                continue

        # Fallback
        return {
            "x_axis": "source",
            "y_axis": "COUNT(*)",
            "filters": {},
            "group_by": "source",
            "chart_type": None,
            "aggregation": "count",
            "limit": None,
            "sort_order": "desc"
        }

    def generate_sql(self, params: Dict[str, Any]) -> str:
        """
        Generate SQL query from extracted parameters using LLM

        Uses LLM: Yes
        """
        system_prompt = """You are a SQL query generator for PostgreSQL.

Database schema:
Table: products
Columns: id, product_id, name, price (TEXT), rating (NUMERIC), reviews_count, brand, source, url, image_url, availability, features, description, specifications, prime, sponsored, free_shipping, shop_name

CRITICAL RULES:
1. Return ONLY valid SQL - no markdown, no explanations, no code blocks
2. No trailing commas in SELECT clause
3. **IMPORTANT: price is stored as TEXT** (e.g., 'PKR 48,141.17', '$15.99')
   - When using price in WHERE clauses or aggregations, you MUST cast it to numeric
   - EXACT formula to use: CAST(REGEXP_REPLACE(price, '[^0-9.]', '', 'g') AS FLOAT)
   - DO NOT omit the empty string '' in REGEXP_REPLACE - it's the replacement value
   - CORRECT: REGEXP_REPLACE(price, '[^0-9.]', '', 'g')
   - WRONG: REGEXP_REPLACE(price, '[^0-9.]', 'g')
4. For scatter plots (chart_type="scatter"):
   - If x_axis or y_axis is 'price', just SELECT price as-is (cleaning happens in Python)
   - SELECT price, rating FROM products WHERE price IS NOT NULL AND rating IS NOT NULL LIMIT 1000
   - NO GROUP BY, NO aggregation
5. For aggregated charts (bar/line/pie):
   - If aggregating price or filtering by price, use the CAST formula above
   - Example: AVG(CAST(REGEXP_REPLACE(price, '[^0-9.]', '', 'g') AS FLOAT))
6. Always filter out NULL and empty values for the columns being queried

Examples:

Product list bar chart (show me products between $10-$20):
  SELECT name, price
  FROM products
  WHERE price IS NOT NULL
    AND CAST(REGEXP_REPLACE(price, '[^0-9.]', '', 'g') AS FLOAT) BETWEEN 10 AND 20
  ORDER BY CAST(REGEXP_REPLACE(price, '[^0-9.]', '', 'g') AS FLOAT) DESC
  LIMIT 15

Product list bar chart (highly priced products):
  SELECT name, price
  FROM products
  WHERE price IS NOT NULL
  ORDER BY CAST(REGEXP_REPLACE(price, '[^0-9.]', '', 'g') AS FLOAT) DESC
  LIMIT 15

Product list bar chart (products with rating > 4.5):
  SELECT name, price
  FROM products
  WHERE price IS NOT NULL
    AND rating >= 4.5
  ORDER BY rating DESC, CAST(REGEXP_REPLACE(price, '[^0-9.]', '', 'g') AS FLOAT) DESC
  LIMIT 15

Scatter plot (relationship between price and rating):
  SELECT price, rating
  FROM products
  WHERE price IS NOT NULL AND rating IS NOT NULL
  LIMIT 1000

IMPORTANT RULES FOR QUERY TYPE:
1. If x_axis="name" and y_axis="price" -> Product list bar chart
   - SELECT name, price FROM products
   - Apply filters in WHERE clause
   - ORDER BY price (cast to numeric) DESC/ASC
   - LIMIT 10-15

2. If x_axis="price" and y_axis="rating" -> Scatter plot
   - SELECT price, rating FROM products
   - Minimal filtering
   - LIMIT 1000

3. If aggregation exists (COUNT, AVG, etc.) -> Aggregated bar chart
   - SELECT group_by, AGG_FUNC(...) as value FROM products
   - GROUP BY group_by

Bar chart with price aggregation (needs casting):
  SELECT brand, AVG(CAST(REGEXP_REPLACE(price, '[^0-9.]', '', 'g') AS FLOAT)) as value
  FROM products
  WHERE price IS NOT NULL AND price != ''
  GROUP BY brand
  ORDER BY value DESC
  LIMIT 15

Bar chart without price (no casting):
  SELECT source, COUNT(*) as value FROM products GROUP BY source ORDER BY value DESC LIMIT 15

IMPORTANT: When filters contain price_min, price_max, or rating_min, apply them in the WHERE clause:
- price_min/price_max -> CAST(REGEXP_REPLACE(price, '[^0-9.]', '', 'g') AS FLOAT) BETWEEN min AND max
- rating_min -> rating >= min"""

        user_prompt = f"""Parameters: {json.dumps(params, indent=2)}

Generate SQL query. Return ONLY the SQL, no markdown, no explanations."""

        for model in self.models:
            try:
                response = self.client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.1
                )
                sql = response.choices[0].message.content.strip()

                # Clean up the SQL (remove markdown code blocks if present)
                sql = sql.replace("```sql", "").replace("```", "").strip()

                # Fix common LLM mistake: REGEXP_REPLACE without empty string
                # Wrong: REGEXP_REPLACE(price, '[^0-9.]', 'g')
                # Correct: REGEXP_REPLACE(price, '[^0-9.]', '', 'g')
                sql = sql.replace("REGEXP_REPLACE(price, '[^0-9.]', 'g')",
                                 "REGEXP_REPLACE(price, '[^0-9.]', '', 'g')")

                return sql
            except Exception as e:
                print(f"Model {model} failed: {e}")
                continue

        # Fallback query
        return "SELECT source, COUNT(*) as value FROM products GROUP BY source ORDER BY value DESC LIMIT 15"

    def validate_sql(self, sql: str) -> bool:
        """
        Validate SQL is safe (no DELETE/UPDATE/DROP)

        Uses LLM: No (keyword check)
        """
        dangerous_keywords = ["DELETE", "UPDATE", "DROP", "INSERT", "ALTER", "TRUNCATE", "EXEC"]
        sql_upper = sql.upper()

        for keyword in dangerous_keywords:
            if keyword in sql_upper:
                return False

        return True

    def execute_query(self, sql: str) -> Dict[str, Any]:
        """
        Execute the LLM-generated SQL query directly against Supabase PostgreSQL

        Uses LLM: No (database query)
        """
        if not self.supabase_pg_connection:
            return {"success": False, "error": "Supabase connection not configured. Set SUPABASE_DATABASE_URL in .env"}

        try:
            # Connect to Supabase PostgreSQL and execute the SQL
            conn = psycopg2.connect(self.supabase_pg_connection)
            cursor = conn.cursor(cursor_factory=RealDictCursor)

            # Execute the LLM-generated SQL
            cursor.execute(sql)

            # Fetch results
            results = cursor.fetchall()

            # Convert to list of dicts
            data = [dict(row) for row in results]

            # Close connection
            cursor.close()
            conn.close()

            return {
                "success": True,
                "data": data
            }
        except Exception as e:
            print(f"SQL Execution Error: {e}")
            return {"success": False, "error": str(e)}


    def select_chart_type(self, params: Dict[str, Any], data: list) -> str:
        """
        Select best chart type if not specified

        Uses LLM: Yes (only if chart_type not already specified)
        """
        if params.get("chart_type"):
            return params["chart_type"]

        # Use LLM to suggest chart type
        system_prompt = """Suggest the best chart type based on data characteristics.

Options: bar, line, scatter, pie

Return JSON: {"chart_type": "bar|line|scatter|pie", "reasoning": "why"}"""

        user_prompt = f"""
Data summary:
- X-axis: {params.get('x_axis')}
- Y-axis: {params.get('y_axis')}
- Number of data points: {len(data)}
- Sample data: {data[:3] if data else []}

Suggest best chart type.
"""

        for model in self.models:
            try:
                response = self.client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
                result = json.loads(response.choices[0].message.content)
                return result.get("chart_type", "bar")
            except:
                continue

        # Default to bar chart
        return "bar"

    def format_for_visualization(self, data: list, params: Dict[str, Any], chart_type: str) -> Dict[str, Any]:
        """
        Format data for frontend visualization
        Cleans and converts data types as needed

        Uses LLM: No (data formatting)
        """
        # Clean data - convert string prices to numbers
        cleaned_data = self._clean_data(data, params)

        # Debug: Show cleaned data
        if cleaned_data:
            print(f"[DEBUG] Cleaned data (first 3 rows): {cleaned_data[:3]}")
            print(f"[DEBUG] Total cleaned rows: {len(cleaned_data)} (original: {len(data)})")

        # Transform data for product list bar charts
        # Frontend expects 'value' for y-axis in bar charts
        x_axis = params.get("x_axis")
        y_axis = params.get("y_axis")

        if chart_type == 'bar' and x_axis == 'name' and y_axis == 'price':
            # Transform: rename 'price' to 'value' for frontend compatibility
            # Also truncate long product names for better display
            for row in cleaned_data:
                if 'price' in row:
                    row['value'] = row['price']
                if 'name' in row and isinstance(row['name'], str) and len(row['name']) > 60:
                    row['name'] = row['name'][:57] + '...'

        return {
            "chart_type": chart_type,
            "data": cleaned_data,
            "x_axis": params.get("x_axis"),
            "y_axis": params.get("y_axis"),
            "title": self._generate_title(params)
        }

    def _clean_data(self, data: list, params: Dict[str, Any]) -> list:
        """
        Clean and transform data for visualization
        - Convert price strings (e.g., 'PKR 48,141.17', '$15.99') to numbers
        - Handle missing/null values
        - Handle: aggregated data, scatter plots, and product list bar charts
        """
        cleaned = []
        x_axis = params.get("x_axis")
        y_axis = params.get("y_axis")
        chart_type = params.get("chart_type")
        aggregation = params.get("aggregation")

        for row in data:
            cleaned_row = {}
            for key, value in row.items():
                # Check if this is a price field
                if key == "price" or "price" in key.lower():
                    cleaned_row[key] = self._parse_price(value)
                else:
                    cleaned_row[key] = value

            # Case 1: Aggregated bar/line/pie charts (have 'value' column)
            if aggregation and 'value' in row:
                if x_axis in cleaned_row and 'value' in cleaned_row:
                    y_val = cleaned_row['value']
                    if y_val is not None:
                        try:
                            float(y_val)
                            cleaned.append(cleaned_row)
                        except (ValueError, TypeError):
                            continue

            # Case 2: Product list bar charts (x_axis=name, y_axis=price, no aggregation)
            elif chart_type == 'bar' and x_axis == 'name' and y_axis == 'price':
                if 'name' in cleaned_row and 'price' in cleaned_row:
                    price_val = cleaned_row['price']
                    # Price should now be numeric after parsing
                    if price_val is not None:
                        try:
                            float(price_val)
                            cleaned.append(cleaned_row)
                        except (ValueError, TypeError):
                            continue

            # Case 3: Scatter plots (both axes numeric)
            elif chart_type == 'scatter':
                if x_axis in cleaned_row and y_axis in cleaned_row:
                    x_val = cleaned_row[x_axis]
                    y_val = cleaned_row[y_axis]

                    if x_val is not None and y_val is not None:
                        try:
                            float(x_val)
                            float(y_val)
                            cleaned.append(cleaned_row)
                        except (ValueError, TypeError):
                            continue

            # Case 4: Fallback - try to validate based on columns present
            else:
                if x_axis in cleaned_row and y_axis in cleaned_row:
                    cleaned.append(cleaned_row)

        return cleaned

    def _parse_price(self, price_str) -> Optional[float]:
        """
        Parse price string to float number
        Handles formats like:
        - 'PKR 48,141.17' -> 48141.17
        - '$15.99' -> 15.99
        - '€100.00' -> 100.00
        """
        if price_str is None:
            return None

        if isinstance(price_str, (int, float)):
            return float(price_str)

        # Convert to string and clean
        price_str = str(price_str)

        # Remove currency symbols and text
        # Remove currency codes and symbols
        price_str = re.sub(r'[A-Z]{3}\s*', '', price_str)  # Remove PKR, USD, etc.
        price_str = re.sub(r'[$€£¥₹]', '', price_str)      # Remove currency symbols

        # Remove commas (thousand separators)
        price_str = price_str.replace(',', '')

        # Strip whitespace
        price_str = price_str.strip()

        try:
            return float(price_str)
        except (ValueError, TypeError):
            return None

    def _generate_title(self, params: Dict[str, Any]) -> str:
        """Generate a readable title for the chart"""
        x = params.get("x_axis", "")
        y = params.get("y_axis", "")
        chart_type = params.get("chart_type", "")
        filters = params.get("filters", {})

        # Special case: Product list bar charts
        if chart_type == "bar" and x == "name" and y == "price":
            # Check for filters to make title more descriptive
            price_min = filters.get("price_min")
            price_max = filters.get("price_max")
            rating_min = filters.get("rating_min")

            if price_min and price_max:
                return f"Products ${price_min}-${price_max}"
            elif price_max:
                return f"Products Under ${price_max}"
            elif price_min:
                return f"Products Above ${price_min}"
            elif rating_min:
                return f"Products with Rating ≥ {rating_min}"
            else:
                return "Top Products by Price"

        # Default title format
        title = f"{y} by {x}".replace("_", " ").title()

        # Add (USD) if price is involved
        if "price" in y.lower() or "price" in x.lower():
            # Replace "Price" with "Price (USD)"
            title = title.replace("Price", "Price (USD)")

        return title

    def process(self, user_query: str) -> Dict[str, Any]:
        """
        Main visual pipeline execution

        Args:
            user_query: The user's natural language query

        Returns:
            Dict with success status and visualization data
        """
        print(f"\n[VisualPipeline] Processing query: {user_query}")

        # Check Supabase connection first
        if not self.supabase.client:
            return {
                "success": False,
                "error": "Supabase connection failed. Check backend logs for details.",
                "details": {
                    "url_configured": bool(self.supabase.supabase_url),
                    "key_configured": bool(self.supabase.supabase_key)
                }
            }

        # Step 1: Extract parameters
        params = self.extract_parameters(user_query)
        print(f"[Step 1] Parameters extracted: {params}")

        # Fix x_axis if empty - default to group_by
        if not params.get("x_axis") or not params.get("x_axis").strip():
            params["x_axis"] = params.get("group_by", "source")

        # Step 2: Generate SQL
        sql = self.generate_sql(params)
        print(f"[Step 2] SQL generated: {sql}")

        # Step 3: Validate SQL
        if not self.validate_sql(sql):
            return {
                "success": False,
                "error": "Generated SQL contains dangerous operations"
            }
        print(f"[Step 3] SQL validated: SAFE")

        

        # Step 4: Execute query
        execution_result = self.execute_query(sql)
        if not execution_result.get("success"):
            return {
                "success": False,
                "error": execution_result.get("error", "Query execution failed"),
                "sql": sql
            }

        data = execution_result.get("data", [])
        print(f"[Step 4] Query executed: {len(data)} rows returned")

        # Step 5: Select chart type
        chart_type = self.select_chart_type(params, data)
        print(f"[Step 5] Chart type selected: {chart_type}")

        # Step 6: Format for visualization
        visualization = self.format_for_visualization(data, params, chart_type)
        print(f"[Step 6] Data formatted for visualization")


        return {
            "success": True,
            "parameters": params,
            "sql": sql,
            "visualization": visualization,
            "row_count": len(data)
        }

