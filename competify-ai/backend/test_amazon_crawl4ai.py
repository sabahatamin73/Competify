"""Test script for Amazon Crawl4AI scraper"""
import json
import sys
from scrappers.amazon_crawl4ai import AmazonCrawl4AI

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')


def test_amazon_crawl4ai():
    """Test the Crawl4AI-based Amazon scraper"""

    print("=" * 80)
    print("Testing Amazon Crawl4AI Scraper (FREE)")
    print("=" * 80)

    try:
        # Create scraper instance
        print("\n[1] Initializing scraper...")
        scraper = AmazonCrawl4AI()
        print("    ✓ Scraper initialized successfully")

        # Test search
        query = "laptop"
        max_results = 5

        print(f"\n[2] Searching for '{query}' (max {max_results} results)...")
        products = scraper.search(query, max_results=max_results, fetch_details=True)

        # Display results
        print(f"\n[3] Results: Found {len(products)} products")
        print("-" * 80)

        for idx, product in enumerate(products, 1):
            print(f"\n{idx}. {product['name'][:60]}...")
            print(f"   Price:        {product['price']}")
            print(f"   Rating:       {product['rating']} ({product['reviews_count']} reviews)")
            print(f"   ASIN:         {product['product_id']}")
            print(f"   Prime:        {'✓' if product.get('prime') else '✗'}")
            print(f"   Sponsored:    {product['sponsored']}")
            print(f"   Features:     {len(product.get('features', []))} features")
            print(f"   Specs:        {len(product.get('specifications', {}))} specs")
            print(f"   URL:          {product['url'][:60]}...")

        # Save to JSON
        output_file = 'test_amazon_crawl4ai_results.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(products, f, indent=2, ensure_ascii=False)

        print(f"\n[4] Results saved to: {output_file}")

        print("\n✓ Test completed successfully!")
        print("\n💡 Crawl4AI is FREE and works without API limits!")

    except Exception as e:
        print(f"\n❌ Error during test: {e}")
        import traceback
        traceback.print_exc()

    finally:
        # Cleanup
        try:
            scraper.cleanup()
            print("\n[+] Cleanup completed")
        except:
            pass


if __name__ == "__main__":
    test_amazon_crawl4ai()
