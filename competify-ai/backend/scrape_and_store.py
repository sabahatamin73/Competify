"""
Scrape products from Amazon and store in database
Usage: python scrape_and_store.py
"""
import sys
from sqlalchemy.exc import IntegrityError
from database.db import engine, SessionLocal, Base
from models.product import Product
from scrappers.amazon_crawl4ai import AmazonCrawl4AI

# Create tables
print("[*] Creating database tables...")
Base.metadata.create_all(bind=engine)
print("✓ Database tables created")


def save_products_to_db(products, db):
    """Save scraped products to database"""
    saved_count = 0
    skipped_count = 0
    error_count = 0

    for product_data in products:
        try:
            # Check if product already exists
            existing = db.query(Product).filter(
                Product.product_id == product_data['product_id']
            ).first()

            if existing:
                print(f"   [SKIP] Product {product_data['product_id']} already exists")
                skipped_count += 1
                continue

            # Create new product
            product = Product(
                product_id=product_data.get('product_id'),
                name=product_data.get('name'),
                price=product_data.get('price'),
                rating=product_data.get('rating'),
                reviews_count=product_data.get('reviews_count'),
                source=product_data.get('source'),
                url=product_data.get('url'),
                image_url=product_data.get('image_url'),
                brand=product_data.get('brand'),
                availability=product_data.get('availability'),
                features=product_data.get('features', []),
                description=product_data.get('description'),
                specifications=product_data.get('specifications', {}),
                prime=product_data.get('prime', False),
                sponsored=product_data.get('sponsored', False),
                free_shipping=product_data.get('free_shipping', False),
                shop_name=product_data.get('shop_name')
            )

            db.add(product)
            db.commit()
            print(f"   ✓ Saved: {product_data['name'][:50]}...")
            saved_count += 1

        except IntegrityError as e:
            db.rollback()
            print(f"   [ERROR] Duplicate product: {product_data['product_id']}")
            skipped_count += 1
        except Exception as e:
            db.rollback()
            print(f"   [ERROR] Failed to save product: {e}")
            error_count += 1

    return saved_count, skipped_count, error_count


def scrape_and_store(query, max_results=20, fetch_details=True):
    """
    Scrape products from Amazon and store in database

    Args:
        query: Search query (e.g., "jacket", "winter jacket")
        max_results: Maximum number of products to scrape
        fetch_details: Whether to fetch detailed product info
    """
    print("\n" + "="*80)
    print("SCRAPE AND STORE - Amazon Products")
    print("="*80)
    print(f"Query: {query}")
    print(f"Max Results: {max_results}")
    print(f"Fetch Details: {fetch_details}")
    print("="*80 + "\n")

    # Initialize scraper
    print("[1/3] Initializing Amazon scraper...")
    scraper = AmazonCrawl4AI()

    try:
        # Scrape products
        print(f"\n[2/3] Scraping Amazon for: '{query}'")
        products = scraper.search(query, max_results=max_results, fetch_details=fetch_details)
        print(f"\n✓ Scraped {len(products)} products from Amazon")

        if not products:
            print("\n[!] No products found. Exiting.")
            return

        # Save to database
        print(f"\n[3/3] Saving products to database...")
        db = SessionLocal()
        saved, skipped, errors = save_products_to_db(products, db)
        db.close()

        # Summary
        print("\n" + "="*80)
        print("SUMMARY")
        print("="*80)
        print(f"Total scraped: {len(products)}")
        print(f"✓ Saved: {saved}")
        print(f"⊘ Skipped (duplicates): {skipped}")
        print(f"✗ Errors: {errors}")
        print("="*80 + "\n")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        scraper.cleanup()


if __name__ == "__main__":
    # Default query
    query = "jacket"
    max_results = 20
    fetch_details = True

    # Check for command line arguments
    if len(sys.argv) > 1:
        query = sys.argv[1]
    if len(sys.argv) > 2:
        max_results = int(sys.argv[2])
    if len(sys.argv) > 3:
        fetch_details = sys.argv[3].lower() == 'true'

    scrape_and_store(query, max_results, fetch_details)
