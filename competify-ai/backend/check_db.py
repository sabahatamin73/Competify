"""Check database contents"""
from database import SessionLocal, Product, ScrapingLog
from sqlalchemy import func

db = SessionLocal()

try:
    # Count total products
    total = db.query(Product).count()
    print(f'Total products in database: {total}')

    # Products by category
    print('\nProducts by category/subcategory:')
    results = db.query(
        Product.category,
        Product.subcategory,
        func.count(Product.id)
    ).group_by(Product.category, Product.subcategory).all()

    for cat, subcat, count in results:
        print(f'  {cat}/{subcat}: {count}')

    # Scraping logs
    print('\nRecent scraping logs:')
    logs = db.query(ScrapingLog).order_by(ScrapingLog.started_at.desc()).limit(10).all()
    for log in logs:
        error_msg = log.errors[:50] if log.errors else "no errors"
        print(f'  {log.category}: {log.status} - {log.products_scraped} products - {error_msg}')

    # Sample products
    print('\nSample products (first 5):')
    products = db.query(Product).limit(5).all()
    for p in products:
        print(f'  - {p.name[:60]} (${p.price}) - {p.category}/{p.subcategory}')

finally:
    db.close()
