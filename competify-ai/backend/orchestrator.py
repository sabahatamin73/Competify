"""
Competify.AI Orchestrator - LLM-Powered Query Router
Intelligently parses user queries and routes to appropriate tools
"""
import os
import re
import json
from typing import Dict, Any, List, Optional
from openai import OpenAI
from dotenv import load_dotenv
from tools.pricing_tool import PricingTool, execute_pricing_analysis
from tools.feature_extraction import FeatureExtractionTool


load_dotenv()


class Orchestrator:
    """
    Main orchestration engine powered by LLM for intelligent query parsing
    """

    def __init__(self, use_llm: bool = True):
        self.tool_registry = {
            "pricing": PricingTool,
            "feature_extraction": FeatureExtractionTool    

        }
        self.use_llm = use_llm

        # Use OpenRouter if OPENROUTER_API_KEY is set, otherwise fallback to OpenAI
        if use_llm:
            openrouter_key = os.getenv("OPENROUTER_API_KEY")
            if openrouter_key:
                self.client = OpenAI(
                    api_key=openrouter_key,
                    base_url="https://openrouter.ai/api/v1"
                )
                # Multiple free models to try in order (best to good)
                self.models = [
                    "meta-llama/llama-3.2-3b-instruct:free",      # Meta's fast model
                    "qwen/qwen-2-7b-instruct:free",               # Alibaba's model
                    "microsoft/phi-3-mini-128k-instruct:free",    # Microsoft's model
                    "google/gemini-2.0-flash-exp:free",           # Google's model
                ]
                self.current_model_index = 0
            else:
                self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
                self.models = ["gpt-4o-mini"]
                self.current_model_index = 0
        else:
            self.client = None
            self.models = None
            self.current_model_index = 0

    def get_all_capabilities(self) -> Dict[str, Any]:
        """Get capabilities from all registered tools"""
        capabilities = {}

        for tool_name, tool_class in self.tool_registry.items():
            tool = tool_class()
            capabilities[tool_name] = tool.get_capabilities()
            tool.close()

        return capabilities

    def parse_query_with_llm(self, user_query: str) -> Dict[str, Any]:
        """
        Use LLM to parse user query and extract intent, tool, and parameters
        """
        capabilities = self.get_all_capabilities()

        system_prompt = """You are a query parser for Competify.AI, a competitive intelligence platform.
Your job is to understand user queries and determine:
1. Which tool to use
2. Which analysis type within that tool
3. What parameters to extract from the query
4. Confidence level (0.0 to 1.0)

Analysis Type Selection Guide:
- value_analysis: For "best value", "top products", "best deal", "which products to buy", "recommended products"
- price_vs_metric: For "scatter plot", "correlation", "price vs rating", "relationship", "compare", "plot"
- price_distribution: For "distribution", "histogram", "price ranges", "breakdown"
- competitive_positioning: For "heatmap", "positioning", "clusters", "market map"
- price_recommendation: For "optimal price", "what should I charge", "pricing recommendation"
- price_statistics: For "statistics", "average", "median", "stats", "summary"


Feature Extraction Analysis Type Guide:
- win_features: "successful products", "common features in best products", "why top products win"
- loss_features: "negative reviews", "why products fail", "features customers hate"
- compare_features: "compare good vs bad", "differentiating features", "contrast features"


Return ONLY valid JSON, no other text."""

        user_prompt = f"""Parse this user query:

Query: "{user_query}"

Available Tools and Capabilities:
{json.dumps(capabilities, indent=2)}

Extract and return JSON in this exact format:
{{
  "tool": "pricing",
  "analysis_type": "price_distribution",
  "parameters": {{"max_price": 50, "num_buckets": 8}},
  "confidence": 0.95
}}

Rules:
- tool must be one of: {list(capabilities.keys())}
- analysis_type must match a capability name from the chosen tool
- parameters should be extracted from the query (prices, ratings, counts, top_n, etc.)
- DO NOT add 'category' parameter unless explicitly mentioned in the query
- confidence should reflect how well you understood the query
- If you cannot understand, set tool to null and confidence to 0.0
"""

        # Try each model in the list until one works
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

                parsed = json.loads(response.choices[0].message.content)

                # Add visualization suggestion
                if parsed.get("analysis_type"):
                    parsed["visualization_suggestion"] = self._suggest_visualization(parsed["analysis_type"])

                return parsed

            except Exception as e:
                # Only print error on last model attempt
                if model == self.models[-1]:
                    print(f"All LLM models failed. Last error: {e}")
                continue

        # All models failed, fallback to rule-based parsing
        return self.parse_query_rule_based(user_query)

    def parse_query_rule_based(self, user_query: str) -> Dict[str, Any]:
        """
        Fallback rule-based parsing using keyword matching
        """
        query_lower = user_query.lower()

        # Extract numeric parameters
        numbers = re.findall(r'\$?(\d+(?:\.\d+)?)', user_query)

        # Determine tool and analysis type
        # Check for value analysis first (before requiring "price" keyword)
        if any(word in query_lower for word in ['value', 'best deal', 'bang for buck', 'worth', 'affordable', 'budget', 'best value', 'top product', 'best product', 'good deal']):
            tool = "pricing"
            analysis_type = "value_analysis"
            parameters = {"top_n": int(numbers[0]) if numbers else 10}

            return {
                "tool": tool,
                "analysis_type": analysis_type,
                "parameters": parameters,
                "confidence": 0.8,
                "visualization_suggestion": self._suggest_visualization(analysis_type)
            }

        elif any(word in query_lower for word in ['price', 'cost', 'pricing', 'expensive', 'cheap', 'dollar', 'product', 'stat', 'correlat', 'heatmap', 'positioning', 'scatter', 'plot', 'chart', 'rating', 'review']):
            tool = "pricing"

            # Determine specific analysis
            if any(word in query_lower for word in ['recommend', 'best price', 'optimal', 'should i']):
                analysis_type = "price_recommendation"
                parameters = {}

            elif any(word in query_lower for word in ['distribution', 'histogram', 'spread', 'breakdown']):
                analysis_type = "price_distribution"
                parameters = {"num_buckets": 8}

            elif any(word in query_lower for word in ['scatter', 'scatter plot', 'scatterplot', 'plot', 'correlat', 'correlation', 'relationship', 'vs', 'versus', 'against', 'compare']):
                if 'rating' in query_lower:
                    analysis_type = "price_vs_metric"
                    parameters = {"metric": "rating"}
                elif 'review' in query_lower:
                    analysis_type = "price_vs_metric"
                    parameters = {"metric": "reviews"}
                else:
                    # Default to rating for scatter plots
                    analysis_type = "price_vs_metric"
                    parameters = {"metric": "rating"}

            elif any(word in query_lower for word in ['cluster', 'heatmap', 'heat map', 'positioning', 'competitive']):
                analysis_type = "competitive_positioning"
                parameters = {}

            elif any(word in query_lower for word in ['stats', 'statistics', 'summary', 'average', 'median']):
                analysis_type = "price_statistics"
                parameters = {}

            else:
                # Default to recommendation
                analysis_type = "price_recommendation"
                parameters = {}

            # Extract price filters
            if 'under' in query_lower or 'below' in query_lower:
                if numbers:
                    parameters['max_price'] = float(numbers[0])

            if 'above' in query_lower or 'over' in query_lower:
                if numbers:
                    parameters['min_price'] = float(numbers[0])

            # Extract rating filters
            if 'rating' in query_lower and 'above' in query_lower:
                rating_numbers = re.findall(r'(\d+(?:\.\d+)?)\s*(?:star|rating)', query_lower)
                if rating_numbers:
                    parameters['min_rating'] = float(rating_numbers[0])

            return {
                "tool": tool,
                "analysis_type": analysis_type,
                "parameters": parameters,
                "confidence": 0.8,  # Will be calculated by LLM in future
                "visualization_suggestion": self._suggest_visualization(analysis_type)
            }

        else:
            # Unknown intent
            return {
                "tool": None,
                "analysis_type": None,
                "parameters": {},
                "confidence": 0.0,
                "error": "Could not understand query"
            }

    def _suggest_visualization(self, analysis_type: str) -> str:
        """Suggest visualization based on analysis type"""
        viz_map = {
            "price_distribution": "histogram",
            "price_vs_metric": "scatter",
            "competitive_positioning": "heatmap",
            "price_recommendation": "recommendation_card",
            "price_statistics": "stats_card",
            "value_analysis": "ranked_list"
        }
        return viz_map.get(analysis_type, "default")

    def parse_query(self, user_query: str) -> Dict[str, Any]:
        """
        Main parse method - uses LLM if enabled, otherwise falls back to rules
        """
        if self.use_llm and self.client:
            return self.parse_query_with_llm(user_query)
        else:
            return self.parse_query_rule_based(user_query)

    def execute(self, user_query: str) -> Dict[str, Any]:
        """
        Main execution method

        Args:
            user_query: Natural language query from user

        Returns:
            Structured data ready for visualization
        """
        # Parse query
        parsed = self.parse_query(user_query)

        if not parsed["tool"]:
            return {
                "success": False,
                "error": "Could not understand your query",
                "suggestion": "Try asking about pricing, e.g., 'What's the best price for wireless earbuds?'"
            }

        # Execute tool
        if parsed["tool"] == "pricing":
            result = execute_pricing_analysis(
                parsed["analysis_type"],
                parsed["parameters"]
            )

            return {
                "success": True,
                "query": user_query,
                "tool_used": "pricing_intelligence",
                "analysis_performed": parsed["analysis_type"],
                "confidence": parsed["confidence"],
                "data": result,
                "visualization_hint": parsed["visualization_suggestion"]
            }

        elif parsed["tool"] == "feature_extraction":
            tool = FeatureExtractionTool()
            from database import get_db  # your DB dependency
            db = get_db()                # open session

            result = tool.run(
                parsed["analysis_type"],
                parsed["parameters"],
                db
            )

            db.close()

            return {
                "success": True,
                "tool_used": "feature_extraction",
                "analysis_performed": parsed["analysis_type"],
                "data": result,
                "confidence": parsed["confidence"]
            }

        else:
            return {
                "success": False,
                "error": f"Tool '{parsed['tool']}' not yet implemented"
            }


