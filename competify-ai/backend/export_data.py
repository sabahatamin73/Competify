"""
Export database data for sharing with other users
Supports multiple formats: JSON, CSV, and SQL
"""
import json
import csv
from datetime import datetime
from sqlalchemy import inspect
from database.db import SessionLocal, engine
from models.product import Product


def export_to_json(output_file: str = None):
    """Export all products to JSON format"""
    if not output_file:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"competify_export_{timestamp}.json"

    db = SessionLocal()
    try:
        products = db.query(Product).all()

        data = []
        for product in products:
            product_dict = {
                "product_id": product.product_id,
                "name": product.name,
                "price": product.price,
                "rating": product.rating,
                "reviews_count": product.reviews_count,
                "source": product.source,
                "url": product.url,
                "image_url": product.image_url,
                "brand": product.brand,
                "availability": product.availability,
                "features": product.features,
                "description": product.description,
                "specifications": product.specifications,
                "prime": product.prime,
                "sponsored": product.sponsored,
                "free_shipping": product.free_shipping,
                "shop_name": product.shop_name
            }
            data.append(product_dict)

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print(f"[SUCCESS] Exported {len(data)} products to {output_file}")
        return output_file

    finally:
        db.close()


def export_to_csv(output_file: str = None):
    """Export all products to CSV format"""
    if not output_file:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"competify_export_{timestamp}.csv"

    db = SessionLocal()
    try:
        products = db.query(Product).all()

        if not products:
            print("No products found to export")
            return None

        # Define CSV columns
        fieldnames = [
            'product_id', 'name', 'price', 'rating', 'reviews_count',
            'source', 'url', 'image_url', 'brand', 'availability',
            'features', 'description', 'specifications',
            'prime', 'sponsored', 'free_shipping', 'shop_name'
        ]

        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for product in products:
                row = {
                    'product_id': product.product_id,
                    'name': product.name,
                    'price': product.price,
                    'rating': product.rating,
                    'reviews_count': product.reviews_count,
                    'source': product.source,
                    'url': product.url,
                    'image_url': product.image_url,
                    'brand': product.brand,
                    'availability': product.availability,
                    'features': json.dumps(product.features) if product.features else None,
                    'description': product.description,
                    'specifications': json.dumps(product.specifications) if product.specifications else None,
                    'prime': product.prime,
                    'sponsored': product.sponsored,
                    'free_shipping': product.free_shipping,
                    'shop_name': product.shop_name
                }
                writer.writerow(row)

        print(f"[SUCCESS] Exported {len(products)} products to {output_file}")
        return output_file

    finally:
        db.close()


def export_to_sql(output_file: str = None):
    """Export all products as SQL INSERT statements"""
    if not output_file:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"competify_export_{timestamp}.sql"

    db = SessionLocal()
    try:
        products = db.query(Product).all()

        with open(output_file, 'w', encoding='utf-8') as f:
            # Write table creation statement for Supabase/PostgreSQL
            f.write("""-- Competify.AI Products Table Export
-- Compatible with PostgreSQL/Supabase

-- Create table (if it doesn't exist)
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    product_id VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(1000),
    price VARCHAR(100),
    rating VARCHAR(50),
    reviews_count VARCHAR(50),
    source VARCHAR(50),
    url TEXT,
    image_url TEXT,
    brand VARCHAR(200),
    availability VARCHAR(200),
    features JSONB,
    description TEXT,
    specifications JSONB,
    prime BOOLEAN DEFAULT FALSE,
    sponsored BOOLEAN DEFAULT FALSE,
    free_shipping BOOLEAN DEFAULT FALSE,
    shop_name VARCHAR(200)
);

-- Create indexes
CREATE INDEX IF NOT EXISTS idx_product_id ON products(product_id);

-- Insert data
""")

            for product in products:
                # Escape single quotes in strings
                def escape_str(value):
                    if value is None:
                        return "NULL"
                    return f"'{str(value).replace(chr(39), chr(39)*2)}'"

                def escape_json(value):
                    if value is None:
                        return "NULL"
                    return f"'{json.dumps(value).replace(chr(39), chr(39)*2)}'::jsonb"

                insert_stmt = f"""INSERT INTO products (
    product_id, name, price, rating, reviews_count, source, url, image_url,
    brand, availability, features, description, specifications,
    prime, sponsored, free_shipping, shop_name
) VALUES (
    {escape_str(product.product_id)}, {escape_str(product.name)},
    {escape_str(product.price)}, {escape_str(product.rating)},
    {escape_str(product.reviews_count)}, {escape_str(product.source)},
    {escape_str(product.url)}, {escape_str(product.image_url)},
    {escape_str(product.brand)}, {escape_str(product.availability)},
    {escape_json(product.features)}, {escape_str(product.description)},
    {escape_json(product.specifications)},
    {product.prime if product.prime is not None else 'FALSE'},
    {product.sponsored if product.sponsored is not None else 'FALSE'},
    {product.free_shipping if product.free_shipping is not None else 'FALSE'},
    {escape_str(product.shop_name)}
) ON CONFLICT (product_id) DO NOTHING;

"""
                f.write(insert_stmt)

        print(f"[SUCCESS] Exported {len(products)} products to {output_file}")
        return output_file

    finally:
        db.close()


def export_all_formats():
    """Export data in all available formats"""
    print("\nExporting Competify.AI database...")
    print("=" * 60)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    json_file = export_to_json(f"competify_export_{timestamp}.json")
    csv_file = export_to_csv(f"competify_export_{timestamp}.csv")
    sql_file = export_to_sql(f"competify_export_{timestamp}.sql")

    print("\n" + "=" * 60)
    print("Export complete!")
    print("\nFiles created:")
    print(f"  [JSON] {json_file}")
    print(f"  [CSV]  {csv_file}")
    print(f"  [SQL]  {sql_file}")
    print("\nFor Supabase import:")
    print("  - Use the SQL file for direct import via SQL Editor")
    print("  - Or use CSV file via Supabase Table Editor")
    print("  - JSON works great for programmatic imports")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        format_type = sys.argv[1].lower()
        if format_type == "json":
            export_to_json()
        elif format_type == "csv":
            export_to_csv()
        elif format_type == "sql":
            export_to_sql()
        else:
            print(f"Unknown format: {format_type}")
            print("Usage: python export_data.py [json|csv|sql]")
    else:
        # Export all formats by default
        export_all_formats()
