from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session
from scrappers.scrapper_manager import ScraperManager
from database.db import get_db, Base, engine
from models.product import Product
from pricing_intelligence import PricingIntelligence
from orchestrator import orchestrate_query
import json
from datetime import datetime

app = FastAPI(title="Competify.AI - Fashion Intelligence API")
scraper_manager = ScraperManager()

# Category inference helper function
def categorize_product(query: str, product_name: str) -> tuple:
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

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)

# ----- CORS Setup -----
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],   # allow all methods (GET, POST, etc.)
    allow_headers=["*"],   # allow all headers
)

# ----- Routes -----
@app.get("/")
def root():
    return {"message": "Welcome to Competify.AI"}

@app.get("/ping")
def ping():
    return {"status": "ok"}

# ----- Mock /analyze setup -----
class ProductResult(BaseModel):
    name: str
    price: float
    rating: float
    reviews_count: int  # Number of reviews
    reviews_summary: str
    features: List[str]
    image_url: Optional[str] = None  # Product image
    product_url: Optional[str] = None  # Link to product page
    brand: Optional[str] = None  # Brand name
    category: Optional[str] = None  # Category
    subcategory: Optional[str] = None  # Subcategory
    source: Optional[str] = None  # Source platform (Amazon, eBay, etc.)

class AnalyzeRequest(BaseModel):
    prompt: str
    fetch_details: Optional[bool] = True  # If True, fetches detailed product info (brand, features, specs)

class AnalyzeResponse(BaseModel):
    prompt: str
    results: List[ProductResult]

@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(data: AnalyzeRequest):
    """
    Scrape products from all sources (Amazon, Daraz, eBay, Etsy)
    """
    try:
        # Scrape all sources
        results = scraper_manager.scrape_all_sources(
            query=data.prompt,
            max_results_per_source=10,
            fetch_details=data.fetch_details
        )

        # Transform scraped data to match ProductResult schema
        product_results = []

        for source_name, source_data in results['sources'].items():
            for product in source_data.get('products', []):
                # Debug: Log raw product data for first few items
                if len(product_results) < 3:
                    print(f"[DEBUG] Raw product data: name={product.get('name', 'N/A')[:40]}... price={product.get('price')} rating={product.get('rating')}")

                # Parse price (remove $ and convert to float)
                price_str = product.get('price', 'N/A')
                price = 0.0

                if price_str and price_str != 'N/A':
                    try:
                        # Remove currency symbols and formatting
                        cleaned_price = price_str.replace('$', '').replace('€', '').replace('£', '').replace('PKR', '').replace('Rs', '').replace('₨', '').replace(',', '').strip()

                        # Try to parse as float
                        if cleaned_price and cleaned_price.replace('.', '').isdigit():
                            price = float(cleaned_price)
                        else:
                            print(f"[DEBUG] Failed to parse price '{price_str}' -> cleaned: '{cleaned_price}'")
                    except (ValueError, AttributeError) as e:
                        print(f"Warning: Could not parse price '{price_str}': {e}")
                        price = 0.0

                # Parse rating
                rating_str = product.get('rating', 'N/A')
                try:
                    rating = float(rating_str) if rating_str != 'N/A' else 0.0
                except:
                    rating = 0.0

                # Parse reviews count
                reviews_count_str = product.get('reviews_count', '0')
                try:
                    reviews_count = int(reviews_count_str) if reviews_count_str != 'N/A' else 0
                except:
                    reviews_count = 0

                # Create reviews summary
                reviews_summary = f"{reviews_count} reviews from {source_name}"

                # Get features
                features = product.get('features', [])

                # Debug: Log feature extraction
                if len(product_results) < 3:
                    print(f"[DEBUG] Features for '{product.get('name', 'N/A')[:30]}...': {len(features)} features")
                    if features:
                        print(f"[DEBUG] First feature: {features[0][:50]}...")

                # Only add fallback if features is completely empty
                # Note: If fetch_details=True but features is still empty, there may be an issue
                if not features or len(features) == 0:
                    if data.fetch_details:
                        print(f"[WARNING] No features extracted even with fetch_details=True for: {product.get('name', 'N/A')[:40]}")
                    features = [f"Source: {source_name}"]

                # Use category from scraper if available, otherwise infer from query
                category = product.get('category')
                subcategory = product.get('subcategory')

                # Fallback to inference if not extracted from product page
                if not category or not subcategory:
                    category, subcategory = categorize_product(data.prompt, product.get('name', ''))

                product_results.append(ProductResult(
                    name=product.get('name', 'Unknown Product'),
                    price=price,
                    rating=rating,
                    reviews_count=reviews_count,
                    reviews_summary=reviews_summary,
                    features=features[:5],  # Limit to 5 features
                    image_url=product.get('image_url'),
                    product_url=product.get('url'),
                    brand=product.get('brand'),
                    category=category,
                    subcategory=subcategory,
                    source=source_name
                ))

        return AnalyzeResponse(prompt=data.prompt, results=product_results)

    except Exception as e:
        print(f"Error during scraping: {e}")
        # Return mock data as fallback
        mock_results = [
            ProductResult(
                name="Error - Scraper unavailable",
                price=0.0,
                rating=0.0,
                reviews_summary=f"Error: {str(e)}",
                features=["Please try again later"]
            )
        ]
        return AnalyzeResponse(prompt=data.prompt, results=mock_results)


