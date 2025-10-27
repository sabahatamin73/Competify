"""Check how many products are in the database"""
from database.db import SessionLocal
from models.product import Product

db = SessionLocal()

try:
    total_products = db.query(Product).count()
    print(f"\nTotal products in database: {total_products}")

    if total_products > 0:
        print("\nSample products:")
        print("-" * 80)
        products = db.query(Product).limit(5).all()
        for p in products:
            print(f"ID: {p.id}")
            print(f"Name: {p.name}")
            print(f"Price: {p.price}")
            print(f"Rating: {p.rating} ({p.reviews_count} reviews)")
            print(f"Source: {p.source}")
            print(f"Brand: {p.brand}")
            print(f"Features: {len(p.features) if p.features else 0} features")
            print("-" * 80)
finally:
    db.close()
