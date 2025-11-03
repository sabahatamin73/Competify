"""
Pipeline 2 Orchestrator - Routes queries to appropriate sub-pipelines
Main orchestrator that detects intent and delegates to:
- VisualPipeline: For chart/graph generation
- ConversationalPipeline: For text-based responses
"""
import os
import json
from typing import Dict, Any
from openai import OpenAI
from dotenv import load_dotenv
from supabase_connection import SupabaseConnection
from visual_pipeline import VisualPipeline
from conversational_pipeline import ConversationalPipeline

load_dotenv()


class Pipeline2Orchestrator:
    """
    Main orchestrator that:
    1. Detects intent (visual vs conversational)
    2. Routes to appropriate sub-pipeline
    """

    def __init__(self):
        # Reload environment variables
        load_dotenv()

        # Initialize Supabase connection
        self.supabase = SupabaseConnection()

        if not self.supabase.client:
            print("WARNING: Supabase client not initialized")
            print(f"URL exists: {bool(self.supabase.supabase_url)}")
            print(f"Key exists: {bool(self.supabase.supabase_key)}")

        # Initialize LLM client (prioritize OpenAI GPT for better quality)
        openai_key = os.getenv("OPENAI_API_KEY")
        openrouter_key = os.getenv("OPENROUTER_API_KEY")

        if openai_key:
            # Use paid OpenAI API for better quality
            self.client = OpenAI(api_key=openai_key)
            self.models = ["gpt-4o-mini"]
            print("[Pipeline2] Using OpenAI GPT API")
        elif openrouter_key:
            # Fallback to OpenRouter free models
            self.client = OpenAI(
                api_key=openrouter_key,
                base_url="https://openrouter.ai/api/v1"
            )
            self.models = [
                "meta-llama/llama-3.2-3b-instruct:free",
                "qwen/qwen-2-7b-instruct:free",
                "microsoft/phi-3-mini-128k-instruct:free",
                "google/gemini-2.0-flash-exp:free",
            ]
            print("[Pipeline2] Using OpenRouter free models")
        else:
            raise ValueError("No API key configured. Please set OPENAI_API_KEY or OPENROUTER_API_KEY in .env")

        # Initialize sub-pipelines
        self.visual_pipeline = VisualPipeline(self.client, self.models, self.supabase)
        self.conversational_pipeline = ConversationalPipeline(self.client, self.models, self.supabase)

    def detect_intent(self, user_query: str) -> str:
        """
        Detect if query is 'visual' or 'conversational'

        Uses LLM: Yes (tries models in order)
        """
        system_prompt = """You are an intent classifier. Determine if the user wants:
- "visual": Charts, graphs, plots, product displays that can be visualized
- "conversational": Pure text answers to questions (counts, descriptions, explanations)

CRITICAL RULES - VISUALIZATION-FIRST APPROACH:
1. If user says "show me", "display", "find", "list" + PRODUCTS → ALWAYS visual
2. If user wants to FILTER/VIEW products (price ranges, ratings, etc.) → visual
3. If user wants a CHART, GRAPH, PLOT, or RELATIONSHIP → visual
4. If user wants AGGREGATION (avg/count per brand/source) → visual
5. ONLY use conversational for pure Q&A without visualization:
   - "how many products?" (just a number)
   - "what brands are available?" (just text list)
   - "tell me about product X" (description)

Return ONLY valid JSON: {"intent": "visual"} or {"intent": "conversational"}

Examples (learn from these):
Query: "show me products between $10 and $20"
Answer: {"intent": "visual"}

Query: "find earbuds with rating above 4.5"
Answer: {"intent": "visual"}

Query: "products under $50"
Answer: {"intent": "visual"}

Query: "display wireless earbuds"
Answer: {"intent": "visual"}

Query: "show me the relationship between price and rating"
Answer: {"intent": "visual"}

Query: "what's the average price per brand"
Answer: {"intent": "visual"}

Query: "count products by source"
Answer: {"intent": "visual"}

Query: "plot price vs rating"
Answer: {"intent": "visual"}

Query: "how many products are in the database?"
Answer: {"intent": "conversational"}

Query: "what brands do you have?"
Answer: {"intent": "conversational"}

Query: "tell me about the Sony WH-1000XM4"
Answer: {"intent": "conversational"}"""

        user_prompt = f"""Query: "{user_query}"
Answer:"""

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
                return result.get("intent", "visual")
            except:
                continue

        # Default to visual
        return "visual"

    def process_query(self, user_query: str) -> Dict[str, Any]:
        """
        Main pipeline execution
        1. Detect intent
        2. Route to appropriate sub-pipeline
        """
        print(f"\n[Pipeline2] Processing query: {user_query}")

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

        # Step 1: Detect intent
        intent = self.detect_intent(user_query)
        print(f"[Step 1] Intent detected: {intent}")

        # Step 2: Route to appropriate sub-pipeline
        if intent == "visual":
            result = self.visual_pipeline.process(user_query)
            # Add intent to result
            result["intent"] = intent
            return result
        elif intent == "conversational":
            result = self.conversational_pipeline.process(user_query)
            # Add intent to result
            result["intent"] = intent
            return result
        else:
            return {
                "success": False,
                "error": f"Unknown intent: {intent}",
                "intent": intent
            }


def test_pipeline():
    """Test the pipeline"""
    pipeline = Pipeline2Orchestrator()

    test_queries = [
        "Show me product count by source",
        "What's the average price per category?",
        "Display rating distribution by brand"
    ]

    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"Testing: {query}")
        print('='*60)
        result = pipeline.process_query(query)
        print(f"\nResult: {json.dumps(result, indent=2)}")


if __name__ == "__main__":
    test_pipeline()
