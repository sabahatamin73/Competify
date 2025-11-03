
# """
# Conversational Pipeline - Handles text-based conversational queries
# Part of Pipeline 2 architecture
# """
# import json
# import os
# import re
# from typing import Dict, Any, Optional
# from openai import OpenAI
# import psycopg2
# from psycopg2.extras import RealDictCursor


# class ConversationalPipeline:
#     """
#     Handles conversational queries that need text-based responses:
#     1. Query understanding and context extraction
#     2. Information retrieval from database
#     3. Response generation with natural language
#     """

#     def __init__(self, client: OpenAI, models: list, supabase_connection):
#         """
#         Initialize with LLM client and Supabase connection

#         Args:
#             client: OpenAI client (or OpenRouter client)
#             models: List of model names to try in order
#             supabase_connection: SupabaseConnection instance
#         """
#         self.client = client
#         self.models = models
#         self.supabase = supabase_connection

#         # Get Supabase PostgreSQL connection string for complex queries
#         self.supabase_pg_connection = os.getenv("SUPABASE_DATABASE_URL")

#     def extract_information_need(self, user_query: str) -> Dict[str, Any]:
#         """
#         Extract what information the user is asking for

#         Uses LLM: Yes
#         """
#         system_prompt = """You are a conversational assistant for an e-commerce product database.
# Analyze the user's question and extract what information they need.

# Available database schema:
# - Table: products
# - Columns: id, product_id, name, price (TEXT), rating, reviews_count, brand, source, url, image_url, availability, features, description, specifications, prime, sponsored, free_shipping, shop_name

# Return JSON:
# {
#   "information_type": "product_list|product_details|comparison|recommendation|general_info",
#   "entities": ["entity1", "entity2"],
#   "filters": {},
#   "price_range": {"min": null, "max": null},
#   "rating_min": null,
#   "limit": 10,
#   "question_type": "what|how_many|which|describe|explain|list"
# }

# IMPORTANT: For price ranges, extract min and max values separately.

# Examples:
# - "show me products between $10 and $20" -> {"information_type": "product_list", "price_range": {"min": 10, "max": 20}, "limit": 10}
# - "find earbuds under $50" -> {"information_type": "product_list", "filters": {"name": "earbuds"}, "price_range": {"min": null, "max": 50}}
# - "products with rating above 4.5" -> {"information_type": "product_list", "rating_min": 4.5}
# - "Tell me about Samsung Galaxy earbuds" -> {"information_type": "product_details", "entities": ["Samsung Galaxy earbuds"], "filters": {"name": "Samsung Galaxy"}}
# """

#         user_prompt = f"Extract information need from: {user_query}"

#         for model in self.models:
#             try:
#                 response = self.client.chat.completions.create(
#                     model=model,
#                     messages=[
#                         {"role": "system", "content": system_prompt},
#                         {"role": "user", "content": user_prompt}
#                     ],
#                     temperature=0.3,
#                     response_format={"type": "json_object"}
#                 )
#                 result = json.loads(response.choices[0].message.content)
#                 return result
#             except Exception as e:
#                 print(f"Model {model} failed: {e}")
#                 continue

#         # Fallback
#         return {
#             "information_type": "general_info",
#             "entities": [],
#             "filters": {},
#             "question_type": "what"
#         }

#     def retrieve_data(self, information_need: Dict[str, Any]) -> Dict[str, Any]:
#         """
#         Retrieve relevant data from database based on information need
#         Uses SQL for complex filters (price ranges, etc.)

#         Uses LLM: No (database query)
#         """
#         if not self.supabase_pg_connection:
#             return {"success": False, "error": "Database connection not configured"}

#         try:
#             # Generate SQL query based on information need
#             sql = self._generate_filter_sql(information_need)
#             print(f"[ConversationalPipeline] Generated SQL: {sql}")

#             # Execute query
#             conn = psycopg2.connect(self.supabase_pg_connection)
#             cursor = conn.cursor(cursor_factory=RealDictCursor)
#             cursor.execute(sql)
#             results = cursor.fetchall()

#             # Clean price data
#             cleaned_data = []
#             for row in results:
#                 row_dict = dict(row)
#                 if 'price' in row_dict and row_dict['price']:
#                     row_dict['price_numeric'] = self._parse_price(row_dict['price'])
#                 cleaned_data.append(row_dict)

#             cursor.close()
#             conn.close()

#             return {
#                 "success": True,
#                 "data": cleaned_data,
#                 "count": len(cleaned_data)
#             }
#         except Exception as e:
#             print(f"[ConversationalPipeline] Error retrieving data: {e}")
#             return {"success": False, "error": str(e)}

#     def _generate_filter_sql(self, information_need: Dict[str, Any]) -> str:
#         """Generate SQL query based on extracted information need"""
#         where_clauses = []

#         # Price range filter
#         price_range = information_need.get("price_range", {})
#         if price_range:
#             min_price = price_range.get("min")
#             max_price = price_range.get("max")

