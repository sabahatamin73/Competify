"""
Pricing Intelligence Tool for Competitive Analysis
Analyzes product pricing, ratings, and provides recommendations
"""
import re
import statistics
from typing import List, Dict, Optional
from sqlalchemy import func
from database.db import SessionLocal
from models.product import Product


class PricingIntelligence:
    """Pricing intelligence and competitive analysis tool"""

    def __init__(self):
        self.db = SessionLocal()

    def close(self):
        """Close database connection"""
        self.db.close()

    def parse_price_to_usd(self, price_str: str) -> Optional[float]:
        """
        Parse price string and convert to USD
        Handles multiple currencies with approximate conversion rates
        """
        if not price_str or price_str == 'N/A':
            return None

        # Extract numeric value
        cleaned = re.sub(r'[,$]', '', price_str)
        match = re.search(r'(\d+\.?\d*)', cleaned)

        if not match:
            return None

        try:
            value = float(match.group(1))

            # Currency conversion (approximate rates)
            if 'PKR' in price_str or 'Rs' in price_str:
                # Pakistani Rupee to USD (1 USD = ~278 PKR)
                return round(value / 278, 2)
            elif 'INR' in price_str:
                # Indian Rupee to USD (1 USD = ~83 INR)
                return round(value / 83, 2)
            elif 'EUR' in price_str:
                # Euro to USD (1 EUR = ~1.10 USD)
                return round(value * 1.10, 2)
            elif 'GBP' in price_str:
                # British Pound to USD (1 GBP = ~1.27 USD)
                return round(value * 1.27, 2)
            else:
                # Assume USD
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

    def get_all_products_with_prices(self, category: Optional[str] = None) -> List[Dict]:
        """Get all products with valid prices"""
        query = self.db.query(Product)

        if category:
            query = query.filter(Product.source == category)

        products = query.all()

        result = []
        for p in products:
            price_usd = self.parse_price_to_usd(p.price)
            rating = self.parse_rating(p.rating)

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

        return result

    def calculate_price_stats(self, products: List[Dict]) -> Dict:
        """Calculate price range statistics"""
        if not products:
            return {
                'min': 0,
                'max': 0,
                'avg': 0,
                'median': 0,
                'count': 0
            }

        prices = [p['price_usd'] for p in products]

        return {
            'min': round(min(prices), 2),
            'max': round(max(prices), 2),
            'avg': round(statistics.mean(prices), 2),
            'median': round(statistics.median(prices), 2),
            'count': len(prices),
            'std_dev': round(statistics.stdev(prices), 2) if len(prices) > 1 else 0
        }

    def create_price_buckets(self, products: List[Dict], num_buckets: int = 5) -> List[Dict]:
        """Create price distribution buckets"""
        if not products:
            return []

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
                'range': f'${bucket_min:.2f} - ${bucket_max:.2f}',
                'min': round(bucket_min, 2),
                'max': round(bucket_max, 2),
                'count': len(products_in_bucket),
                'percentage': round((len(products_in_bucket) / len(products)) * 100, 1),
                'avg_rating': avg_rating,
                'products': len(products_in_bucket)
            })

        return buckets

    def analyze_price_vs_rating(self, products: List[Dict]) -> Dict:
        """Analyze correlation between price and rating"""
        products_with_ratings = [
            p for p in products
            if p['rating'] is not None
        ]

        if len(products_with_ratings) < 2:
            return {
                'correlation': None,
                'insight': 'Not enough data for correlation analysis',
                'avg_rating_by_price': []
            }

        # Calculate correlation coefficient
        prices = [p['price_usd'] for p in products_with_ratings]
        ratings = [p['rating'] for p in products_with_ratings]

        correlation = self._calculate_correlation(prices, ratings)

        # Group by price ranges for better insight
        price_ranges = [
            {'label': 'Budget (<$50)', 'min': 0, 'max': 50},
            {'label': 'Mid-range ($50-$100)', 'min': 50, 'max': 100},
            {'label': 'Premium ($100-$200)', 'min': 100, 'max': 200},
            {'label': 'Luxury (>$200)', 'min': 200, 'max': float('inf')}
        ]

        avg_rating_by_price = []
        for price_range in price_ranges:
            in_range = [
                p for p in products_with_ratings
                if price_range['min'] <= p['price_usd'] < price_range['max']
            ]

            if in_range:
                ratings_in_range = [p['rating'] for p in in_range if p['rating']]
                avg_rating_by_price.append({
                    'range': price_range['label'],
                    'avg_rating': round(statistics.mean(ratings_in_range), 2) if ratings_in_range else None,
                    'count': len(in_range)
                })

        # Interpretation
        if correlation is None:
            insight = 'Insufficient data for correlation analysis'
        elif correlation > 0.5:
            insight = 'Strong positive correlation: Higher prices tend to have better ratings'
        elif correlation > 0.2:
            insight = 'Moderate positive correlation: Price and rating are somewhat related'
        elif correlation > -0.2:
            insight = 'Weak correlation: Price has little impact on rating'
        else:
            insight = 'Negative correlation: Lower priced products may have better ratings'

        return {
            'correlation': round(correlation, 3) if correlation else None,
            'insight': insight,
            'avg_rating_by_price': avg_rating_by_price
        }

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

    def generate_recommendation(self, products: List[Dict]) -> Dict:
        """Generate pricing recommendation based on analysis"""
        if not products:
            return {
                'recommended_price': None,
                'reasoning': 'No products available for analysis',
                'confidence': 'low'
            }

        stats = self.calculate_price_stats(products)

        # Find sweet spot products (good rating, reasonable price, high reviews)
        products_with_ratings = [
            p for p in products
            if p['rating'] is not None and p['rating'] >= 4.0
        ]

        if not products_with_ratings:
            return {
                'recommended_price': round(stats['median'], 2),
                'reasoning': 'Based on median price (limited rating data)',
                'confidence': 'low'
            }

        # Calculate value score (rating / price ratio, weighted by reviews)
        for p in products_with_ratings:
            review_weight = min(p['reviews_count'] / 10000, 1.0) if p['reviews_count'] > 0 else 0.1
            p['value_score'] = (p['rating'] / p['price_usd']) * (1 + review_weight)

        # Sort by value score
        products_with_ratings.sort(key=lambda x: x['value_score'], reverse=True)

        # Top 20% of products by value
        top_performers = products_with_ratings[:max(1, len(products_with_ratings) // 5)]

        # Recommended price range
        top_prices = [p['price_usd'] for p in top_performers]
        recommended_price = statistics.median(top_prices)

        # Find the best value product
        best_value = top_performers[0]

        # Determine confidence
        if len(products_with_ratings) >= 10:
            confidence = 'high'
        elif len(products_with_ratings) >= 5:
            confidence = 'medium'
        else:
            confidence = 'low'

        reasoning = (
            f"Based on analysis of {len(products_with_ratings)} highly-rated products, "
            f"the optimal price point is ${recommended_price:.2f}. "
            f"This is derived from top-performing products with ratings >= 4.0. "
            f"Best value example: '{best_value['name'][:60]}...' "
            f"at ${best_value['price_usd']:.2f} with {best_value['rating']}/5 rating "
            f"({best_value['reviews_count']:,} reviews)."
        )

        return {
            'recommended_price': round(recommended_price, 2),
            'recommended_range': {
                'min': round(min(top_prices), 2),
                'max': round(max(top_prices), 2)
            },
            'reasoning': reasoning,
            'confidence': confidence,
            'best_value_example': {
                'name': best_value['name'],
                'price': best_value['price_usd'],
                'rating': best_value['rating'],
                'reviews': best_value['reviews_count']
            }
        }

    def get_full_analysis(self, category: Optional[str] = None) -> Dict:
        """Get comprehensive pricing intelligence report"""
        products = self.get_all_products_with_prices(category)

        return {
            'total_products': len(products),
            'price_stats': self.calculate_price_stats(products),
            'price_distribution': self.create_price_buckets(products),
            'price_vs_rating': self.analyze_price_vs_rating(products),
            'recommendation': self.generate_recommendation(products),
            'timestamp': self._get_timestamp()
        }

    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.utcnow().isoformat()


def main():
    """Demo the pricing intelligence tool"""
    print("\n" + "="*80)
    print("PRICING INTELLIGENCE ANALYSIS - Wireless Earbuds")
    print("="*80 + "\n")

    intelligence = PricingIntelligence()

    try:
        analysis = intelligence.get_full_analysis()

        print(f"Total Products Analyzed: {analysis['total_products']}\n")

        print("-" * 80)
        print("PRICE STATISTICS")
        print("-" * 80)
        stats = analysis['price_stats']
        print(f"  Minimum Price:  ${stats['min']:.2f}")
        print(f"  Maximum Price:  ${stats['max']:.2f}")
        print(f"  Average Price:  ${stats['avg']:.2f}")
        print(f"  Median Price:   ${stats['median']:.2f}")
        print(f"  Std Deviation:  ${stats['std_dev']:.2f}")
        print(f"  Sample Size:    {stats['count']} products\n")

        print("-" * 80)
        print("PRICE DISTRIBUTION")
        print("-" * 80)
        for bucket in analysis['price_distribution']:
            rating_info = f"Avg Rating: {bucket['avg_rating']}" if bucket['avg_rating'] else "No ratings"
            print(f"  {bucket['range']:20s} | {bucket['count']:3d} products ({bucket['percentage']:5.1f}%) | {rating_info}")
        print()

        print("-" * 80)
        print("PRICE vs RATING ANALYSIS")
        print("-" * 80)
        pv = analysis['price_vs_rating']
        if pv['correlation']:
            print(f"  Correlation: {pv['correlation']:.3f}")
        print(f"  Insight: {pv['insight']}\n")

        print("  Average Rating by Price Range:")
        for item in pv['avg_rating_by_price']:
            rating_str = f"{item['avg_rating']:.2f}" if item['avg_rating'] else "N/A"
            print(f"    {item['range']:25s} | Avg Rating: {rating_str} | {item['count']} products")
        print()

        print("-" * 80)
        print("RECOMMENDATION")
        print("-" * 80)
        rec = analysis['recommendation']
        print(f"  Recommended Price: ${rec['recommended_price']:.2f}")
        if 'recommended_range' in rec:
            print(f"  Optimal Range: ${rec['recommended_range']['min']:.2f} - ${rec['recommended_range']['max']:.2f}")
        print(f"  Confidence: {rec['confidence'].upper()}")
        print(f"\n  Reasoning:\n  {rec['reasoning']}\n")

        print("="*80 + "\n")

    finally:
        intelligence.close()


if __name__ == "__main__":
    main()
