from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from dotenv import load_dotenv
import os
import json

# Load environment variables
load_dotenv()

# Import scrapers (we'll create these)
from scrapers.scraper_manager import ScraperManager
from database.db import SessionLocal, engine, Base
from models.product import Product

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Competify.AI - eCommerce Intelligence API",
    description="AI-powered product research and competitor analysis",
    version="1.0.0"
)

# CORS Configuration - Allow frontend to access API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # React app
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)

# Initialize scraper manager
scraper_manager = ScraperManager()

# ==================== REQUEST MODELS ====================

class ScrapeRequest(BaseModel):
    query: str
    sources: Optional[List[str]] = ["amazon", "etsy", "ebay"]
    max_results_per_source: int = 10
    
    class Config:
        schema_extra = {
            "example": {
                "query": "eco-friendly water bottles",
                "sources": ["amazon", "etsy", "ebay"],
                "max_results_per_source": 10
            }
        }

class SingleSourceRequest(BaseModel):
    query: str
    max_results: int = 10
    
    class Config:
        schema_extra = {
            "example": {
                "query": "wireless earbuds",
                "max_results": 10
            }
        }

# ==================== BASIC ENDPOINTS ====================

@app.get("/")
def read_root():
    """Root endpoint - API information"""
    return {
        "message": "Welcome to Competify.AI backend!",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "scrape_all": "/api/scrape",
            "scrape_amazon": "/api/scrape/amazon",
            "scrape_etsy": "/api/scrape/etsy",
            "scrape_ebay": "/api/scrape/ebay",
            "products": "/api/products",
            "stats": "/api/stats"
        }
    }

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Competify.AI API",
        "database": "connected" if check_db_connection() else "disconnected"
    }

@app.get("/check-key")
def check_key():
    """Check if API keys are configured (for debugging)"""
    return {
        "openai_key_configured": bool(os.getenv("OPENAI_API_KEY")),
        "scraperapi_key_configured": bool(os.getenv("SCRAPERAPI_KEY")),
        "rapidapi_key_configured": bool(os.getenv("RAPIDAPI_KEY"))
    }

# ==================== SCRAPING ENDPOINTS ====================

@app.post("/api/scrape", tags=["Scraping"])
async def scrape_all_sources(request: ScrapeRequest):
    """
    Scrape products from multiple sources (Amazon, Etsy, eBay)
    
    **Parameters:**
    - query: Search term (e.g., "eco-friendly water bottles")
    - sources: List of sources to scrape (default: all)
    - max_results_per_source: Maximum products per source (default: 10)
    
    **Returns:**
    - Aggregated results from all sources
    - Products saved to database
    """
    try:
        print(f"\n🚀 Starting scrape for query: '{request.query}'")
        print(f"📍 Sources: {request.sources}")
        print(f"🔢 Max results per source: {request.max_results_per_source}\n")
        
        # Scrape all sources
        results = scraper_manager.scrape_all_sources(
            query=request.query,
            max_results_per_source=request.max_results_per_source,
            sources=request.sources
        )
        
        # Save to database
        saved_count = save_products_to_db(results)
        
        return {
            "status": "success",
            "message": f"Scraped {results['total_products']} products from {len(request.sources)} sources",
            "data": results,
            "saved_to_db": saved_count
        }
    
    except Exception as e:
        print(f"❌ Error in scrape_all_sources: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Scraping failed: {str(e)}")

@app.post("/api/scrape/amazon", tags=["Scraping"])
async def scrape_amazon(request: SingleSourceRequest):
    """Scrape products from Amazon only"""
    return await scrape_single_source("amazon", request)

@app.post("/api/scrape/etsy", tags=["Scraping"])
async def scrape_etsy(request: SingleSourceRequest):
    """Scrape products from Etsy only"""
    return await scrape_single_source("etsy", request)

@app.post("/api/scrape/ebay", tags=["Scraping"])
async def scrape_ebay(request: SingleSourceRequest):
    """Scrape products from eBay only"""
    return await scrape_single_source("ebay", request)

async def scrape_single_source(source: str, request: SingleSourceRequest):
    """Helper function to scrape a single source"""
    try:
        print(f"\n🔍 Scraping {source.upper()} for: '{request.query}'\n")
        
        products = scraper_manager.scrape_single_source(
            source=source,
            query=request.query,
            max_results=request.max_results
        )
        
        # Save to database
        saved_count = save_single_source_to_db(source, request.query, products)
        
        return {
            "status": "success",
            "source": source,
            "query": request.query,
            "count": len(products),
            "products": products,
            "saved_to_db": saved_count
        }
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"❌ Error scraping {source}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Scraping failed: {str(e)}")

# ==================== DATABASE ENDPOINTS ====================