#             if min_price is not None and max_price is not None:
#                 where_clauses.append(
#                     f"CAST(REGEXP_REPLACE(price, '[^0-9.]', '', 'g') AS FLOAT) BETWEEN {min_price} AND {max_price}"
#                 )
#             elif min_price is not None:
#                 where_clauses.append(
#                     f"CAST(REGEXP_REPLACE(price, '[^0-9.]', '', 'g') AS FLOAT) >= {min_price}"
#                 )
#             elif max_price is not None:
#                 where_clauses.append(
#                     f"CAST(REGEXP_REPLACE(price, '[^0-9.]', '', 'g') AS FLOAT) <= {max_price}"
#                 )

#         # Rating filter
#         rating_min = information_need.get("rating_min")
#         if rating_min is not None:
#             where_clauses.append(f"rating >= {rating_min}")

#         # Name/text filters
#         filters = information_need.get("filters", {})
#         for column, value in filters.items():
#             if column == "name":
#                 where_clauses.append(f"name ILIKE '%{value}%'")
#             else:
#                 where_clauses.append(f"{column} = '{value}'")

#         # Build full query
#         where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"
#         limit = information_need.get("limit", 10)

#         sql = f"""
#         SELECT id, name, price, rating, reviews_count, brand, source, url, image_url
#         FROM products
#         WHERE {where_sql}
#         ORDER BY rating DESC, reviews_count DESC
#         LIMIT {limit}
#         """

#         return sql

#     def _parse_price(self, price_str) -> Optional[float]:
#         """Parse price string to float number"""
#         if price_str is None:
#             return None

#         if isinstance(price_str, (int, float)):
#             return float(price_str)

#         # Convert to string and clean
#         price_str = str(price_str)

#         # Remove currency symbols and text
#         price_str = re.sub(r'[A-Z]{3}\s*', '', price_str)  # Remove PKR, USD, etc.
#         price_str = re.sub(r'[$€£¥₹]', '', price_str)      # Remove currency symbols
#         price_str = price_str.replace(',', '')  # Remove commas
#         price_str = price_str.strip()

#         try:
#             return float(price_str)
#         except (ValueError, TypeError):
#             return None

#     def generate_response(self, user_query: str, information_need: Dict[str, Any], data: list) -> str:
#         """
#         Generate natural language response based on retrieved data

#         Uses LLM: Yes
#         """
#         system_prompt = """You are a helpful e-commerce assistant. Answer user questions based on the product data provided.

# Guidelines:
# - Be concise and informative
# - Highlight key information (price, rating, features)
# - Use natural, conversational language
# - If no data found, politely explain
# - Format prices with currency symbols
# - Include product counts when relevant"""

#         # Prepare data summary for LLM
#         data_summary = json.dumps(data[:10], indent=2) if data else "No products found"

#         user_prompt = f"""
# User question: {user_query}

# Information need: {json.dumps(information_need, indent=2)}

# Available data ({len(data)} products found):
# {data_summary}

# Generate a helpful response to the user's question.
# """

#         for model in self.models:
#             try:
#                 response = self.client.chat.completions.create(
#                     model=model,
#                     messages=[
#                         {"role": "system", "content": system_prompt},
#                         {"role": "user", "content": user_prompt}
#                     ],
#                     temperature=0.7
#                 )
#                 return response.choices[0].message.content
#             except Exception as e:
#                 print(f"Model {model} failed: {e}")
#                 continue

#         # Fallback response
#         if data:
#             return f"I found {len(data)} products matching your query."
#         else:
#             return "I couldn't find any products matching your query."

#     def process(self, user_query: str) -> Dict[str, Any]:
#         """
#         Main conversational pipeline execution

#         Args:
#             user_query: The user's natural language query

#         Returns:
#             Dict with success status and conversational response
#         """
#         print(f"\n[ConversationalPipeline] Processing query: {user_query}")

#         # Check Supabase connection first
#         if not self.supabase.client:
#             return {
#                 "success": False,
#                 "error": "Supabase connection failed. Check backend logs for details."
#             }

#         # Step 1: Extract information need
#         information_need = self.extract_information_need(user_query)
#         print(f"[Step 1] Information need extracted: {information_need}")

#         # Step 2: Retrieve data
#         data_result = self.retrieve_data(information_need)
#         if not data_result.get("success"):
#             return {
#                 "success": False,
#                 "error": data_result.get("error", "Data retrieval failed")
#             }

#         data = data_result.get("data", [])
#         print(f"[Step 2] Data retrieved: {len(data)} records")

#         # Step 3: Generate response
#         response_text = self.generate_response(user_query, information_need, data)
#         print(f"[Step 3] Response generated")

#         return {
#             "success": True,
#             "response": response_text,
#             "information_need": information_need,
#             "data_count": len(data),
#             "products": data  # Include product list for frontend display
#         }
