from sqlalchemy import Column, Integer, String, Float, Text, Boolean, JSON
from database.db import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)

    # Basic fields
    product_id = Column(String(100), unique=True, index=True)  # ASIN for Amazon
    name = Column(String(1000))
    price = Column(String(100))
    rating = Column(String(50))
    reviews_count = Column(String(50))
    source = Column(String(50))  # amazon, ebay, etsy
    url = Column(Text)
    image_url = Column(Text)
    brand = Column(String(200))
    availability = Column(String(200))

    # Detailed fields
    features = Column(JSON)  # List of features
    description = Column(Text)
    specifications = Column(JSON)  # Dict of specs

    # Platform-specific fields
    prime = Column(Boolean, default=False)  # Amazon
    sponsored = Column(Boolean, default=False)
    free_shipping = Column(Boolean, default=False)
    shop_name = Column(String(200))  # eBay/Etsy seller

    def __repr__(self):
        return f"<Product {self.name} from {self.source}>"