@app.get("/api/products", tags=["Database"])
def get_all_products(
    source: Optional[str] = Query(None, description="Filter by source (amazon, etsy, ebay)"),
    limit: int = Query(100, description="Maximum number of products to return"),
    skip: int = Query(0, description="Number of products to skip")
):
    """
    Get all products from database
    
    **Optional filters:**
    - source: Filter by source (amazon, etsy, ebay)
    - limit: Maximum results to return
    - skip: Pagination offset
    """
    db = SessionLocal()
    try:
        query = db.query(Product)
        
        # Apply source filter
        if source:
            query = query.filter(Product.source == source)
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        products = query.offset(skip).limit(limit).all()
        
        return {
            "status": "success",
            "total": total,
            "count": len(products),
            "skip": skip,
            "limit": limit,
            "products": [
                {
                    "id": p.id,
                    "name": p.name,
                    "price": p.price_range,
                    "rating": p.rating,
                    "reviews": p.reviews_summary,
                    "source": p.source,
                    "url": p.url,
                    "image_url": p.image_url,
                    "features": json.loads(p.features) if p.features else []
                }
                for p in products
            ]
        }
    finally:
        db.close()

@app.get("/api/products/{product_id}", tags=["Database"])
def get_product_by_id(product_id: int):
    """Get a specific product by ID"""
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        return {
            "status": "success",
            "product": {
                "id": product.id,
                "name": product.name,
                "price": product.price_range,
                "rating": product.rating,
                "reviews": product.reviews_summary,
                "source": product.source,
                "url": product.url,
                "image_url": product.image_url,
                "features": json.loads(product.features) if product.features else []
            }
        }
    finally:
        db.close()

@app.get("/api/stats", tags=["Database"])
def get_statistics():
    """Get database statistics"""
    db = SessionLocal()
    try:
        total_products = db.query(Product).count()
        
        # Count by source
        sources = {}
        for source in ["amazon", "etsy", "ebay"]:
            count = db.query(Product).filter(Product.source == source).count()
            sources[source] = count
        
        return {
            "status": "success",
            "total_products": total_products,
            "by_source": sources
        }
    finally:
        db.close()

@app.delete("/api/products", tags=["Database"])
def clear_all_products():
    """Clear all products from database (use with caution!)"""
    db = SessionLocal()
    try:
        count = db.query(Product).count()
        db.query(Product).delete()
        db.commit()
        
        return {
            "status": "success",
            "message": f"Deleted {count} products from database"
        }
    finally:
        db.close()

@app.delete("/api/products/{product_id}", tags=["Database"])
def delete_product(product_id: int):
    """Delete a specific product by ID"""
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        db.delete(product)
        db.commit()
        
        return {
            "status": "success",
            "message": f"Deleted product {product_id}"
        }
    finally:
        db.close()

# ==================== HELPER FUNCTIONS ====================

def check_db_connection() -> bool:
    """Check if database connection is working"""
    try:
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        return True
    except Exception:
        return False

def save_products_to_db(results: dict) -> int:
    """Save scraped products to database"""
    db = SessionLocal()
    saved_count = 0
    
    try:
        for source, data in results['sources'].items():
            for product_data in data.get('products', []):
                try:
                    product = Product(
                        name=product_data.get('name', 'N/A'),
                        price_range=product_data.get('price', 'N/A'),
                        rating=str(product_data.get('rating', 'N/A')),
                        features=json.dumps(product_data.get('features', [])),
                        reviews_summary=str(product_data.get('reviews_count', '0')),
                        source=source,
                        url=product_data.get('url', ''),
                        image_url=product_data.get('image_url', '')
                    )
                    db.add(product)
                    saved_count += 1
                except Exception as e:
                    print(f"⚠️ Error saving product: {e}")
                    continue
        
        db.commit()
        print(f"✅ Saved {saved_count} products to database")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Database error: {e}")
    finally:
        db.close()
    
    return saved_count

def save_single_source_to_db(source: str, query: str, products: List[dict]) -> int:
    """Save products from single source to database"""
    results = {
        'sources': {
            source: {'products': products}
        }
    }
    return save_products_to_db(results)

# ==================== STARTUP EVENT ====================

@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    print("\n" + "="*50)
    print("🚀 Competify.AI Backend Starting...")
    print("="*50)
    print(f"✅ FastAPI app initialized")
    print(f"✅ Database connected: {check_db_connection()}")
    print(f"✅ OpenAI key configured: {bool(os.getenv('OPENAI_API_KEY'))}")
    print(f"📍 API docs: http://127.0.0.1:8000/docs")
    print("="*50 + "\n")

@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    print("\n👋 Shutting down Competify.AI backend...")
    scraper_manager.cleanup_all()
    print("✅ Cleanup complete\n")