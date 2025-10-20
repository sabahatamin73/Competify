"""Database setup for fashion products"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

# Database URL - using SQLite for simplicity, can switch to PostgreSQL later
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./fashion_products.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Product(Base):
    """Fashion product model"""
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)

    # Basic Info
    name = Column(String, index=True, nullable=False)
    brand = Column(String, index=True)
    category = Column(String, index=True)  # e.g., "men-jackets", "women-dresses"
    subcategory = Column(String)  # e.g., "bomber-jackets", "casual-dresses"

    # Pricing
    price = Column(Float, nullable=False)
    original_price = Column(Float)  # For discount tracking
    currency = Column(String, default="USD")

    # Ratings & Reviews
    rating = Column(Float)
    reviews_count = Column(Integer, default=0)

    # Product Details
    description = Column(Text)
    features = Column(JSON)  # List of feature strings
    specifications = Column(JSON)  # Dict of specs
    colors = Column(JSON)  # Available colors
    sizes = Column(JSON)  # Available sizes
    material = Column(String)

    # Images
    image_url = Column(String)
    images = Column(JSON)  # Multiple image URLs

    # Source Information
    source = Column(String, index=True)  # "amazon", "etsy", etc.
    source_url = Column(String, unique=True)  # Original product URL
    product_id = Column(String, index=True)  # ASIN, listing_id, etc.

    # Availability
    in_stock = Column(Boolean, default=True)
    availability = Column(String)

    # Additional Metadata
    prime_eligible = Column(Boolean, default=False)
    free_shipping = Column(Boolean, default=False)
    sponsored = Column(Boolean, default=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_scraped = Column(DateTime, default=datetime.utcnow)

    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'name': self.name,
            'brand': self.brand,
            'category': self.category,
            'subcategory': self.subcategory,
            'price': self.price,
            'original_price': self.original_price,
            'currency': self.currency,
            'rating': self.rating,
            'reviews_count': self.reviews_count,
            'description': self.description,
            'features': self.features or [],
            'specifications': self.specifications or {},
            'colors': self.colors or [],
            'sizes': self.sizes or [],
            'material': self.material,
            'image_url': self.image_url,
            'images': self.images or [],
            'source': self.source,
            'source_url': self.source_url,
            'product_id': self.product_id,
            'in_stock': self.in_stock,
            'availability': self.availability,
            'prime_eligible': self.prime_eligible,
            'free_shipping': self.free_shipping,
            'sponsored': self.sponsored,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'last_scraped': self.last_scraped.isoformat() if self.last_scraped else None,
        }


class PriceHistory(Base):
    """Track price changes over time"""
    __tablename__ = "price_history"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, index=True)  # Foreign key to Product
    price = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)


class ScrapingLog(Base):
    """Log scraping activities"""
    __tablename__ = "scraping_logs"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, index=True)
    status = Column(String)  # "success", "failed", "partial"
    products_scraped = Column(Integer, default=0)
    errors = Column(Text)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    duration_seconds = Column(Float)


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


if __name__ == "__main__":
    # Create tables when run directly
    init_db()
