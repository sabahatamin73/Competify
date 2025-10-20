"""Amazon scraper using Crawl4AI - Same fields as amazon_scrapper.py"""
from typing import List, Dict
from bs4 import BeautifulSoup
import re
import asyncio


class AmazonCrawl4AI:
    """Amazon scraper using Crawl4AI for free web scraping"""

    BASE_URL = "https://www.amazon.com"

    def __init__(self):
        self.crawler = None

    async def _init_crawler(self):
        """Initialize Crawl4AI crawler"""
        if self.crawler is None:
            from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig
            import sys
            import io

            # Fix Windows encoding issues by setting UTF-8
            if sys.platform == 'win32':
                try:
                    sys.stdout.reconfigure(encoding='utf-8')
                    sys.stderr.reconfigure(encoding='utf-8')
                except:
                    # Fallback: wrap stdout/stderr with UTF-8
                    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
                    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

            # Configure browser to avoid detection with realistic headers
            browser_config = BrowserConfig(
                headless=True,
                verbose=False,
                extra_args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-web-security',
                    '--disable-features=IsolateOrigins,site-per-process'
                ],
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                headers={
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                    "Accept-Language": "en-US,en;q=0.9",
                    "Accept-Encoding": "gzip, deflate, br",
                    "DNT": "1",
                    "Connection": "keep-alive",
                    "Upgrade-Insecure-Requests": "1",
                    "Sec-Fetch-Dest": "document",
                    "Sec-Fetch-Mode": "navigate",
                    "Sec-Fetch-Site": "none",
                    "Cache-Control": "max-age=0"
                }
            )

            self.crawler = AsyncWebCrawler(config=browser_config)
            await self.crawler.start()

    def search(self, query: str, max_results: int = 20, fetch_details: bool = True) -> List[Dict]:
        """
        Search Amazon for products

        Note: This is a synchronous wrapper around the async implementation
        """
        return asyncio.run(self._search_async(query, max_results, fetch_details))

    async def _search_async(self, query: str, max_results: int = 20, fetch_details: bool = True) -> List[Dict]:
        """Async search Amazon for products"""
        products = []
        search_url = f"{self.BASE_URL}/s?k={query.replace(' ', '+')}"

        print(f"[*] Scraping Amazon (via Crawl4AI - FREE): {search_url}")

        try:
            # Initialize crawler
            await self._init_crawler()

            # Crawl the page with wait for content to load
            print(f"   [*] Fetching with Crawl4AI...")

            from crawl4ai import CrawlerRunConfig

            run_config = CrawlerRunConfig(
                wait_for="css:[data-component-type='s-search-result']",
                delay_before_return_html=3.0,
                page_timeout=60000,
                js_code=[
                    # Remove webdriver properties
                    "delete navigator.webdriver;",
                    "Object.defineProperty(navigator, 'webdriver', {get: () => undefined});",
                    # Scroll to trigger lazy loading
                    "window.scrollTo(0, document.body.scrollHeight/2);",
                    "await new Promise(r => setTimeout(r, 1500));",
                    "window.scrollTo(0, document.body.scrollHeight);"
                ]
            )

            result = await self.crawler.arun(url=search_url, config=run_config)

            if not result.success:
                print(f"[X] Failed to fetch: {result.error_message}")
                return products

            html = result.html
            soup = BeautifulSoup(html, 'lxml')

            # Check for Amazon error pages (503, captcha, etc.)
            error_indicators = [
                soup.find('title', string=re.compile(r'Sorry.*Something went wrong', re.I)),
                soup.find('form', {'action': re.compile(r'/errors/validateCaptcha', re.I)}),
                'To discuss automated access to Amazon data please contact' in html
            ]

            if any(error_indicators):
                print("[X] Amazon blocked the request - detected error/captcha page")
                print("    Try these solutions:")
                print("    1. Add delays between requests")
                print("    2. Use residential proxies")
                print("    3. Reduce the scraping frequency")
                print("    4. Try running with headless=False to debug")
                return products

            # Save HTML for debugging
            with open('amazon_crawl4ai_fetch.html', 'w', encoding='utf-8') as f:
                f.write(soup.prettify())
            print("[+] Saved HTML to amazon_crawl4ai_fetch.html")

            # Find product containers
            product_elements = soup.select('[data-component-type="s-search-result"]')

            if not product_elements:
                product_elements = soup.select('div[data-asin]:not([data-asin=""])')

            print(f"[+] Found {len(product_elements)} products on Amazon")

            for element in product_elements[:max_results]:
                try:
                    product = self.extract_product(element)
                    if product and product.get('name') and product['name'] != 'N/A':
                        # Fetch detailed information from product page if requested
                        if fetch_details and product.get('url'):
                            print(f"   [*] Fetching details for: {product['name'][:40]}...")
                            details = await self.get_product_details_async(product['url'])
                            product.update(details)
                        elif fetch_details:
                            print(f"   [!] Skipping details - no URL for: {product['name'][:40]}")

                        products.append(product)
                        print(f"   [+] {product['name'][:50]}... | {product['price']} | Rating:{product['rating']} | Features: {len(product.get('features', []))}")
                except Exception as e:
                    print(f"[!] Error extracting product: {e}")
                    continue

            print(f"[+] Successfully extracted {len(products)} products with complete data")

        except Exception as e:
            print(f"[X] Error during scraping: {e}")
            import traceback
            traceback.print_exc()

        return products

    def extract_product(self, element) -> Dict:
        """Extract product information from search result"""

        # Product name
        name = 'N/A'
        name_selectors = [
            'h2 a span',
            'h2 span',
            '.a-size-medium.a-color-base.a-text-normal',
            '.a-size-base-plus.a-color-base.a-text-normal',
            'h2.a-size-mini span'
        ]

        for selector in name_selectors:
            name_elem = element.select_one(selector)
            if name_elem and name_elem.text.strip():
                name = name_elem.text.strip()
                break

        # Price extraction
        price = 'N/A'

        # Method 1: Standard Amazon price structure
        price_container = element.find('span', {'class': 'a-price'})
        if price_container:
            offscreen = price_container.find('span', {'class': 'a-offscreen'})
            if offscreen:
                price = offscreen.text.strip()
            else:
                whole = price_container.find('span', {'class': 'a-price-whole'})
                fraction = price_container.find('span', {'class': 'a-price-fraction'})
                if whole:
                    whole_text = whole.text.strip().replace(',', '').replace('.', '')
                    if fraction:
                        price = f"${whole_text}.{fraction.text.strip()}"
                    else:
                        price = f"${whole_text}"

        # Method 2: Search in text for price pattern
        if price == 'N/A':
            all_text = element.get_text(separator=' ', strip=True)
            price_patterns = [
                r'\$\d{1,3}(?:,\d{3})*(?:\.\d{2})',
                r'\$\d+\.\d{2}',
                r'\$\d+'
            ]

            for pattern in price_patterns:
                matches = re.findall(pattern, all_text)
                if matches:
                    price = matches[0]
                    break

        # Clean up price
        if price != 'N/A':
            price = ' '.join(price.split())
            if not price.startswith('$'):
                if price.replace('.', '').replace(',', '').isdigit():
                    price = f"${price}"

        # Rating
        rating = 'N/A'
        rating_selectors = [
            '.a-icon-star-small span.a-icon-alt',
            'i.a-icon-star-small span',
            'span[aria-label*="out of"]',
            '.a-icon-alt'
        ]

        for selector in rating_selectors:
            rating_elem = element.select_one(selector)
            if rating_elem:
                rating_text = rating_elem.text.strip() if hasattr(rating_elem, 'text') else rating_elem.get('aria-label', '')
                match = re.search(r'(\d+\.?\d*)', rating_text)
                if match:
                    rating = match.group(1)
                    break

        # Reviews count
        reviews_count = '0'

        review_elem = element.find(attrs={'aria-label': re.compile(r'\d+\s*ratings?', re.I)})
        if review_elem:
            aria_text = review_elem.get('aria-label', '')
            match = re.search(r'(\d{1,3}(?:,\d{3})*)', aria_text)
            if match:
                reviews_count = match.group(1).replace(',', '')

        if reviews_count == '0':
            review_selectors = [
                'span.a-size-base.s-underline-text',
                'span[aria-label*="ratings"]',
                '.a-size-base.s-underline-text',
                'a span.a-size-base',
                'span.a-size-small'
            ]

            for selector in review_selectors:
                reviews_elem = element.select_one(selector)
                if reviews_elem:
                    reviews_text = reviews_elem.text.strip()
                    match = re.search(r'(\d{1,3}(?:,\d{3})*)', reviews_text)
                    if match:
                        reviews_count = match.group(1).replace(',', '')
                        break

        if reviews_count == '0':
            element_text = element.get_text()
            patterns = [
                r'\((\d{1,3}(?:,\d{3})*)\)',
                r'(\d{1,3}(?:,\d{3})*)\s*ratings?',
            ]

            for pattern in patterns:
                match = re.search(pattern, element_text)
                if match:
                    reviews_count = match.group(1).replace(',', '')
                    break

        # Product URL
        product_url = ''
        link_selectors = [
            'h2 a',
            'a.a-link-normal.s-no-outline',
            'a.a-link-normal.a-text-normal'
        ]

        for selector in link_selectors:
            link_elem = element.select_one(selector)
            if link_elem and link_elem.get('href'):
                href = link_elem['href']
                if href.startswith('http'):
                    product_url = href
                elif href.startswith('/'):
                    product_url = f"{self.BASE_URL}{href}"
                break

        # Image
        image_url = ''
        img_selectors = [
            'img.s-image',
            'img[data-image-latency]',
            'img.s-product-image',
            '.s-image-container img'
        ]

        for selector in img_selectors:
            img_elem = element.select_one(selector)
            if img_elem and img_elem.get('src'):
                image_url = img_elem['src']
                break

        # ASIN
        asin = element.get('data-asin', 'N/A')

        # Prime availability
        prime = bool(element.select_one('i.a-icon-prime'))

        # Sponsored tag
        sponsored = bool(element.select_one('span.s-label-popover-default'))

        # Extract basic features from search results (if available)
        # Note: Amazon search results rarely show product features.
        # Features are best extracted from product detail pages (fetch_details=True)
        features = []

        # Try to find actual product feature text in search results (rare)
        # Exclude shipping, delivery, popularity metadata
        exclude_patterns = [
            r'delivery|ships to|bought in past|free.*return',
            r'^\d+[KkMm]?\+',  # Starts with numbers like "10K+"
            r'prime|subscribe|save \d+%',
            r'^[A-Z][a-z]{2},\s*[A-Z][a-z]{2}\s*\d+$',  # Date format like "Fri, Oct 24"
        ]

        # Look for product-specific text snippets
        snippet_elems = element.select('.a-size-base:not(.a-link-normal)')
        for elem in snippet_elems:
            text = elem.get_text(strip=True)

            # Filter out non-feature content
            is_excluded = False
            for pattern in exclude_patterns:
                if re.search(pattern, text, re.I):
                    is_excluded = True
                    break

            # Only include meaningful product feature text
            if (text and len(text) > 20 and len(text) < 200 and
                not is_excluded and
                'out of 5 stars' not in text.lower() and
                not re.match(r'^[\d\s\$\.,\-\+]+$', text)):
                if text not in features:
                    features.append(text)
                    if len(features) >= 3:
                        break

        return {
            'source': 'Amazon',
            'name': name,
            'price': price,
            'rating': rating,
            'reviews_count': reviews_count,
            'url': product_url,
            'image_url': image_url,
            'product_id': asin,
            'prime': prime,
            'sponsored': sponsored,
            'features': features  # Will be populated from search results or updated from detail page
        }

    async def get_product_details_async(self, product_url: str) -> Dict:
        """Get detailed information about a specific product"""

        print(f"   [*] Fetching product details...")

        from crawl4ai import CrawlerRunConfig
        import asyncio

        # Add small delay to avoid rate limiting
        await asyncio.sleep(1.5)

        run_config = CrawlerRunConfig(
            delay_before_return_html=2.0,
            page_timeout=60000,
            js_code=[
                "delete navigator.webdriver;",
                "Object.defineProperty(navigator, 'webdriver', {get: () => undefined});",
            ]
        )

        result = await self.crawler.arun(url=product_url, config=run_config)

        if not result.success:
            print(f"      [X] Failed to fetch product page")
            return {}

        soup = BeautifulSoup(result.html, 'lxml')
        details = {}

        # Features
        features = []

        # Method 0: Look specifically for "About this item" section (most reliable)
        # Try primary selector
        about_section = soup.find('div', {'id': 'feature-bullets'})

        # If not found, try looking for h2 with "About this item" text, then get sibling ul
        if not about_section:
            about_heading = soup.find(['h2', 'h1', 'div'], string=re.compile(r'About this item', re.I))
            if about_heading:
                # Look for ul sibling or child
                about_section = about_heading.find_next_sibling('ul')
                if not about_section:
                    about_section = about_heading.find_parent().find('ul')
                if not about_section:
                    about_section = about_heading.find_parent('div')

        if about_section:
            # If about_section is already a ul, use it directly
            if about_section.name == 'ul':
                about_list = about_section
            else:
                about_list = about_section.find('ul')

            if about_list:
                about_items = about_list.find_all('li', recursive=False)
                for li in about_items:
                    # Get text from span.a-list-item if exists, otherwise get all text
                    span = li.find('span', {'class': 'a-list-item'})
                    text = span.get_text(strip=True) if span else li.get_text(strip=True)

                    # Common product specification patterns to exclude
                    spec_patterns = [
                        r'Package Dimensions\s*:',
                        r'Item model number\s*:',
                        r'Department\s*:',
                        r'Date First Available\s*:',
                        r'Manufacturer\s*:',
                        r'ASIN\s*:',
                        r'Country of Origin\s*:',
                        r'Item Weight\s*:',
                        r'Product Dimensions\s*:',
                        r'Best Sellers Rank\s*:',
                        r'Customer Reviews\s*:',
                        r'Shipping Weight\s*:',
                        r'UPC\s*:',
                        r'Brand\s*:',
                        r'Color\s*:',
                        r'Size\s*:',
                        r'Material\s*:',
                        r'^\s*\d+\.?\d*\s*x\s*\d+\.?\d*\s*x\s*\d+\.?\d*',  # Dimensions pattern
                        r'^\s*\d+\.?\d*\s*(ounces|pounds|inches|cm|mm)',  # Weight/size pattern
                    ]

                    # Check if text matches any specification pattern
                    is_specification = any(re.search(pattern, text, re.I) for pattern in spec_patterns)

                    # Filter out unwanted items (specs, model fit text, etc.)
                    if (text and
                        len(text) > 10 and
                        not is_specification and
                        not text.startswith('›') and
                        not re.search(r'Make sure|this fits|entering your model', text, re.I)):
                        features.append(text)

                print(f"      [+] Found {len(features)} features from 'About this item'")

        # Method 1: Modern Amazon structure - Search for ul elements with feature-like li items (fallback)
        if not features:
            uls = soup.find_all('ul', limit=100)
            for ul in uls:
                lis = ul.find_all('li', recursive=False)
                if len(lis) >= 3:  # At least 3 items looks like features
                    # Get sample text to check if it's product features
                    sample_texts = [li.get_text(strip=True) for li in lis[:3]]
                    sample = sample_texts[0] if sample_texts else ""

                    # Check if this UL contains price/stock data (skip it)
                    contains_pricing = any(
                        re.search(r'pkr|rs\.?\s*\d+|₨\s*\d+|\$\s*\d+|in stock|out of stock|percent saving', text, re.I)
                        for text in sample_texts
                    )

                    # Check if this looks like product features (not navigation, not prices)
                    if (len(sample) > 20 and
                        not contains_pricing and
                        'shift' not in sample.lower() and
                        'customer' not in sample.lower() and
                        'jewelry' not in sample.lower() and  # Skip breadcrumbs
                        'clothing' not in sample.lower() and
                        'breadcrumb' not in str(ul.get('class', [])).lower() and
                        not sample.startswith('$')):

                        # Extract features from this list
                        for li in lis:
                            text = li.get_text(strip=True)

                            # Filter out individual items that look like prices or stock info
                            is_valid_feature = (
                                text and
                                len(text) > 15 and
                                not re.search(r'pkr|rs\.?\s*\d+|₨\s*\d+|\$\s*\d+', text, re.I) and
                                'in stock' not in text.lower() and
                                'out of stock' not in text.lower() and
                                'percent saving' not in text.lower() and
                                not re.match(r'^\s*[\d,\.]+\s*$', text)  # Just numbers
                            )

                            if is_valid_feature:
                                features.append(text)

                        # If we found features, stop searching
                        if len(features) >= 3:
                            break

        # Method 2: Legacy - Feature bullets section (for older pages)
        if not features:
            feature_section = soup.find(id='feature-bullets')
            if feature_section:
                feature_bullets = feature_section.select('li span.a-list-item')
                features = [f.text.strip() for f in feature_bullets if f.text.strip() and len(f.text.strip()) > 10]

        # Method 3: Alternative feature bullets
        if not features:
            feature_bullets = soup.select('#feature-bullets ul li')
            for li in feature_bullets:
                text = li.get_text(strip=True)
                if text and len(text) > 10 and not text.startswith('›'):
                    features.append(text)

        # Clean up features
        cleaned_features = []
        for feat in features:
            if not re.search(r'Make sure|this fits|entering your model', feat, re.I):
                cleaned_features.append(feat)

        details['features'] = cleaned_features[:10]

        # Description
        description_selectors = [
            '#productDescription p',
            '#feature-bullets',
            '.a-section.a-spacing-medium.a-spacing-top-small'
        ]

        for selector in description_selectors:
            description = soup.select_one(selector)
            if description:
                details['description'] = description.text.strip()
                break

        if 'description' not in details:
            details['description'] = ''

        # Specifications
        specs = {}
        spec_rows = soup.select('#productDetails_detailBullets_sections1 tr')

        for row in spec_rows:
            key = row.select_one('th')
            value = row.select_one('td')
            if key and value:
                specs[key.text.strip()] = value.text.strip()

        # Alternative spec location
        if not specs:
            spec_table = soup.select('#productDetails_techSpec_section_1 tr')
            for row in spec_table:
                cells = row.select('th, td')
                if len(cells) == 2:
                    specs[cells[0].text.strip()] = cells[1].text.strip()

        details['specifications'] = specs

        # Brand
        brand = soup.select_one('#bylineInfo')
        if brand:
            details['brand'] = brand.text.strip().replace('Visit the ', '').replace(' Store', '')

        # Availability
        availability = soup.select_one('#availability span')
        if availability:
            details['availability'] = availability.text.strip()

        # Category extraction from breadcrumbs
        category_info = self._extract_category_from_breadcrumbs(soup)
        if category_info:
            details['category'] = category_info.get('category')
            details['subcategory'] = category_info.get('subcategory')
            details['breadcrumbs'] = category_info.get('breadcrumbs')

        return details

    def _extract_category_from_breadcrumbs(self, soup) -> dict:
        """Extract category information from Amazon breadcrumbs"""
        category_info = {}

        # Try multiple breadcrumb selectors
        breadcrumb_selectors = [
            '#wayfinding-breadcrumbs_feature_div ul li',
            '.a-breadcrumb li',
            '#wayfinding-breadcrumbs_container li',
            '[data-a-carousel-options] li'
        ]

        breadcrumb_items = []
        for selector in breadcrumb_selectors:
            elements = soup.select(selector)
            if elements:
                for elem in elements:
                    # Get text, skip "›" separators
                    link = elem.find('a')
                    if link:
                        text = link.get_text(strip=True)
                        if text and text != '›':
                            breadcrumb_items.append(text)
                break

        # Store full breadcrumb path
        if breadcrumb_items:
            category_info['breadcrumbs'] = breadcrumb_items

            # Extract category and subcategory from breadcrumbs
            # Typical structure: Home > Main Category > Subcategory > ... > Product Type
            # Filter out "Home" and generic paths
            filtered_crumbs = [c for c in breadcrumb_items if c.lower() not in ['home', 'all departments']]

            if len(filtered_crumbs) >= 1:
                # Main category logic
                main_cat = filtered_crumbs[0].lower()

                # Map Amazon categories to our schema
                if any(keyword in main_cat for keyword in ['men', 'boy']):
                    category_info['category'] = 'men'
                elif any(keyword in main_cat for keyword in ['women', 'girl', 'ladies']):
                    category_info['category'] = 'women'
                elif any(keyword in main_cat for keyword in ['clothing', 'shoes', 'jewelry', 'accessories']):
                    # Check deeper levels for gender
                    if len(filtered_crumbs) >= 2:
                        second_level = filtered_crumbs[1].lower()
                        if any(keyword in second_level for keyword in ['men', 'boy']):
                            category_info['category'] = 'men'
                        elif any(keyword in second_level for keyword in ['women', 'girl', 'ladies']):
                            category_info['category'] = 'women'
                        else:
                            category_info['category'] = 'accessories'
                    else:
                        category_info['category'] = 'accessories'
                else:
                    category_info['category'] = 'accessories'

                # Subcategory is typically the last or second-to-last breadcrumb
                if len(filtered_crumbs) >= 2:
                    # Use the last breadcrumb as subcategory
                    subcategory_raw = filtered_crumbs[-1].lower()

                    # Clean and normalize subcategory
                    subcategory_map = {
                        'wallet': 'wallets',
                        'handbag': 'handbags',
                        'backpack': 'backpacks',
                        'watch': 'watches',
                        'sunglass': 'sunglasses',
                        'belt': 'belts',
                        'hat': 'hats',
                        'cap': 'caps',
                        'scarf': 'scarves',
                        'glove': 'gloves',
                        'jewelry': 'jewelry',
                        'necklace': 'necklaces',
                        'bracelet': 'bracelets',
                        'ring': 'rings',
                        'earring': 'earrings',
                    }

                    subcategory = 'other'
                    for key, value in subcategory_map.items():
                        if key in subcategory_raw:
                            subcategory = value
                            break

                    # If still 'other', use the raw breadcrumb
                    if subcategory == 'other':
                        subcategory = filtered_crumbs[-1]

                    category_info['subcategory'] = subcategory
                else:
                    category_info['subcategory'] = filtered_crumbs[0] if filtered_crumbs else 'other'

            print(f"      [+] Extracted from breadcrumbs: {category_info.get('category', 'N/A')} > {category_info.get('subcategory', 'N/A')}")
            print(f"      [+] Full path: {' > '.join(breadcrumb_items)}")

        return category_info

    def cleanup(self):
        """Cleanup crawler"""
        if self.crawler:
            try:
                asyncio.run(self._cleanup_async())
            except Exception as e:
                print(f"[!] Warning during cleanup: {e}")
                self.crawler = None

    async def _cleanup_async(self):
        """Async cleanup"""
        if self.crawler:
            try:
                await self.crawler.close()
            except Exception as e:
                print(f"[!] Error closing crawler: {e}")
            finally:
                self.crawler = None
