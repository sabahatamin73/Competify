"""Scrape Amazon's fashion categories automatically using Crawl4AI"""
import asyncio
from crawl4ai import AsyncWebCrawler
from bs4 import BeautifulSoup
import json


async def scrape_amazon_fashion_categories():
    """
    Scrape Amazon's fashion department to get all official categories
    """

    # Amazon Fashion main page URLs
    fashion_urls = {
        "men": "https://www.amazon.com/mens-fashion/b?ie=UTF8&node=7141123011",
        "women": "https://www.amazon.com/Womens-Fashion/b?ie=UTF8&node=7141123011",
        "all_fashion": "https://www.amazon.com/fashion/b?ie=UTF8&node=7141123011"
    }

    crawler = AsyncWebCrawler(verbose=True)
    await crawler.start()

    all_categories = {}

    try:
        # Scrape the main fashion page
        url = "https://www.amazon.com/fashion-clothing-accessories-jewelry/b?ie=UTF8&node=7141123011"
        print(f"\n🔍 Scraping Amazon Fashion Categories from: {url}\n")

        result = await crawler.arun(url=url)

        if not result.success:
            print(f"❌ Failed to fetch: {result.error_message}")
            return {}

        soup = BeautifulSoup(result.html, 'lxml')

        # Save HTML for inspection
        with open('amazon_fashion_categories.html', 'w', encoding='utf-8') as f:
            f.write(soup.prettify())
        print("✅ Saved HTML to amazon_fashion_categories.html\n")

        # Method 1: Look for navigation menu categories
        print("📋 Method 1: Finding navigation categories...")
        nav_categories = soup.select('div[data-csa-c-type="widget"] a, .nav-a-content, .s-navigation-item')

        found_categories = set()
        for cat in nav_categories:
            text = cat.get_text(strip=True)
            if text and len(text) > 2 and len(text) < 50:
                # Filter out non-category text
                if not any(skip in text.lower() for skip in ['see more', 'all', 'filter', 'prime', 'brand']):
                    found_categories.add(text)

        if found_categories:
            print(f"✅ Found {len(found_categories)} categories:")
            for cat in sorted(found_categories)[:20]:  # Show first 20
                print(f"   - {cat}")

        # Method 2: Look for left sidebar categories
        print("\n📋 Method 2: Finding sidebar categories...")
        sidebar_categories = soup.select('#departments a, .a-link-normal.s-navigation-item')

        sidebar_found = set()
        for cat in sidebar_categories:
            text = cat.get_text(strip=True)
            href = cat.get('href', '')
            if text and len(text) > 2 and '/b/' in href:
                sidebar_found.add(text)

        if sidebar_found:
            print(f"✅ Found {len(sidebar_found)} sidebar categories:")
            for cat in sorted(sidebar_found)[:20]:
                print(f"   - {cat}")

        # Method 3: Extract from structured data
        print("\n📋 Method 3: Finding categories from links...")
        all_links = soup.find_all('a', href=True)

        category_keywords = [
            'clothing', 'shoes', 'jewelry', 'watches', 'bags', 'accessories',
            'dresses', 'tops', 'jeans', 'pants', 'shorts', 'skirts', 'sweaters',
            'jackets', 'coats', 'hoodies', 'activewear', 'swimwear', 'underwear',
            'sneakers', 'boots', 'sandals', 'heels', 'flats',
            'necklaces', 'bracelets', 'earrings', 'rings',
            't-shirts', 'shirts', 'suits', 'blazers'
        ]

        link_categories = set()
        for link in all_links:
            text = link.get_text(strip=True).lower()
            for keyword in category_keywords:
                if keyword in text and len(text) < 50:
                    link_categories.add(link.get_text(strip=True))

        if link_categories:
            print(f"✅ Found {len(link_categories)} link-based categories:")
            for cat in sorted(link_categories)[:20]:
                print(f"   - {cat}")

        # Combine all methods
        all_found = found_categories | sidebar_found | link_categories

        print(f"\n🎉 Total unique categories found: {len(all_found)}")

        # Organize by gender if possible
        categories_organized = {
            "men": [],
            "women": [],
            "unisex": []
        }

        for cat in sorted(all_found):
            cat_lower = cat.lower()
            if "men's" in cat_lower or cat_lower.startswith("men "):
                categories_organized["men"].append(cat)
            elif "women's" in cat_lower or cat_lower.startswith("women "):
                categories_organized["women"].append(cat)
            else:
                categories_organized["unisex"].append(cat)

        # Save to file
        with open('amazon_fashion_categories.json', 'w') as f:
            json.dump(categories_organized, f, indent=2)

        print("\n✅ Saved categories to amazon_fashion_categories.json")

        return categories_organized

    finally:
        await crawler.close()


async def convert_to_search_queries():
    """
    Convert discovered categories into search queries for scraping
    """
    print("\n" + "="*60)
    print("📝 SUGGESTED SEARCH QUERIES FOR fashion_scraper.py")
    print("="*60)

    # Common fashion categories (fallback if scraping fails)
    default_categories = {
        "men": [
            "men jackets",
            "men hoodies",
            "men jeans",
            "men t-shirts",
            "men sneakers",
            "men formal shirts",
            "men shorts",
            "men sweaters",
            "men boots",
            "men suits",
            "men activewear",
            "men watches",
        ],
        "women": [
            "women dresses",
            "women jeans",
            "women jackets",
            "women hoodies",
            "women sneakers",
            "women tops",
            "women skirts",
            "women leggings",
            "women heels",
            "women boots",
            "women activewear",
            "women jewelry",
        ],
        "accessories": [
            "watches",
            "sunglasses",
            "belts",
            "hats",
            "backpacks",
            "wallets",
            "scarves",
            "handbags",
        ]
    }

    print("\nFASHION_CATEGORIES = {")
    for gender, categories in default_categories.items():
        print(f'    "{gender}": [')
        for cat in categories:
            print(f'        "{cat}",')
        print("    ],")
    print("}")

    return default_categories


async def main():
    """Main function"""
    print("Amazon Fashion Category Scraper\n")

    # Try to scrape actual categories
    categories = await scrape_amazon_fashion_categories()

    # Generate search queries
    await convert_to_search_queries()

    print("\n" + "="*60)
    print("✅ DONE!")
    print("="*60)
    print("\nNext steps:")
    print("1. Check 'amazon_fashion_categories.html' to see the page structure")
    print("2. Check 'amazon_fashion_categories.json' for extracted categories")
    print("3. Update fashion_scraper.py with the new categories")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(main())
