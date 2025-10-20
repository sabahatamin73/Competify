"""eBay scraper using Crawl4AI - Same fields as other scrapers"""
from typing import List, Dict
from bs4 import BeautifulSoup
import re
import json
import asyncio


class EbayCrawl4AI:
    """eBay scraper using Crawl4AI for free web scraping"""

    BASE_URL = "https://www.ebay.com"

    def __init__(self):
        self.crawler = None

    async def _init_crawler(self):
        """Initialize Crawl4AI crawler"""
        if self.crawler is None:
            from crawl4ai import AsyncWebCrawler
            self.crawler = AsyncWebCrawler(verbose=False)
            await self.crawler.start()

    def search(self, query: str, max_results: int = 20, fetch_details: bool = False) -> List[Dict]:
        """
        Search eBay for products

        Note: This is a synchronous wrapper around the async implementation
        """
        return asyncio.run(self._search_async(query, max_results, fetch_details))

    async def _search_async(self, query: str, max_results: int = 20, fetch_details: bool = False) -> List[Dict]:
        """Async search eBay for products"""
        products = []
        search_url = f"{self.BASE_URL}/sch/i.html?_nkw={query.replace(' ', '+')}"

        print(f"[*] Scraping eBay (via Crawl4AI - FREE): {search_url}")

        try:
            # Initialize crawler
            await self._init_crawler()

            # Crawl the page
            print(f"   [*] Fetching with Crawl4AI...")
            result = await self.crawler.arun(url=search_url)

            if not result.success:
                print(f"   [!] Failed to fetch: {result.error_message}")
                return products

            html = result.html
            print(f"   [+] Successfully fetched page ({len(html)} chars)")

            soup = BeautifulSoup(html, 'lxml')

            # Save HTML for debugging
            with open('ebay_crawl4ai_fetch.html', 'w', encoding='utf-8') as f:
                f.write(soup.prettify())
            print("[+] Saved HTML to ebay_crawl4ai_fetch.html")

            # Extract data from JSON
            json_data_map = self._extract_json_data(soup)
            print(f"   [+] Extracted {len(json_data_map)} items from structured data")

            # Find product containers
            product_elements = soup.select('li.s-card')
            print(f"   [+] Found {len(product_elements)} product listings")

            if not product_elements:
                product_elements = soup.select('li.s-item, div.s-item__wrapper')
                print(f"   [+] Alternative: Found {len(product_elements)} products")

            for element in product_elements[:max_results]:
                try:
                    product = self.extract_product(element, json_data_map)
                    if product and product.get('name') and product['name'] not in ['N/A', '', 'Shop on eBay']:
                        # Fetch detailed info if requested
                        if fetch_details and product.get('url'):
                            print(f"   [*] Fetching details for: {product['name'][:40]}...")
                            try:
                                details = await self.fetch_product_details_async(product['url'])
                                if details:
                                    product.update(details)
                            except Exception as detail_error:
                                print(f"      [!] Error fetching details: {detail_error}")

                        products.append(product)

                        # Show field status
                        has_desc = 'Y' if (product.get('description') and len(product['description']) > 50) else 'N'
                        has_feat = f"{len(product.get('features', []))}" if product.get('features') else '0'
                        has_specs = f"{len(product.get('specifications', {}))}" if product.get('specifications') else '0'

                        print(f"   [+] {product['name'][:40]}... | {product['price']} | D:{has_desc} F:{has_feat} S:{has_specs}")
                except Exception as e:
                    print(f"[!] Error extracting product: {e}")
                    import traceback
                    traceback.print_exc()
                    continue

            print(f"[+] Successfully extracted {len(products)} products")

        except Exception as e:
            print(f"[!] Error during scraping: {e}")
            import traceback
            traceback.print_exc()

        return products

    def _extract_json_data(self, soup) -> Dict[str, Dict]:
        """Extract structured data from eBay's JSON"""
        data_map = {}
        try:
            scripts = soup.find_all('script', {'type': 'application/ld+json'})
            for script in scripts:
                try:
                    data = json.loads(script.string)
                    if isinstance(data, dict) and data.get('@type') == 'ItemList':
                        items = data.get('itemListElement', [])
                        for item in items:
                            if item.get('@type') == 'ListItem':
                                product_data = item.get('item', {})
                                product_id = product_data.get('sku', '')
                                if product_id:
                                    data_map[product_id] = product_data
                except:
                    continue
        except Exception as e:
            print(f"   [!] Error extracting JSON data: {e}")

        return data_map

    def extract_product(self, element, json_data_map: Dict = None) -> Dict:
        """Extract product data from element - EXACT same fields as other scrapers"""
        if json_data_map is None:
            json_data_map = {}

        # Product name
        name = 'N/A'
        name_selectors = [
            'div.s-card__title',
            'div.s-card__title span',
            'div.s-item__title',
            'h3.s-item__title',
            'span.s-item__title'
        ]

        for selector in name_selectors:
            name_elem = element.select_one(selector)
            if name_elem and name_elem.text.strip():
                name = name_elem.text.strip()
                name = re.sub(r'^(New Listing|Shop on eBay)[\s:]*', '', name, flags=re.I)
                name = re.sub(r'Opens in a new window or tab$', '', name, flags=re.I).strip()
                break

        # Price
        price = 'N/A'
        price_selectors = [
            'div.s-card__price span',
            'span.s-card__price',
            'span.s-item__price',
            'div.su-card-container__price'
        ]

        for selector in price_selectors:
            price_elem = element.select_one(selector)
            if price_elem:
                price_text = price_elem.text.strip()
                if '$' in price_text or '£' in price_text or '€' in price_text:
                    price = price_text
                    break

        # Extract product ID from URL
        product_url = ''
        product_id = 'N/A'
        link_elem = element.select_one('a.su-link, a.s-item__link, a.image-treatment')
        if link_elem and link_elem.get('href'):
            product_url = link_elem['href'].split('?')[0]
            id_match = re.search(r'/itm/(\d+)', product_url)
            if id_match:
                product_id = id_match.group(1)

        # Rating and reviews
        rating = 'N/A'
        reviews_count = '0'

        rating_elem = element.select_one('div.x-star-rating')
        if rating_elem:
            aria_label = rating_elem.get('aria-label', '')
            rating_match = re.search(r'([\d.]+)\s*out of\s*5\s*stars', aria_label)
            if rating_match:
                rating = rating_match.group(1)

            reviews_match = re.search(r'(\d+)\s*product ratings?', aria_label)
            if reviews_match:
                reviews_count = reviews_match.group(1)

        if reviews_count == '0':
            reviews_elem = element.find(string=re.compile(r'\d+\s*(product ratings?|product reviews?)', re.I))
            if reviews_elem:
                match = re.search(r'(\d+)', reviews_elem)
                if match:
                    reviews_count = match.group(1)

        # Seller feedback as fallback
        if reviews_count == '0':
            feedback_patterns = [
                r'(\d+\.?\d*)%\s+positive\s*\(([\d.]+[KkMm]?)\)',
                r'\(([\d.]+[KkMm]?)\)\s+(\d+\.?\d*)%\s+positive',
            ]

            feedback_elem = element.find(string=re.compile(r'\d+%\s+positive', re.I))
            if feedback_elem:
                feedback_text = feedback_elem.strip() if isinstance(feedback_elem, str) else feedback_elem.get_text(strip=True)

                for idx, pattern in enumerate(feedback_patterns):
                    match = re.search(pattern, feedback_text)
                    if match:
                        if idx == 0:
                            reviews_count = match.group(2)
                        else:
                            reviews_count = match.group(1)
                        break

        # Image
        image_url = ''
        img_elem = element.select_one('img.s-card__image, img.s-item__image-img')
        if img_elem:
            image_url = img_elem.get('src') or img_elem.get('data-src', '')

        # Condition
        condition = 'N/A'
        condition_selectors = [
            'div.s-card__subtitle',
            'span.SECONDARY_INFO',
            'div.s-card__subtitle-row'
        ]

        for selector in condition_selectors:
            condition_elem = element.select_one(selector)
            if condition_elem:
                cond_text = condition_elem.text.strip()
                condition_patterns = [
                    r'\b(Brand New|New)\b',
                    r'\b(Pre-?owned|Used)\b',
                    r'\b(Refurbished|Certified Refurbished)\b',
                    r'\b(Open Box|Open-Box)\b',
                    r'\b(For Parts|Not Working)\b',
                    r'\b(New \(Other\))\b',
                    r'\b(Seller Refurbished)\b'
                ]

                for pattern in condition_patterns:
                    match = re.search(pattern, cond_text, re.I)
                    if match:
                        condition = match.group(1)
                        break

                if condition != 'N/A':
                    break

        # Seller info
        seller_name = 'N/A'
        secondary_section = element.select_one('div.su-card-container__attributes__secondary')
        if secondary_section:
            seller_spans = secondary_section.select('span.su-styled-text.primary.large')
            for span in seller_spans:
                text = span.text.strip()
                if (text and
                    '%' not in text and
                    'positive' not in text.lower() and
                    'sold' not in text.lower() and
                    len(text) > 2):
                    seller_name = text
                    break

        if seller_name == 'N/A':
            seller_selectors = [
                'span.s-item__seller-info-text',
                'div.s-card__seller-info',
                'span.s-card__seller'
            ]
            for selector in seller_selectors:
                seller_elem = element.select_one(selector)
                if seller_elem:
                    seller_text = seller_elem.text.strip()
                    if seller_text and len(seller_text) > 0:
                        seller_name = seller_text
                        break

        # Shipping info
        free_shipping = False
        shipping_selectors = [
            'div.s-card__shipping',
            'span.s-item__shipping',
            'div.s-card__delivery'
        ]

        for selector in shipping_selectors:
            shipping_elem = element.select_one(selector)
            if shipping_elem:
                shipping_text = shipping_elem.text.strip().lower()
                if 'free' in shipping_text and 'shipping' in shipping_text:
                    free_shipping = True
                    break

        if not free_shipping:
            shipping_elem = element.find(string=re.compile(r'free\s*shipping', re.I))
            if shipping_elem:
                free_shipping = True

        # Sponsored check
        sponsored = False
        if element.find(string=re.compile(r'sponsored', re.I)):
            sponsored = True
        if element.get('data-view') and 'sponsored' in str(element.get('data-view')).lower():
            sponsored = True

        # Badges
        badges = []
        top_rated_selectors = [
            'div.s-card__program-badge-container',
            'span.s-item__etrs-badge-icon',
            'div.s-card__badge',
            'span.s-card__top-rated'
        ]

        for selector in top_rated_selectors:
            badge_elem = element.select_one(selector)
            if badge_elem:
                class_text = ' '.join(badge_elem.get('class', []))
                if 'toprated' in class_text.lower() or 'top-rated' in class_text.lower():
                    if 'Top Rated Plus' not in badges:
                        badges.append('Top Rated Plus')
                    break

                badge_text = badge_elem.get('title', '') or badge_elem.text.strip()
                if badge_text and len(badge_text) > 0:
                    if 'top rated' in badge_text.lower():
                        if 'Top Rated Plus' not in badges:
                            badges.append('Top Rated Plus')
                    elif badge_text not in badges:
                        badges.append(badge_text)

        if 'certifiedrefurbished' in str(element).lower():
            if 'Certified Refurbished' not in badges:
                badges.append('Certified Refurbished')

        dynamic_badge_selectors = [
            'span.s-item__dynamic-badging',
            'div.s-card__badges span',
            'span.s-card__badge'
        ]

        for selector in dynamic_badge_selectors:
            badge_elems = element.select(selector)
            for badge_elem in badge_elems:
                badge_text = badge_elem.text.strip()
                if badge_text and badge_text not in badges and len(badge_text) < 50:
                    badges.append(badge_text)

        if element.find(string=re.compile(r'trending|popular|hot item|almost gone', re.I)):
            trending_text = element.find(string=re.compile(r'trending|popular|hot item|almost gone', re.I))
            trending_badge = trending_text.strip() if isinstance(trending_text, str) else 'Trending'
            if trending_badge not in badges and len(trending_badge) < 50:
                badges.append(trending_badge)

        return {
            'source': 'eBay',
            'name': name,
            'price': price,
            'rating': rating,
            'reviews_count': reviews_count,
            'url': product_url,
            'image_url': image_url,
            'product_id': product_id,
            'shop_name': seller_name,
            'brand': f"Seller: {seller_name}" if seller_name != 'N/A' else 'N/A',
            'sponsored': sponsored,
            'free_shipping': free_shipping,
            'badges': badges,
            'features': [],
            'description': '',
            'specifications': {'Condition': condition} if condition != 'N/A' else {},
            'availability': 'Available'
        }

    async def fetch_product_details_async(self, product_url: str) -> Dict:
        """Fetch detailed product information from individual product page"""
        details = {
            'features': [],
            'description': '',
            'specifications': {},
            'availability': ''
        }

        try:
            print(f"      [*] Fetching product details via Crawl4AI...")

            result = await self.crawler.arun(url=product_url)

            if not result.success:
                print(f"      [!] Failed to fetch product page: {result.error_message}")
                return details

            html = result.html
            soup = BeautifulSoup(html, 'lxml')

            # Save for debugging
            with open('ebay_crawl4ai_product_debug.html', 'w', encoding='utf-8') as f:
                f.write(soup.prettify())

            # Extract description
            description_parts = []
            desc_selectors = [
                'div.d-item-description',
                'div#desc_div',
                'div.section-desc',
                'div[id*="description"]'
            ]

            for selector in desc_selectors:
                desc_section = soup.select_one(selector)
                if desc_section:
                    paragraphs = desc_section.find_all(['p', 'div', 'li'])
                    for p in paragraphs:
                        text = p.get_text(strip=True)
                        if text and len(text) > 20:
                            description_parts.append(text)
                    if description_parts:
                        break

            if description_parts:
                details['description'] = ' '.join(description_parts[:5])

                features = []
                for part in description_parts[:8]:
                    cleaned = part.strip()
                    if cleaned and not cleaned.endswith('.'):
                        cleaned += '.'
                    if len(cleaned) > 15:
                        features.append(cleaned)
                details['features'] = features

            # Extract specifications
            specs = {}
            spec_section = soup.select_one('div.ux-layout-section--itemDetails')
            if not spec_section:
                spec_section = soup.select_one('div[class*="itemAttr"]')

            if spec_section:
                spec_items = spec_section.find_all(['dt', 'dd'])
                if spec_items:
                    label = None
                    for item in spec_items:
                        if item.name == 'dt':
                            label = item.get_text(strip=True).rstrip(':')
                        elif item.name == 'dd' and label:
                            value = item.get_text(strip=True)
                            specs[label] = value
                            label = None

                if not specs:
                    spec_rows = spec_section.select('div.ux-labels-values__labels-content, div.ux-labels-values__values-content')
                    for i in range(0, len(spec_rows) - 1, 2):
                        label = spec_rows[i].get_text(strip=True).rstrip(':')
                        value = spec_rows[i + 1].get_text(strip=True)
                        if label and value:
                            specs[label] = value

            details['specifications'] = specs

            # Extract availability
            availability = 'Available'
            qty_elem = soup.select_one('span.qtyTxt, div.d-quantity__availability')
            if qty_elem:
                qty_text = qty_elem.get_text(strip=True)
                if 'available' in qty_text.lower():
                    availability = qty_text
                elif re.search(r'\d+\s*available', qty_text, re.I):
                    availability = qty_text

            if soup.find(string=re.compile(r'sold out|no longer available', re.I)):
                availability = 'Sold Out'

            details['availability'] = availability

            print(f"      [+] Extracted {len(details['features'])} features, {len(specs)} specs")

        except Exception as e:
            print(f"      [!] Error fetching details: {e}")
            import traceback
            traceback.print_exc()

        return details

    def cleanup(self):
        """Cleanup crawler"""
        if self.crawler:
            asyncio.run(self._cleanup_async())

    async def _cleanup_async(self):
        """Async cleanup"""
        if self.crawler:
            await self.crawler.close()
            self.crawler = None
