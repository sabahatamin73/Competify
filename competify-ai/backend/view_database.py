"""
View products stored in database
Usage: python view_database.py
"""
import json
from database.db import SessionLocal
from models.product import Product

def view_all_products():
    """Display all products in database"""
    db = SessionLocal()

    try:
        products = db.query(Product).all()

        if not products:
            print("\n[!] No products in database\n")
            return

        print("\n" + "="*100)
        print(f"DATABASE: {len(products)} PRODUCTS")
        print("="*100 + "\n")

        for idx, product in enumerate(products, 1):
            print(f"[{idx}] ID: {product.id} | Product ID: {product.product_id}")
            print(f"    Name: {product.name}")
            print(f"    Price: {product.price} | Rating: {product.rating} ({product.reviews_count} reviews)")
            print(f"    Brand: {product.brand}")
            print(f"    Source: {product.source}")
            print(f"    Availability: {product.availability}")

            if product.features:
                print(f"    Features: {len(product.features)} items")

            if product.description:
                desc_preview = product.description[:100] + "..." if len(product.description) > 100 else product.description
                print(f"    Description: {desc_preview}")

            print(f"    URL: {product.url}")
            print()

        print("="*100 + "\n")

        # Summary by source
        sources = {}
        for product in products:
            sources[product.source] = sources.get(product.source, 0) + 1

        print("SUMMARY BY SOURCE:")
        for source, count in sources.items():
            print(f"  {source}: {count} products")
        print()

    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()


def view_product_details(product_id):
    """View detailed info for a specific product"""
    db = SessionLocal()

    try:
        product = db.query(Product).filter(Product.id == product_id).first()

        if not product:
            print(f"\n[!] Product with ID {product_id} not found\n")
            return

        print("\n" + "="*100)
        print("PRODUCT DETAILS")
        print("="*100 + "\n")

        print(f"ID: {product.id}")
        print(f"Product ID: {product.product_id}")
        print(f"Name: {product.name}")
        print(f"Price: {product.price}")
        print(f"Rating: {product.rating} ({product.reviews_count} reviews)")
        print(f"Brand: {product.brand}")
        print(f"Source: {product.source}")
        print(f"Availability: {product.availability}")
        print(f"Prime: {product.prime}")
        print(f"Sponsored: {product.sponsored}")
        print(f"Free Shipping: {product.free_shipping}")

        print(f"\nDescription:")
        print(product.description if product.description else "N/A")

        print(f"\nFeatures:")
        if product.features:
            for idx, feature in enumerate(product.features, 1):
                print(f"  {idx}. {feature}")
        else:
            print("  N/A")

        print(f"\nSpecifications:")
        if product.specifications:
            print(json.dumps(product.specifications, indent=2))
        else:
            print("  N/A")

        print(f"\nURL: {product.url}")
        print(f"Image URL: {product.image_url}")

        print("\n" + "="*100 + "\n")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()


def search_products(keyword):
    """Search products by keyword"""
    db = SessionLocal()

    try:
        products = db.query(Product).filter(
            Product.name.contains(keyword)
        ).all()

        if not products:
            print(f"\n[!] No products found matching '{keyword}'\n")
            return

        print("\n" + "="*100)
        print(f"SEARCH RESULTS: {len(products)} products matching '{keyword}'")
        print("="*100 + "\n")

        for idx, product in enumerate(products, 1):
            print(f"[{idx}] {product.name}")
            print(f"    Price: {product.price} | Rating: {product.rating}")
            print(f"    Source: {product.source} | ID: {product.id}")
            print()

    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        command = sys.argv[1]

        if command == "search" and len(sys.argv) > 2:
            search_products(sys.argv[2])
        elif command == "details" and len(sys.argv) > 2:
            view_product_details(int(sys.argv[2]))
        else:
            print("Usage:")
            print("  python view_database.py                    - View all products")
            print("  python view_database.py search <keyword>   - Search products")
            print("  python view_database.py details <id>       - View product details")
    else:
        view_all_products()