# ===== DATABASE API ENDPOINTS =====

@app.get("/products/search")
def search_products(
    q: Optional[str] = Query(None, description="Search query for product name"),
    category: Optional[str] = Query(None, description="Filter by category (men, women, accessories)"),
    subcategory: Optional[str] = Query(None, description="Filter by subcategory"),
    min_price: Optional[float] = Query(None, description="Minimum price"),
    max_price: Optional[float] = Query(None, description="Maximum price"),
    min_rating: Optional[float] = Query(None, description="Minimum rating"),
    sort_by: Optional[str] = Query("created_at", description="Sort by: price, rating, created_at"),
    sort_order: Optional[str] = Query("desc", description="Sort order: asc or desc"),
    limit: Optional[int] = Query(50, description="Number of results to return"),
    offset: Optional[int] = Query(0, description="Offset for pagination"),
    db: Session = Depends(get_db)
):
    """
    Search products from database with filters
    Fast alternative to live scraping
    """
    query = db.query(Product)

    # Apply filters
    if q:
        query = query.filter(Product.name.ilike(f"%{q}%"))
    if category:
        query = query.filter(Product.category == category)
    if subcategory:
        query = query.filter(Product.subcategory == subcategory)
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)
    if min_rating is not None:
        query = query.filter(Product.rating >= min_rating)

    # Apply sorting
    if sort_by == "price":
        query = query.order_by(Product.price.desc() if sort_order == "desc" else Product.price.asc())
    elif sort_by == "rating":
        query = query.order_by(Product.rating.desc() if sort_order == "desc" else Product.rating.asc())
    else:
        query = query.order_by(Product.created_at.desc() if sort_order == "desc" else Product.created_at.asc())

    # Get total count
    total = query.count()

    # Apply pagination
    products = query.offset(offset).limit(limit).all()

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "results": [p.to_dict() for p in products]
    }


