"""
Scrape wireless earbuds from Amazon and store in PostgreSQL database
Improved version with better error handling and browser restart
"""
import sys
import re
import time
from sqlalchemy.exc import IntegrityError
from database.db import SessionLocal, Base, engine
from models.product import Product
from scrappers.amazon_crawl4ai import AmazonCrawl4AI


def parse_price(price_str):
    """Parse price string to float"""
    if not price_str or price_str == 'N/A':
        return None
    cleaned = re.sub(r'[$,]', '', price_str)
    match = re.search(r'\d+\.?\d*', cleaned)
    if match:
        try:
            return float(match.group())
        except ValueError:
            return None
    return None


def parse_rating(rating_str):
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


def parse_reviews_count(count_str):
    """Parse reviews count string to integer"""
    if not count_str or count_str == 'N/A':
        return 0
    cleaned = count_str.replace(',', '')
    match = re.search(r'\d+', cleaned)
    if match:
        try:
            return int(match.group())
        except ValueError:
            return 0
    return 0


def save_products_to_db(products, db):
    """Save scraped products to database"""
    saved_count = 0
    skipped_count = 0
    error_count = 0

    for product_data in products:
        try:
            existing = db.query(Product).filter(
                Product.product_id == product_data['product_id']
            ).first()

            if existing:
                print(f"   [SKIP] Product {product_data['product_id']} already exists")
                skipped_count += 1
                continue

            price_value = parse_price(product_data.get('price'))
            rating_value = parse_rating(product_data.get('rating'))
            reviews_value = parse_reviews_count(product_data.get('reviews_count'))

            if price_value is None or price_value <= 0:
                print(f"   [SKIP] Invalid price for: {product_data.get('name', 'Unknown')[:50]}")
                skipped_count += 1
                continue

            product = Product(
                product_id=product_data.get('product_id'),
                name=product_data.get('name'),
                price=product_data.get('price'),
                rating=product_data.get('rating'),
                reviews_count=str(reviews_value) if reviews_value else '0',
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
            print(f"   [SAVED] {product_data['name'][:50]}... | Price: {product_data['price']} | Rating: {product_data['rating']} | Reviews: {reviews_value}")
            saved_count += 1

        except IntegrityError as e:
            db.rollback()
            print(f"   [ERROR] Duplicate product: {product_data.get('product_id', 'Unknown')}")
            skipped_count += 1
        except Exception as e:
            db.rollback()
            print(f"   [ERROR] Failed to save product: {e}")
            error_count += 1

    return saved_count, skipped_count, error_count


def scrape_wireless_earbuds(target_count=150, batch_size=50):
    """Scrape wireless earbuds from Amazon with improved error handling"""
    print("\n" + "="*80)
    print("WIRELESS EARBUDS SCRAPER V2 - Amazon to PostgreSQL")
    print("="*80)
    print(f"Target: {target_count} products")
    print(f"Batch Size: {batch_size} per query")
    print("="*80 + "\n")

    print("[*] Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("[OK] Database tables ready")

    search_queries = [
        "wireless earbuds",
        "bluetooth earbuds",
        "wireless earbuds noise cancelling",
        "wireless earbuds sport",
        "true wireless earbuds",
        "wireless earbuds bluetooth 5.3",
        "noise cancelling earbuds",
        "workout earbuds wireless"
    ]

    total_saved = 0
    total_skipped = 0
    total_errors = 0

    for idx, query in enumerate(search_queries):
        if total_saved >= target_count:
            print(f"\n[OK] Reached target of {target_count} products")
            break

        print(f"\n[{idx+1}/{len(search_queries)}] Scraping query: '{query}'")
        print("-" * 80)

        scraper = None
        try:
            print("[*] Initializing new scraper instance...")
            scraper = AmazonCrawl4AI()

            remaining = target_count - total_saved
            current_batch = min(batch_size, remaining)

            products = scraper.search(query, max_results=current_batch, fetch_details=True)
            print(f"\n[OK] Scraped {len(products)} products from Amazon")

            if not products:
                print(f"[!] No products found for query: '{query}'")
                continue

            print(f"\n[*] Saving products to database...")
            db = SessionLocal()
            saved, skipped, errors = save_products_to_db(products, db)
            db.close()

            total_saved += saved
            total_skipped += skipped
            total_errors += errors

            print(f"\n[BATCH SUMMARY] Saved: {saved} | Skipped: {skipped} | Errors: {errors}")
            print(f"[TOTAL PROGRESS] {total_saved}/{target_count} products saved")

        except Exception as e:
            print(f"\n[ERROR] Query '{query}' failed: {e}")
            import traceback
            traceback.print_exc()
        finally:
            if scraper:
                print("[*] Cleaning up scraper...")
                try:
                    scraper.cleanup()
                except:
                    pass
                scraper = None

        if idx < len(search_queries) - 1 and total_saved < target_count:
            print("\n[*] Waiting 3 seconds before next query...")
            time.sleep(3)

    print("\n" + "="*80)
    print("FINAL SUMMARY")
    print("="*80)
    print(f"[OK] Successfully saved: {total_saved}")
    print(f"[SKIP] Skipped (duplicates/invalid): {total_skipped}")
    print(f"[ERROR] Errors: {total_errors}")
    print("="*80 + "\n")

    if total_saved > 0:
        print("[SUCCESS] Products have been saved to PostgreSQL database!")
        print(f"Database: competify_ai @ localhost:5432")
        print(f"Table: products")
        print(f"\nTo view the products, run: ./venv/Scripts/python.exe check_products.py")
    else:
        print("[WARNING] No products were saved to the database")


if __name__ == "__main__":
    target_count = 150
    batch_size = 50

    if len(sys.argv) > 1:
        try:
            target_count = int(sys.argv[1])
        except ValueError:
            print(f"Invalid target count: {sys.argv[1]}")
            sys.exit(1)

    if len(sys.argv) > 2:
        try:
            batch_size = int(sys.argv[2])
        except ValueError:
            print(f"Invalid batch size: {sys.argv[2]}")
            sys.exit(1)

    scrape_wireless_earbuds(target_count, batch_size)