# ==================== API ENDPOINT EXAMPLE ====================

def orchestrate_query(query: str) -> Dict[str, Any]:
    """
    Main entry point for orchestrator

    This will be called by your FastAPI endpoint
    """
    orchestrator = Orchestrator()
    result = orchestrator.execute(query)
    return result


# ==================== TESTING ====================

if __name__ == "__main__":
    """Test the orchestrator with various queries"""

    test_queries = [
        "What's the best price for wireless earbuds?",
        "Show me price distribution for products under $50",
        "Which products offer the best value?",
        "How does price correlate with ratings?",
        "Show me a heatmap of competitive positioning",
        "What are the price statistics?",
        "Find top 5 best value products"
    ]

    print("\n" + "="*80)
    print("ORCHESTRATOR TEST")
    print("="*80 + "\n")

    orchestrator = Orchestrator()

    for query in test_queries:
        print(f"Query: {query}")
        result = orchestrator.execute(query)

        if result["success"]:
            print(f"  Tool: {result['tool_used']}")
            print(f"  Analysis: {result['analysis_performed']}")
            print(f"  Visualization: {result['visualization_hint']}")
            print(f"  Confidence: {result['confidence']}")

            # Show some data
            if 'recommended_price' in result['data']:
                print(f"  Result: Recommended ${result['data']['recommended_price']}")
            elif 'buckets' in result['data']:
                print(f"  Result: {len(result['data']['buckets'])} price buckets")
            elif 'value_products' in result['data']:
                print(f"  Result: {len(result['data']['value_products'])} products")

        else:
            print(f"  Error: {result['error']}")

        print()