@app.get("/products/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Get a single product by ID"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product.to_dict()


@app.get("/categories")
def get_categories(db: Session = Depends(get_db)):
    """Get list of available categories and subcategories"""
    categories = db.query(Product.category, Product.subcategory).distinct().all()

    result = {}
    for category, subcategory in categories:
        if category not in result:
            result[category] = []
        if subcategory and subcategory not in result[category]:
            result[category].append(subcategory)

    return result


@app.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    """Get database statistics"""
    total_products = db.query(Product).count()
    categories = db.query(Product.category).distinct().count()
    avg_price = db.query(Product.price).filter(Product.price > 0).all()
    avg_price_value = sum(p[0] for p in avg_price) / len(avg_price) if avg_price else 0

    return {
        "total_products": total_products,
        "total_categories": categories,
        "average_price": round(avg_price_value, 2),
        "sources": ["Amazon"]  # Can expand later
    }


@app.post("/analyze/export")
def export_analysis_results(data: AnalyzeRequest):
    """
    Scrape products and export results as a downloadable JSON file

    Returns a JSON file containing all product data including:
    - Product details (name, brand, price, rating)
    - Reviews count and summary
    - Features and specifications
    - Images and URLs
    - Category and source information
    """
    try:
        # Scrape all sources
        results = scraper_manager.scrape_all_sources(
            query=data.prompt,
            max_results_per_source=10,
            fetch_details=data.fetch_details
        )

        # Transform scraped data to match ProductResult schema
        product_results = []

        for source_name, source_data in results['sources'].items():
            for product in source_data.get('products', []):
                # Parse price
                price_str = product.get('price', 'N/A')
                price = 0.0
                if price_str and price_str != 'N/A':
                    try:
                        cleaned_price = price_str.replace('$', '').replace('€', '').replace('£', '').replace('PKR', '').replace('Rs', '').replace('₨', '').replace(',', '').strip()
                        if cleaned_price and cleaned_price.replace('.', '').isdigit():
                            price = float(cleaned_price)
                    except (ValueError, AttributeError):
                        price = 0.0

                # Parse rating
                rating_str = product.get('rating', 'N/A')
                try:
                    rating = float(rating_str) if rating_str != 'N/A' else 0.0
                except:
                    rating = 0.0

                # Parse reviews count
                reviews_count_str = product.get('reviews_count', '0')
                try:
                    reviews_count = int(reviews_count_str) if reviews_count_str != 'N/A' else 0
                except:
                    reviews_count = 0

                # Get features
                features = product.get('features', [])
                if not features or len(features) == 0:
                    features = [f"Source: {source_name}"]

                # Use category from scraper if available, otherwise infer from query
                category = product.get('category')
                subcategory = product.get('subcategory')

                # Fallback to inference if not extracted from product page
                if not category or not subcategory:
                    category, subcategory = categorize_product(data.prompt, product.get('name', ''))

                product_results.append({
                    "name": product.get('name', 'Unknown Product'),
                    "brand": product.get('brand'),
                    "price": price,
                    "rating": rating,
                    "reviews_count": reviews_count,
                    "reviews_summary": f"{reviews_count} reviews from {source_name}",
                    "features": features,
                    "image_url": product.get('image_url'),
                    "product_url": product.get('url'),
                    "category": category,
                    "subcategory": subcategory,
                    "source": source_name,
                    "product_id": product.get('product_id'),
                    "specifications": product.get('specifications', {}),
                    "description": product.get('description', ''),
                })

        # Create export data with metadata
        export_data = {
            "metadata": {
                "query": data.prompt,
                "export_date": datetime.utcnow().isoformat(),
                "total_products": len(product_results),
                "sources": list(results['sources'].keys()),
                "fetch_details": data.fetch_details
            },
            "products": product_results
        }

        # Save to file
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"competify_analysis_{timestamp}.json"
        filepath = f"./{filename}"

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)

        # Return file for download
        return FileResponse(
            path=filepath,
            filename=filename,
            media_type='application/json',
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")


@app.get("/pricing/intelligence")
def get_pricing_intelligence(
    category: Optional[str] = Query(None, description="Filter by source (e.g., Amazon)"),
):
    """
    Get comprehensive pricing intelligence analysis

    Returns:
    - Price statistics (min, max, avg, median, std deviation)
    - Price distribution across buckets
    - Price vs rating correlation analysis
    - Smart pricing recommendation with confidence level
    """
    intelligence = PricingIntelligence()
    try:
        analysis = intelligence.get_full_analysis(category)
        return analysis
    finally:
        intelligence.close()


@app.get("/pricing/recommendation")
def get_pricing_recommendation(
    category: Optional[str] = Query(None, description="Filter by source"),
):
    """
    Get just the pricing recommendation
    Quick endpoint for getting optimal price point
    """
    intelligence = PricingIntelligence()
    try:
        products = intelligence.get_all_products_with_prices(category)
        recommendation = intelligence.generate_recommendation(products)
        stats = intelligence.calculate_price_stats(products)

        return {
            "recommendation": recommendation,
            "market_stats": stats,
            "total_products_analyzed": len(products)
        }
    finally:
        intelligence.close()


@app.get("/pricing/charts")
def get_pricing_chart_data(
    category: Optional[str] = Query(None, description="Filter by source"),
):
    """
    Get data formatted for frontend charts
    Returns data for histogram, scatter plot, and heatmap
    """
    intelligence = PricingIntelligence()
    try:
        products = intelligence.get_all_products_with_prices(category)

        if not products:
            return {
                "histogram": [],
                "scatter": [],
                "heatmap": [],
                "summary": {}
            }

        # Histogram data (price distribution with rating color coding)
        buckets = intelligence.create_price_buckets(products, num_buckets=8)
        histogram_data = []
        for bucket in buckets:
            avg_rating = bucket['avg_rating'] or 0
            rating_category = 'high' if avg_rating >= 4.3 else 'medium' if avg_rating >= 3.5 else 'low'

            histogram_data.append({
                'price_range': bucket['range'],
                'min_price': bucket['min'],
                'max_price': bucket['max'],
                'count': bucket['count'],
                'percentage': bucket['percentage'],
                'avg_rating': avg_rating,
                'rating_category': rating_category
            })

        # Scatter plot data (price vs rating with review bubbles)
        scatter_data = []
        for p in products:
            if p['rating']:
                scatter_data.append({
                    'name': p['name'][:50] + '...' if len(p['name']) > 50 else p['name'],
                    'price': p['price_usd'],
                    'rating': p['rating'],
                    'reviews': p['reviews_count'],
                    'brand': p['brand']
                })

        # Heatmap data (price ranges x rating ranges)
        price_ranges = [
            {'label': '<$20', 'min': 0, 'max': 20},
            {'label': '$20-40', 'min': 20, 'max': 40},
            {'label': '$40-60', 'min': 40, 'max': 60},
            {'label': '$60-100', 'min': 60, 'max': 100},
            {'label': '$100-150', 'min': 100, 'max': 150},
            {'label': '>$150', 'min': 150, 'max': float('inf')}
        ]

        rating_ranges = [
            {'label': '4.5-5.0', 'min': 4.5, 'max': 5.0},
            {'label': '4.0-4.5', 'min': 4.0, 'max': 4.5},
            {'label': '3.5-4.0', 'min': 3.5, 'max': 4.0},
            {'label': '3.0-3.5', 'min': 3.0, 'max': 3.5},
            {'label': '<3.0', 'min': 0, 'max': 3.0}
        ]

        heatmap_data = []
        for price_range in price_ranges:
            for rating_range in rating_ranges:
                count = sum(
                    1 for p in products
                    if (price_range['min'] <= p['price_usd'] < price_range['max'] and
                        p['rating'] and
                        rating_range['min'] <= p['rating'] < rating_range['max'])
                )

                heatmap_data.append({
                    'price_range': price_range['label'],
                    'rating_range': rating_range['label'],
                    'count': count
                })

        # Summary stats
        stats = intelligence.calculate_price_stats(products)
        recommendation = intelligence.generate_recommendation(products)

        return {
            'histogram': histogram_data,
            'scatter': scatter_data,
            'heatmap': heatmap_data,
            'summary': {
                'total_products': len(products),
                'price_stats': stats,
                'recommended_price': recommendation['recommended_price'],
                'recommended_range': recommendation.get('recommended_range'),
                'confidence': recommendation['confidence']
            }
        }
    finally:
        intelligence.close()


class OrchestratorRequest(BaseModel):
    query: str
    use_llm: Optional[bool] = True


@app.post("/orchestrate")
def orchestrate(request: OrchestratorRequest):
    """
    Dynamic orchestrator endpoint - parses natural language queries
    and returns appropriate analysis with visualization hints

    Example queries:
    - "What's the best price for wireless earbuds?"
    - "Show me price distribution for products under $50"
    - "Which products offer the best value?"
    - "How does price correlate with ratings?"
    """
    try:
        result = orchestrate_query(request.query)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


