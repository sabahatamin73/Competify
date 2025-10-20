"""Debug script to check feature extraction on product pages"""
import asyncio
from scrappers.amazon_crawl4ai import AmazonCrawl4AI
from crawl4ai import CrawlerRunConfig
from bs4 import BeautifulSoup

async def test_feature_extraction():
    scraper = AmazonCrawl4AI()
    await scraper._init_crawler()

    url = 'https://www.amazon.com/Pairs-Earrings-Hypoallergenic-Zirconia-Stainless/dp/B07RZHQF58'

    print(f"Fetching: {url}")
    result = await scraper.crawler.arun(url, config=CrawlerRunConfig(delay_before_return_html=2.0))

    soup = BeautifulSoup(result.html, 'lxml')

    # Save HTML for manual inspection
    with open('product_page_test.html', 'w', encoding='utf-8') as f:
        f.write(soup.prettify())
    print('✓ Saved to product_page_test.html\n')

    # Test Method 1: Feature bullets section
    print("=== Method 1: #feature-bullets ===")
    feature_section = soup.find(id='feature-bullets')
    print(f"Feature section found: {feature_section is not None}")

    if feature_section:
        bullets = feature_section.select('li span.a-list-item')
        print(f"Feature bullets (li span.a-list-item): {len(bullets)}")
        for i, b in enumerate(bullets[:3], 1):
            text = b.text.strip()
            if len(text) > 10:
                print(f"  {i}. {text[:80]}...")

    # Test Method 2: Alternative selectors
    print("\n=== Method 2: #feature-bullets ul li ===")
    feature_bullets = soup.select('#feature-bullets ul li')
    print(f"Found {len(feature_bullets)} li elements")
    for i, li in enumerate(feature_bullets[:3], 1):
        text = li.get_text(strip=True)
        if text and len(text) > 10 and not text.startswith('›'):
            print(f"  {i}. {text[:80]}...")

    # Test Method 3: Look for any feature-related divs
    print("\n=== Method 3: Looking for feature divs ===")
    feature_divs = soup.find_all('div', {'id': lambda x: x and 'feature' in x.lower()})
    print(f"Found {len(feature_divs)} divs with 'feature' in id")
    for div in feature_divs[:5]:
        print(f"  - {div.get('id')}")

    # Test Method 4: productFactsDesktopExpander
    print("\n=== Method 4: productFactsDesktopExpander ===")
    facts_section = soup.find(id='productFactsDesktopExpander')
    print(f"Facts section found: {facts_section is not None}")

    await scraper._cleanup_async()

if __name__ == "__main__":
    asyncio.run(test_feature_extraction())
