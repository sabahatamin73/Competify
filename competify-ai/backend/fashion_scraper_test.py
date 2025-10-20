"""Test scraper for fashion products - Single category"""
import asyncio
from datetime import datetime
from typing import List, Dict
from database import SessionLocal, Product, ScrapingLog, init_db
from scrappers.amazon_crawl4ai import AmazonCrawl4AI
import time


# Test with just one category
FASHION_CATEGORIES = {
    "accessories": [
        "watches",
    ]
}


class FashionScraper:
    """Scrapes fashion products and stores them in database"""

    def __init__(self):
        self.scraper = AmazonCrawl4AI()
        self.db = SessionLocal()

    def categorize_product(self, query: str, product_name: str) -> tuple:
        """Determine category and subcategory from query and product name"""
        query_lower = query.lower()
        name_lower = product_name.lower()

        # Main category
        if "men" in query_lower or "men's" in name_lower:
            category = "men"
        elif "women" in query_lower or "women's" in name_lower:
            category = "women"
        else:
            category = "accessories"

        # Subcategory
        subcategory_map = {
            "jacket": "jackets",
            "hoodie": "hoodies",
            "jeans": "jeans",
            "sneaker": "sneakers",
            "shoe": "shoes",
            "t-shirt": "t-shirts",
            "shirt": "shirts",
            "short": "shorts",
            "sweater": "sweaters",
            "dress": "dresses",
            "top": "tops",
            "skirt": "skirts",
            "legging": "leggings",
            "watch": "watches",
            "sunglass": "sunglasses",
            "belt": "belts",
            "hat": "hats",
            "backpack": "backpacks",
            "wallet": "wallets",
        }

        subcategory = "other"
        for key, value in subcategory_map.items():
            if key in query_lower or key in name_lower:
                subcategory = value
                break

        return category, subcategory

    def product_exists(self, source_url: str) -> bool:
        """Check if product already exists in database"""
        return self.db.query(Product).filter(Product.source_url == source_url).first() is not None

    def save_product(self, product_data: Dict, category: str, subcategory: str) -> Product:
        """Save or update product in database"""
        source_url = product_data.get('url', '')

        # Check if product exists
        existing = self.db.query(Product).filter(Product.source_url == source_url).first()

        if existing:
            # Update existing product
            existing.name = product_data.get('name', '')
            existing.price = self._parse_price(product_data.get('price', 'N/A'))
            existing.rating = self._parse_rating(product_data.get('rating', 'N/A'))
            existing.reviews_count = int(product_data.get('reviews_count', '0'))
            existing.in_stock = True
            existing.last_scraped = datetime.utcnow()
            existing.updated_at = datetime.utcnow()

            # Update details if available
            if product_data.get('features'):
                existing.features = product_data['features']
            if product_data.get('description'):
                existing.description = product_data['description']
            if product_data.get('specifications'):
                existing.specifications = product_data['specifications']

            product = existing
        else:
            # Create new product
            product = Product(
                name=product_data.get('name', ''),
                brand=self._extract_brand(product_data),
                category=category,
                subcategory=subcategory,
                price=self._parse_price(product_data.get('price', 'N/A')),
                rating=self._parse_rating(product_data.get('rating', 'N/A')),
                reviews_count=int(product_data.get('reviews_count', '0')),
                description=product_data.get('description', ''),
                features=product_data.get('features', []),
                specifications=product_data.get('specifications', {}),
                image_url=product_data.get('image_url', ''),
                source=product_data.get('source', 'Amazon'),
                source_url=source_url,
                product_id=product_data.get('product_id', ''),
                in_stock=True,
                prime_eligible=product_data.get('prime', False),
                sponsored=product_data.get('sponsored', False),
            )
            self.db.add(product)

        self.db.commit()
        return product

    def _parse_price(self, price_str: str) -> float:
        """Parse price string to float"""
        if price_str == 'N/A':
            return 0.0
        try:
            # Remove $, commas, and convert to float
            price_clean = price_str.replace('$', '').replace(',', '').strip()
            return float(price_clean)
        except:
            return 0.0

    def _parse_rating(self, rating_str: str) -> float:
        """Parse rating string to float"""
        if rating_str == 'N/A':
            return 0.0
        try:
            return float(rating_str)
        except:
            return 0.0

    def _extract_brand(self, product_data: Dict) -> str:
        """Extract brand from product data"""
        # Try to get from specifications
        specs = product_data.get('specifications', {})
        if 'Brand' in specs:
            return specs['Brand']

        # Try to extract from name (usually first word)
        name = product_data.get('name', '')
        if name:
            first_word = name.split()[0]
            return first_word

        return 'Unknown'

    async def scrape_category(self, query: str, max_results: int = 50) -> List[Product]:
        """Scrape a single category"""
        print(f"\n{'='*60}")
        print(f" Scraping category: '{query}'")
        print(f"{'='*60}")

        log = ScrapingLog(
            category=query,
            status="in_progress",
            started_at=datetime.utcnow()
        )
        self.db.add(log)
        self.db.commit()

        start_time = time.time()
        products_saved = []

        try:
            # Scrape products (with details for better data)
            # Call async version directly since we're already in async context
            scraped_data = await self.scraper._search_async(query, max_results=max_results, fetch_details=True)

            print(f"\n Saving {len(scraped_data)} products to database...")

            for product_data in scraped_data:
                try:
                    category, subcategory = self.categorize_product(query, product_data.get('name', ''))
                    product = self.save_product(product_data, category, subcategory)
                    products_saved.append(product)
                    print(f"    Saved: {product.name[:60]}")
                except Exception as e:
                    print(f"    Error saving product: {e}")
                    continue

            # Update log
            duration = time.time() - start_time
            log.status = "success"
            log.products_scraped = len(products_saved)
            log.completed_at = datetime.utcnow()
            log.duration_seconds = duration
            self.db.commit()

            print(f"\n Category complete: {len(products_saved)} products saved")
            print(f"  Duration: {duration:.2f}s")

        except Exception as e:
            duration = time.time() - start_time
            log.status = "failed"
            log.errors = str(e)
            log.completed_at = datetime.utcnow()
            log.duration_seconds = duration
            self.db.commit()

            print(f"\n Category failed: {e}")

        return products_saved

    async def scrape_all_categories(self, max_results_per_category: int = 50):
        """Scrape all fashion categories"""
        print("\n" + "="*60)
        print(" STARTING FASHION DATABASE SCRAPING (TEST)")
        print("="*60)

        total_start = time.time()
        total_products = 0

        all_queries = []
        for gender, queries in FASHION_CATEGORIES.items():
            all_queries.extend(queries)

        for i, query in enumerate(all_queries, 1):
            print(f"\n[{i}/{len(all_queries)}] Processing: {query}")
            products = await self.scrape_category(query, max_results_per_category)
            total_products += len(products)

        total_duration = time.time() - total_start

        print("\n" + "="*60)
        print(" SCRAPING COMPLETE!")
        print("="*60)
        print(f" Total products scraped: {total_products}")
        print(f" Categories processed: {len(all_queries)}")
        print(f"  Total duration: {total_duration/60:.2f} minutes")
        print("="*60 + "\n")

    def cleanup(self):
        """Cleanup resources"""
        self.scraper.cleanup()
        self.db.close()


async def main():
    """Main entry point for scraping"""
    # Initialize database
    print(" Initializing database...")
    init_db()

    # Create scraper
    scraper = FashionScraper()

    try:
        # Scrape categories - testing with just 5 products
        await scraper.scrape_all_categories(max_results_per_category=5)
    finally:
        scraper.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
