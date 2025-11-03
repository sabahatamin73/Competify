"""
Pricing Intelligence Tool - Orchestrator-Ready
Designed to work with an AI orchestrator that parses user queries
"""
import re
import statistics
from typing import List, Dict, Optional, Any
from sqlalchemy import func
from database.db import SessionLocal
from models.product import Product


class PricingTool:
    """
    Modular pricing analysis tool for orchestrator

    Design Principles:
    1. Each method is independent and can be called by orchestrator
    2. Methods accept flexible parameters based on parsed query
    3. Returns structured data for dynamic visualization
    4. Stateless - no side effects
    """

    def __init__(self):
        self.db = SessionLocal()

    def close(self):
        """Close database connection"""
        self.db.close()

    # ==================== CORE CAPABILITIES ====================

    def get_capabilities(self) -> Dict[str, Any]:
        """
        Return what this tool can do - used by orchestrator
        """
        return {
            "tool_name": "pricing_intelligence",
            "description": "Analyze product pricing, find optimal price points, detect market patterns",
            "capabilities": [
                {
                    "name": "price_distribution",
                    "description": "Show how products are distributed across price ranges",
                    "parameters": ["category", "num_buckets", "min_price", "max_price"],
                    "visualizations": ["histogram", "bar_chart"]
                },
                {
                    "name": "price_vs_metric",
                    "description": "Analyze correlation between price and another metric (rating, reviews, etc.)",
                    "parameters": ["metric", "category", "show_outliers"],
                    "visualizations": ["scatter_plot", "correlation_matrix"]
                },
                {
                    "name": "competitive_positioning",
                    "description": "Show where products cluster in price-quality space",
                    "parameters": ["category", "price_ranges", "metric_ranges"],
                    "visualizations": ["heatmap", "2d_density"]
                },
                {
                    "name": "price_recommendation",
                    "description": "Get optimal pricing recommendation based on market data",
                    "parameters": ["category", "target_rating", "confidence_level"],
                    "visualizations": ["gauge", "recommendation_card"]
                },
                {
                    "name": "price_statistics",
                    "description": "Get statistical summary of prices",
                    "parameters": ["category", "groupby"],
                    "visualizations": ["stats_card", "box_plot"]
                },
                {
                    "name": "value_analysis",
                    "description": "Find best value products (high quality, reasonable price)",
                    "parameters": ["category", "top_n"],
                    "visualizations": ["ranked_list", "value_score_chart"]
                }
            ],
            "query_examples": [
                "What's the best price for wireless earbuds?",
                "Show me price distribution for products under $50",
                "Which products offer the best value?",
                "How does price correlate with ratings?",
                "Where do most competitors price their products?"
            ]
        }

    # ==================== DATA RETRIEVAL ====================

    def parse_price_to_usd(self, price_str: str) -> Optional[float]:
        """Parse price string and convert to USD"""
        if not price_str or price_str == 'N/A':
            return None

        cleaned = re.sub(r'[,$]', '', price_str)
        match = re.search(r'(\d+\.?\d*)', cleaned)

        if not match:
            return None

        try:
            value = float(match.group(1))

            # Currency conversion
            if 'PKR' in price_str or 'Rs' in price_str:
                return round(value / 278, 2)
            elif 'INR' in price_str:
                return round(value / 83, 2)
            elif 'EUR' in price_str:
                return round(value * 1.10, 2)
            elif 'GBP' in price_str:
                return round(value * 1.27, 2)
            else:
                return round(value, 2)
        except ValueError:
            return None

    def parse_rating(self, rating_str: str) -> Optional[float]:
        """Parse rating string to float"""
        if not rating_str or rating_str == 'N/A':
            return None

        match = re.search(r'(\d+\.?\d*)', rating_str)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                return None
        return None

    def get_products(
        self,
        category: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        min_rating: Optional[float] = None,
        max_rating: Optional[float] = None,
        limit: Optional[int] = None
    ) -> List[Dict]:
        """
        Flexible product retrieval with filters
        Orchestrator can pass any combination of filters
        """
        query = self.db.query(Product)

        if category:
            query = query.filter(Product.source == category)

        products = query.all()

        result = []
        for p in products:
            price_usd = self.parse_price_to_usd(p.price)
            rating = self.parse_rating(p.rating)

            # Apply filters
            if min_price and (not price_usd or price_usd < min_price):
                continue
            if max_price and (not price_usd or price_usd > max_price):
                continue
            if min_rating and (not rating or rating < min_rating):
                continue
            if max_rating and (not rating or rating > max_rating):
                continue

            if price_usd and price_usd > 0:
                result.append({
                    'id': p.id,
                    'name': p.name,
                    'price_original': p.price,
                    'price_usd': price_usd,
                    'rating': rating,
                    'reviews_count': int(p.reviews_count) if p.reviews_count and p.reviews_count != 'N/A' else 0,
                    'brand': p.brand,
                    'source': p.source,
                    'features_count': len(p.features) if p.features else 0
                })

        if limit:
            result = result[:limit]

        return result

    # ==================== ANALYSIS METHODS ====================

    def analyze_price_distribution(
        self,
        products: Optional[List[Dict]] = None,
        num_buckets: int = 5,
        **filters
    ) -> Dict[str, Any]:
        """
        Analyze how products are distributed across price ranges

        Returns data suitable for histogram, bar chart, or distribution plot
        """
        if products is None:
            products = self.get_products(**filters)

        if not products:
            return {"buckets": [], "total_products": 0}

        prices = [p['price_usd'] for p in products]
        min_price = min(prices)
        max_price = max(prices)
        bucket_size = (max_price - min_price) / num_buckets

        buckets = []
        for i in range(num_buckets):
            bucket_min = min_price + (i * bucket_size)
            bucket_max = min_price + ((i + 1) * bucket_size)

            products_in_bucket = [
                p for p in products
                if bucket_min <= p['price_usd'] < bucket_max or
                (i == num_buckets - 1 and p['price_usd'] == bucket_max)
            ]

            avg_rating = None
            if products_in_bucket:
                ratings = [p['rating'] for p in products_in_bucket if p['rating']]
                avg_rating = round(statistics.mean(ratings), 2) if ratings else None

            buckets.append({
                'range_label': f'${bucket_min:.2f} - ${bucket_max:.2f}',
                'min': round(bucket_min, 2),
                'max': round(bucket_max, 2),
                'count': len(products_in_bucket),
                'percentage': round((len(products_in_bucket) / len(products)) * 100, 1),
                'avg_rating': avg_rating,
                'products': [p['name'][:50] for p in products_in_bucket[:3]]  # Sample products
            })

        return {
            'buckets': buckets,
            'total_products': len(products),
            'visualization_type': 'histogram',
            'x_axis': 'price_range',
            'y_axis': 'product_count'
        }

    def analyze_price_vs_metric(
        self,
        metric: str = 'rating',
        products: Optional[List[Dict]] = None,
        show_outliers: bool = True,
        **filters
    ) -> Dict[str, Any]:
        """
        Analyze correlation between price and another metric

        Args:
            metric: 'rating', 'reviews', or custom metric
            show_outliers: Whether to include outlier products (ignored, kept for compatibility)

        Returns data suitable for scatter plot or correlation analysis
        """
        if products is None:
            products = self.get_products(**filters)

        if not products:
            return {"data_points": [], "correlation": None}

        # Filter products with the metric
        valid_products = [
            p for p in products
            if p.get(metric) or (metric == 'reviews' and p.get('reviews_count'))
        ]

        if len(valid_products) < 2:
            return {"data_points": [], "correlation": None}

        # Prepare data points
        data_points = []
        for p in valid_products:
            metric_value = p.get(metric) if metric != 'reviews' else p.get('reviews_count')
            data_points.append({
                'name': p['name'][:40],
                'price': p['price_usd'],
                'metric_value': metric_value,
                'metric_name': metric,
                'reviews': p['reviews_count'],
                'brand': p['brand']
            })

        # Calculate correlation
        prices = [p['price'] for p in data_points]
        metric_values = [p['metric_value'] for p in data_points]
        correlation = self._calculate_correlation(prices, metric_values)

        return {
            'data_points': data_points,
            'correlation': round(correlation, 3) if correlation else None,
            'visualization_type': 'scatter',
            'x_axis': 'price',
            'y_axis': metric,
            'bubble_size': 'reviews_count'
        }

    def analyze_competitive_positioning(
        self,
        price_ranges: Optional[List[Dict]] = None,
        metric_ranges: Optional[List[Dict]] = None,
        products: Optional[List[Dict]] = None,
        **filters
    ) -> Dict[str, Any]:
        """
        Show where products cluster in price-quality space

        Returns data suitable for heatmap visualization
        """
        if products is None:
            products = self.get_products(**filters)

        if not products:
            return {"heatmap_data": [], "price_ranges": [], "metric_ranges": []}

        # Default ranges if not provided
        if not price_ranges:
            price_ranges = [
                {'label': '<$20', 'min': 0, 'max': 20},
                {'label': '$20-40', 'min': 20, 'max': 40},
                {'label': '$40-60', 'min': 40, 'max': 60},
                {'label': '$60-100', 'min': 60, 'max': 100},
                {'label': '$100+', 'min': 100, 'max': float('inf')}
            ]

        if not metric_ranges:
            metric_ranges = [
                {'label': '4.5-5.0', 'min': 4.5, 'max': 5.0},
                {'label': '4.0-4.5', 'min': 4.0, 'max': 4.5},
                {'label': '3.5-4.0', 'min': 3.5, 'max': 4.0},
                {'label': '<3.5', 'min': 0, 'max': 3.5}
            ]

        heatmap_data = []
        max_count = 0

        for price_range in price_ranges:
            for metric_range in metric_ranges:
                count = sum(
                    1 for p in products
                    if (price_range['min'] <= p['price_usd'] < price_range['max'] and
                        p['rating'] and
                        metric_range['min'] <= p['rating'] < metric_range['max'])
                )

                max_count = max(max_count, count)

                heatmap_data.append({
                    'price_range': price_range['label'],
                    'metric_range': metric_range['label'],
                    'rating_range': metric_range['label'],  # Frontend compatibility
                    'count': count,
                    'percentage': 0  # Will be calculated after
                })

        # Calculate percentages
        total = len(products)
        for cell in heatmap_data:
            cell['percentage'] = round((cell['count'] / total) * 100, 1) if total > 0 else 0

        return {
            'heatmap_data': heatmap_data,
            'grid': heatmap_data,  # Frontend compatibility
            'price_ranges': [r['label'] for r in price_ranges],
            'metric_ranges': [r['label'] for r in metric_ranges],
            'rating_ranges': [r['label'] for r in metric_ranges],  # Frontend compatibility
            'max_count': max_count,
            'visualization_type': 'heatmap',
            'x_axis': 'price_ranges',
            'y_axis': 'rating_ranges'
        }

    def get_price_recommendation(
        self,
        products: Optional[List[Dict]] = None,
        target_rating: float = 4.0,
        **filters
    ) -> Dict[str, Any]:
        """
        Get optimal pricing recommendation

        Returns recommendation with confidence and reasoning
        """
        if products is None:
            products = self.get_products(**filters)

        if not products:
            return {"recommended_price": None, "confidence": "low", "reasoning": "No data available"}

        # Filter quality products
        quality_products = [p for p in products if p['rating'] and p['rating'] >= target_rating]

        if not quality_products:
            return {
                "recommended_price": None,
                "confidence": "low",
                "reasoning": f"No products found with rating >= {target_rating}"
            }

        # Calculate value scores
        for p in quality_products:
            review_weight = min(p['reviews_count'] / 10000, 1.0) if p['reviews_count'] > 0 else 0.1
            p['value_score'] = (p['rating'] / p['price_usd']) * (1 + review_weight)

        # Sort by value score
        quality_products.sort(key=lambda x: x['value_score'], reverse=True)

        # Top 20%
        top_performers = quality_products[:max(1, len(quality_products) // 5)]

        # Recommended price
        top_prices = [p['price_usd'] for p in top_performers]
        recommended_price = statistics.median(top_prices)

        # Confidence
        if len(quality_products) >= 10:
            confidence = "high"
        elif len(quality_products) >= 5:
            confidence = "medium"
        else:
            confidence = "low"

        best_value = top_performers[0]

        return {
            "recommended_price": round(recommended_price, 2),
            "recommended_range": {
                "min": round(min(top_prices), 2),
                "max": round(max(top_prices), 2)
            },
            "confidence": confidence,
            "reasoning": f"Based on {len(quality_products)} products with rating >= {target_rating}. Top value: {best_value['name'][:50]} at ${best_value['price_usd']:.2f}",
            "best_value_example": {
                "name": best_value['name'],
                "price": best_value['price_usd'],
                "rating": best_value['rating'],
                "reviews": best_value['reviews_count']
            },
            "visualization_type": "recommendation_card"
        }

    def get_price_statistics(
        self,
        products: Optional[List[Dict]] = None,
        groupby: Optional[str] = None,
        **filters
    ) -> Dict[str, Any]:
        """
        Get statistical summary of prices

        Args:
            groupby: Optional field to group by ('brand', 'source', etc.)
        """
        if products is None:
            products = self.get_products(**filters)

        if not products:
            return {"statistics": {}, "groups": []}

        def calc_stats(product_list):
            prices = [p['price_usd'] for p in product_list]
            return {
                'count': len(prices),
                'min': round(min(prices), 2),
                'max': round(max(prices), 2),
                'mean': round(statistics.mean(prices), 2),
                'median': round(statistics.median(prices), 2),
                'std_dev': round(statistics.stdev(prices), 2) if len(prices) > 1 else 0
            }

        if groupby and groupby in ['brand', 'source']:
            # Group by field
            groups = {}
            for p in products:
                key = p.get(groupby, 'Unknown')
                if key not in groups:
                    groups[key] = []
                groups[key].append(p)

            group_stats = []
            for key, group_products in groups.items():
                stats = calc_stats(group_products)
                stats['group'] = key
                group_stats.append(stats)

            return {
                'statistics': calc_stats(products),
                'groups': group_stats,
                'grouped_by': groupby,
                'visualization_type': 'grouped_bar_chart'
            }
        else:
            return {
                'statistics': calc_stats(products),
                'visualization_type': 'stats_card'
            }

    def find_best_value(
        self,
        products: Optional[List[Dict]] = None,
        top_n: int = 10,
        **filters
    ) -> Dict[str, Any]:
        """
        Find products with best value (high quality, good price)

        Returns ranked list of products
        """
        if products is None:
            products = self.get_products(**filters)

        if not products:
            return {"value_products": []}

        # Calculate value scores
        for p in products:
            if p['rating']:
                review_weight = min(p['reviews_count'] / 10000, 1.0) if p['reviews_count'] > 0 else 0.1
                p['value_score'] = (p['rating'] / p['price_usd']) * (1 + review_weight)
            else:
                p['value_score'] = 0

        # Sort by value score
        products.sort(key=lambda x: x['value_score'], reverse=True)

        top_products = products[:top_n]

        return {
            'value_products': [
                {
                    'rank': i + 1,
                    'name': p['name'],
                    'price': p['price_usd'],
                    'rating': p['rating'],
                    'reviews': p['reviews_count'],
                    'reviews_count': p['reviews_count'],  # Frontend compatibility
                    'value_score': round(p['value_score'], 3),
                    'brand': p['brand']
                }
                for i, p in enumerate(top_products)
            ],
            'visualization_type': 'ranked_list'
        }

    # ==================== HELPER METHODS ====================

    def _calculate_correlation(self, x: List[float], y: List[float]) -> Optional[float]:
        """Calculate Pearson correlation coefficient"""
        if len(x) != len(y) or len(x) < 2:
            return None

        n = len(x)
        mean_x = statistics.mean(x)
        mean_y = statistics.mean(y)

        numerator = sum((x[i] - mean_x) * (y[i] - mean_y) for i in range(n))
        denominator_x = sum((x[i] - mean_x) ** 2 for i in range(n))
        denominator_y = sum((y[i] - mean_y) ** 2 for i in range(n))

        if denominator_x == 0 or denominator_y == 0:
            return None

        denominator = (denominator_x * denominator_y) ** 0.5
        return numerator / denominator


# ==================== ORCHESTRATOR INTERFACE ====================

def execute_pricing_analysis(
    analysis_type: str,
    parameters: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Main entry point for orchestrator

    Args:
        analysis_type: One of the capability names
        parameters: Dict of parameters parsed from user query

    Returns:
        Structured data ready for visualization
    """
    tool = PricingTool()

    try:
        # Clean up parameters - remove invalid category if it's a generic one
        if 'category' in parameters and parameters['category'] in ['electronics', 'products', 'items', 'general']:
            del parameters['category']

        if analysis_type == "price_distribution":
            return tool.analyze_price_distribution(**parameters)

        elif analysis_type == "price_vs_metric":
            return tool.analyze_price_vs_metric(**parameters)

        elif analysis_type == "competitive_positioning":
            return tool.analyze_competitive_positioning(**parameters)

        elif analysis_type == "price_recommendation":
            return tool.get_price_recommendation(**parameters)

        elif analysis_type == "price_statistics":
            return tool.get_price_statistics(**parameters)

        elif analysis_type == "value_analysis":
            return tool.find_best_value(**parameters)

        else:
            return {
                "error": f"Unknown analysis type: {analysis_type}",
                "available_types": tool.get_capabilities()['capabilities']
            }

    finally:
        tool.close()
