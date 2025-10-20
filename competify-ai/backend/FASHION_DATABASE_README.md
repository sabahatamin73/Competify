# Fashion Products Database System

This system allows you to pre-scrape fashion products and store them in a database for instant access, eliminating the need for slow on-demand scraping.

## 🎯 Overview

- **Database**: SQLite (easy to start, can upgrade to PostgreSQL later)
- **Categories**: Men's wear, Women's wear, Accessories
- **Products per category**: Configurable (default: 20)
- **Update frequency**: Manual or scheduled

## 📁 Files Created

1. `database.py` - Database models and schema
2. `fashion_scraper.py` - Background scraper for fashion categories
3. `main.py` - Updated with database API endpoints

## 🚀 Quick Start

### Step 1: Initialize and Populate Database

Run the scraper to populate your database (this will take time, ~30-60 minutes):

```bash
python fashion_scraper.py
```

This will:
- Create `fashion_products.db` SQLite database
- Scrape 20 products from each category (men jackets, women dresses, etc.)
- Store ~400+ products total

**Categories scraped**:
- **Men**: jackets, hoodies, jeans, sneakers, t-shirts, formal shirts, shorts, sweaters
- **Women**: dresses, jeans, jackets, hoodies, sneakers, tops, skirts, leggings
- **Accessories**: watches, sunglasses, belts, hats, backpacks, wallets

### Step 2: Start API Server

```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Step 3: Test the API

**Search products**:
```bash
curl "http://localhost:8000/products/search?q=jacket&limit=10"
```

**Filter by category**:
```bash
curl "http://localhost:8000/products/search?category=men&min_price=20&max_price=100"
```

**Get statistics**:
```bash
curl "http://localhost:8000/stats"
```

## 📡 API Endpoints

### Database Endpoints (FAST - No Scraping)

#### `GET /products/search`
Search products from database with filters

**Query Parameters**:
- `q` - Search term for product name
- `category` - Filter by category (men, women, accessories)
- `subcategory` - Filter by subcategory (jackets, dresses, etc.)
- `min_price` - Minimum price filter
- `max_price` - Maximum price filter
- `min_rating` - Minimum rating filter
- `sort_by` - Sort by: price, rating, created_at (default)
- `sort_order` - asc or desc (default: desc)
- `limit` - Number of results (default: 50)
- `offset` - Pagination offset (default: 0)

**Example Response**:
```json
{
  "total": 234,
  "limit": 50,
  "offset": 0,
  "results": [
    {
      "id": 1,
      "name": "Men's Bomber Jacket",
      "brand": "TACVASEN",
      "category": "men",
      "subcategory": "jackets",
      "price": 31.98,
      "rating": 4.4,
      "reviews_count": 8782,
      "features": ["Lightweight", "Zip-up design", "Multiple pockets"],
      "image_url": "https://...",
      "source": "Amazon"
    }
  ]
}
```

#### `GET /products/{product_id}`
Get single product details

#### `GET /categories`
Get list of all available categories

#### `GET /stats`
Get database statistics (total products, avg price, etc.)

### Live Scraping Endpoint (SLOW - For Real-time Data)

#### `POST /analyze`
Live scraping (use only when you need latest data)

```json
{
  "prompt": "wireless earbuds",
  "fetch_details": true
}
```

## 🔄 Updating Products

### Option 1: Manual Update
Run the scraper again to refresh all products:
```bash
python fashion_scraper.py
```

### Option 2: Scheduled Updates (Recommended)
Create a cron job or Windows Task Scheduler to run weekly:

**Windows** (Task Scheduler):
- Open Task Scheduler
- Create Basic Task
- Trigger: Weekly (Sunday at 2 AM)
- Action: Start a Program
  - Program: `C:\Users\USER\Desktop\competify.ai\competify-ai\backend\venv\Scripts\python.exe`
  - Arguments: `fashion_scraper.py`
  - Start in: `C:\Users\USER\Desktop\competify.ai\competify-ai\backend`

**Linux/Mac** (Cron):
```bash
0 2 * * 0 cd /path/to/backend && ./venv/bin/python fashion_scraper.py
```

### Option 3: Custom Categories
Edit `fashion_scraper.py` to add more categories:

```python
FASHION_CATEGORIES = {
    "men": [
        "men jackets",
        "men hoodies",
        # Add more...
    ],
    # Add new category
    "kids": [
        "kids shoes",
        "kids jackets"
    ]
}
```

## 💡 Benefits vs Live Scraping

| Feature | Live Scraping | Database |
|---------|--------------|----------|
| Response Time | 30-60 seconds | <100ms |
| Amazon Blocking | High risk | No risk |
| Filters | Limited | Advanced |
| Sorting | No | Yes |
| Price History | No | Yes (future) |
| Recommendations | No | Yes (future) |

## 🛠️ Customization

### Increase Products per Category

Edit `fashion_scraper.py`:
```python
# Change from 20 to 50
await scraper.scrape_all_categories(max_results_per_category=50)
```

### Switch to PostgreSQL (Production)

1. Install PostgreSQL
2. Update `.env`:
   ```
   DATABASE_URL=postgresql://user:password@localhost/fashion_db
   ```
3. Install driver:
   ```bash
   pip install psycopg2-binary
   ```

### Add Price History Tracking

The `PriceHistory` table is already created. To use it:

```python
from database import PriceHistory
# Add price tracking in fashion_scraper.py
```

## 📊 Database Schema

**Products Table**:
- Basic info: name, brand, category, subcategory
- Pricing: price, original_price, currency
- Ratings: rating, reviews_count
- Details: description, features, specifications
- Images: image_url, images[]
- Source: source, source_url, product_id
- Availability: in_stock, availability
- Metadata: prime_eligible, free_shipping, sponsored
- Timestamps: created_at, updated_at, last_scraped

**Price History Table** (future use):
- product_id, price, timestamp

**Scraping Logs Table**:
- Track scraping jobs, errors, duration

## 🎨 Frontend Integration

Update your frontend to use the database API:

```javascript
// Instead of POST /analyze
const response = await axios.get("http://localhost:8000/products/search", {
  params: {
    q: searchTerm,
    category: "men",
    min_price: 20,
    max_price: 100,
    sort_by: "rating",
    sort_order: "desc",
    limit: 20
  }
});

// Results come back instantly!
setProducts(response.data.results);
```

## 🔍 Next Steps

1. **Run initial scrape** to populate database
2. **Test API endpoints** to verify data
3. **Update frontend** to use `/products/search` instead of `/analyze`
4. **Schedule weekly updates** to keep data fresh
5. **Add analytics** (price trends, popular items, etc.)

## 📝 Notes

- First scrape takes 30-60 minutes for ~400 products
- Database file: `fashion_products.db` (SQLite)
- Each update overwrites existing products (keeps data fresh)
- Can run scraper in background without affecting API

## 🐛 Troubleshooting

**Database not found**:
```bash
python -c "from database import init_db; init_db()"
```

**No products returned**:
- Check if database exists: `ls fashion_products.db`
- Run scraper: `python fashion_scraper.py`

**Scraper fails**:
- Check crawl4ai is installed: `pip install crawl4ai`
- Check internet connection
- Amazon might be blocking - wait a few hours
