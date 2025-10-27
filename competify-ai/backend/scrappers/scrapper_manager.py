from typing import List, Dict
from scrappers.amazon_crawl4ai import AmazonCrawl4AI
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

class ScraperManager:
    """Manages multiple scrapers and aggregates results"""

    def __init__(self):
        self.scrapers = {
            'amazon': AmazonCrawl4AI()
        }
    
    def scrape_all_sources(self, query: str, max_results_per_source: int = 20, sources: List[str] = None, fetch_details: bool = False) -> Dict:
        """
        Scrape multiple sources in parallel

        Args:
            query: Search query
            max_results_per_source: Max products per source
            sources: List of sources to scrape (default: all)
            fetch_details: If True, fetches detailed product info (features, description, specs, availability)

        Returns:
            Dictionary with results from each source
        """
        if sources is None:
            sources = list(self.scrapers.keys())
        
        results = {
            'query': query,
            'timestamp': time.time(),
            'sources': {},
            'total_products': 0
        }
        
        print(f"\nStarting multi-source scraping for: '{query}'")
        print(f"Sources: {', '.join(sources)}\n")
        
        # Scrape sources in parallel
        with ThreadPoolExecutor(max_workers=len(sources)) as executor:
            future_to_source = {}

            for source in sources:
                if source in self.scrapers:
                    scraper = self.scrapers[source]
                    future = executor.submit(
                        scraper.search,
                        query,
                        max_results_per_source,
                        fetch_details
                    )
                    future_to_source[future] = source
            
            for future in as_completed(future_to_source):
                source = future_to_source[future]
                try:
                    products = future.result()
                    results['sources'][source] = {
                        'products': products,
                        'count': len(products)
                    }
                    results['total_products'] += len(products)
                    print(f"[SUCCESS] {source.capitalize()}: {len(products)} products scraped")
                except Exception as e:
                    print(f"[FAILED] {source.capitalize()} failed: {e}")
                    results['sources'][source] = {
                        'products': [],
                        'count': 0,
                        'error': str(e)
                    }
        
        # Cleanup
        for scraper in self.scrapers.values():
            scraper.cleanup()

        print(f"\nScraping complete! Total: {results['total_products']} products\n")
        
        return results
    
    def scrape_single_source(self, source: str, query: str, max_results: int = 20, fetch_details: bool = False) -> List[Dict]:
        """Scrape a single source"""
        if source not in self.scrapers:
            raise ValueError(f"Unknown source: {source}")

        scraper = self.scrapers[source]
        products = scraper.search(query, max_results, fetch_details)
        scraper.cleanup()

        return products
    
    # Add this method to the ScraperManager class

def cleanup_all(self):
    """Cleanup all scrapers"""
    for scraper in self.scrapers.values():
        try:
            scraper.cleanup()
        except Exception as e:
            print(f"Error cleaning up scraper: {e}")