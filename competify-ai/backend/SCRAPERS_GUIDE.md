# Web Scrapers Guide

This document lists all available scrapers for Amazon, eBay, and Etsy.

## 📦 Available Scrapers

### eBay Scrapers

| File | Method | Cost | Speed | Status |
|------|--------|------|-------|--------|
| `ebay_scrapper.py` | Selenium (undetected-chromedriver) | FREE | ~8-10s | ✅ Original |
| `ebay_scraperapi.py` | ScraperAPI | $49/mo after 1k calls | ~2s | ✅ Working |
| `ebay_crawl4ai.py` | **Crawl4AI** | **FREE** | **~6s** | ✅ **RECOMMENDED** |

**Test Scripts:**
- `test_ebay_scraper.py` - Test original Selenium scraper
- `test_ebay_scraperapi.py` - Test ScraperAPI scraper
- `test_ebay_crawl4ai.py` - Test Crawl4AI scraper

### Amazon Scrapers

| File | Method | Cost | Speed | Status |
|------|--------|------|-------|--------|
| `amazon_scrapper.py` | Selenium | FREE | ~8-10s | ✅ Original |
| `amazon_crawl4ai.py` | **Crawl4AI** | **FREE** | **~6s** | ✅ **RECOMMENDED** |

**Test Scripts:**
- `test_amazon_crawl4ai.py` - Test Crawl4AI scraper

### Etsy Scrapers

| File | Method | Cost | Speed | Status |
|------|--------|------|-------|--------|
| `etsy_api_scrapper.py` | Official Etsy API v3 | FREE (requires valid API key) | ~2s | ✅ **RECOMMENDED** |
| `etsy_scrapper_v2.py` | Web scraping (Selenium) | FREE | ~8s | ✅ Backup |
| `etsy_crawl4ai.py` | Uses Etsy API (wrapper) | FREE (requires valid API key) | ~2s | ⚠️ Same as etsy_api_scrapper.py |

**Test Scripts:**
- `test_etsy_crawl4ai.py` - Test API scraper

**Note:** Etsy blocks web scraping with DataDome CAPTCHA. Only the official API works, but requires a valid API key with proper permissions. If you're getting 403 errors, you need to regenerate your API key at https://www.etsy.com/developers/

---

## 🚀 Quick Start

### Using Crawl4AI Scrapers (Recommended)

#### eBay
```python
from scrappers.ebay_crawl4ai import EbayCrawl4AI

scraper = EbayCrawl4AI()
products = scraper.search("laptop", max_results=10, fetch_details=True)
scraper.cleanup()
```

#### Amazon
```python
from scrappers.amazon_crawl4ai import AmazonCrawl4AI

scraper = AmazonCrawl4AI()
products = scraper.search("laptop", max_results=10, fetch_details=True)
scraper.cleanup()
```

#### Etsy
```python
from scrappers.etsy_crawl4ai import EtsyCrawl4AI

scraper = EtsyCrawl4AI()
products = scraper.search("laptop case", max_results=10, fetch_details=True)
scraper.cleanup()
```

---

## 📊 Field Comparison

### All scrapers extract these fields:

| Field | Description | Example |
|-------|-------------|---------|
| `source` | Platform name | "eBay", "Amazon", "Etsy" |
| `name` | Product name | "Dell Laptop 16GB RAM..." |
| `price` | Product price | "$299.99" |
| `rating` | Star rating | "4.5" or "N/A" |
| `reviews_count` | Number of reviews | "1234" |
| `url` | Product page URL | "https://..." |
| `image_url` | Product image | "https://..." |
| `product_id` | Unique ID | ASIN, Listing ID, etc. |
| `shop_name` | Seller/Shop name | "TechStore" |
| `brand` | Brand name | "Dell" |
| `free_shipping` | Free shipping? | true/false |
| `features` | Product features | ["Feature 1", ...] |
| `description` | Full description | "This product..." |
| `specifications` | Tech specs | {"RAM": "16GB", ...} |
| `availability` | Stock status | "In stock" |

### Platform-specific fields:

**eBay:**
- `badges` - ["Top Rated Plus", "Certified Refurbished"]
- `sponsored` - true/false

**Amazon:**
- `prime` - true/false (Prime eligible)
- `sponsored` - true/false

**Etsy:**
- `favorited` - Number of times favorited

---

## 🧪 Running Tests

Test all scrapers:

```bash
# eBay
python test_ebay_crawl4ai.py

# Amazon
python test_amazon_crawl4ai.py

# Etsy
python test_etsy_crawl4ai.py
```

Results are saved to JSON files:
- `test_ebay_crawl4ai_results.json`
- `test_amazon_crawl4ai_results.json`
- `test_etsy_crawl4ai_results.json`

---

## ⚙️ Configuration

### fetch_details Parameter

Controls whether to fetch detailed product information:

```python
# Fast - Only search results (1 request)
products = scraper.search("query", max_results=10, fetch_details=False)
# Returns: name, price, rating, reviews_count, url, image_url, product_id
# Missing: features, description, specifications

# Slow - Full details (1 + N requests)
products = scraper.search("query", max_results=10, fetch_details=True)
# Returns: ALL fields including features, description, specifications
```

**Speed comparison:**
- `fetch_details=False`: ~6 seconds (1 page)
- `fetch_details=True`: ~30-40 seconds (1 search + 10 product pages)

---

## 💰 Cost Comparison

| Method | Monthly Cost | Limits | Best For |
|--------|--------------|--------|----------|
| **Crawl4AI** | **$0** | **None** | **Production use** |
| Selenium | $0 | None (but slow) | Development |
| ScraperAPI | $49 | 100k calls | High volume |
| Etsy API | $0 | Rate limited | Etsy only |

---

## 🎯 Recommendation

**Use Crawl4AI scrapers for all platforms:**

✅ **Pros:**
- 100% FREE
- Faster than Selenium
- Built-in anti-bot protection
- No API limits
- Same data quality as paid APIs

❌ **Cons:**
- Slightly slower than paid APIs (~6s vs ~2s)
- Requires playwright browsers

**Files to use:**
- `scrappers/ebay_crawl4ai.py`
- `scrappers/amazon_crawl4ai.py`
- `scrappers/etsy_crawl4ai.py`

---

## 🔧 Troubleshooting

### Issue: "Crawl4AI not installed"
```bash
pip install crawl4ai
playwright install chromium
```

### Issue: "Unicode encoding error" (Windows)
Add this to your script:
```python
import sys
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
```

### Issue: "Empty features/description"
Make sure you set `fetch_details=True` in your search call.

---

## 📝 Notes

1. **Original scrapers are preserved** - All existing scrapers remain unchanged
2. **Crawl4AI scrapers are separate** - New files with `_crawl4ai` suffix
3. **Same output format** - All scrapers return identical data structures
4. **Drop-in replacement** - Easily switch between scrapers

---

**Created:** 2025-10-15
**Crawl4AI Version:** 0.7.4
