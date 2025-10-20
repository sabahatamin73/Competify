"""Etsy scraper using Official API - DataDome blocks web scraping"""
from typing import List, Dict
import requests
import re
from config import config


class EtsyCrawl4AI:
    """
    Etsy scraper using Official Etsy API v3

    NOTE: Etsy uses DataDome CAPTCHA which blocks web scraping (including Crawl4AI).
    This implementation uses the official Etsy API instead - it's FREE and fast!

    Get your API key from: https://www.etsy.com/developers/
    """

    BASE_URL = "https://openapi.etsy.com/v3/application"

    def __init__(self):
        self.api_key = config.ETSY_API_KEY
        if not self.api_key:
            raise ValueError("ETSY_API_KEY not found in config. Get it from https://www.etsy.com/developers/")

        self.headers = {
            'x-api-key': self.api_key
        }

    def search(self, query: str, max_results: int = 20, fetch_details: bool = True) -> List[Dict]:
        """
        Search Etsy for products using official API

        Args:
            query: Search query
            max_results: Maximum number of results
            fetch_details: Whether to fetch detailed info (ignored - API returns details)

        Returns:
            List of products with same fields as other scrapers
        """
        products = []

        print(f"[*] Searching Etsy API for: '{query}' (Official API - FREE & FAST)")

        try:
            url = f"{self.BASE_URL}/listings/active"

            params = {
                'keywords': query,
                'limit': min(max_results, 100),
                'includes': 'Images,Shop',
                'sort_on': 'score',
                'sort_order': 'desc'
            }

            print(f"   [*] API Request: {url}")

            response = requests.get(url, headers=self.headers, params=params, timeout=10)

            if response.status_code == 401:
                print("[!] ERROR: Invalid API key")
                return products

            if response.status_code != 200:
                print(f"[!] API Error: {response.status_code}")
                return products

            data = response.json()
            listings = data.get('results', [])
            count = data.get('count', 0)

            print(f"[+] Found {count} listings from Etsy API")

            for listing in listings[:max_results]:
                try:
                    product = self._extract_product(listing)
                    if product:
                        products.append(product)

                        # Show field status
                        has_desc = 'Y' if (product.get('description') and len(product['description']) > 50) else 'N'
                        has_feat = f"{len(product.get('features', []))}" if product.get('features') else '0'
                        has_specs = f"{len(product.get('specifications', {}))}" if product.get('specifications') else '0'

                        print(f"   [+] {product['name'][:40]}... | {product['price']} | D:{has_desc} F:{has_feat} S:{has_specs}")
                except Exception as e:
                    print(f"[!] Error extracting product: {e}")
                    continue

            print(f"[+] Successfully extracted {len(products)} products")

        except requests.exceptions.Timeout:
            print("[!] Request timed out")
        except requests.exceptions.RequestException as e:
            print(f"[!] Request error: {e}")
        except Exception as e:
            print(f"[!] Error during API call: {e}")
            import traceback
            traceback.print_exc()

        return products

    def _extract_product(self, listing: Dict) -> Dict:
        """Extract product data from API listing response"""

        # Basic fields
        listing_id = str(listing.get('listing_id', ''))
        title = listing.get('title', 'N/A')
        url = listing.get('url', '')

        # Price
        price_value = listing.get('price', {})
        if isinstance(price_value, dict):
            amount = price_value.get('amount', 0)
            divisor = price_value.get('divisor', 100)
            currency = price_value.get('currency_code', 'USD')
            price = f"${amount / divisor:.2f}"
        else:
            price = 'N/A'

        # Rating - Not available in search results
        rating = 'N/A'

        # Reviews count - Use num_favorers as proxy
        reviews_count = str(listing.get('num_favorers', 0))

        # Images
        images = listing.get('images', [])
        image_url = ''
        if images and len(images) > 0:
            image_url = images[0].get('url_fullxfull', images[0].get('url_570xN', ''))

        # Shop information
        shop = listing.get('shop', {})
        shop_name = shop.get('shop_name', 'N/A') if shop else 'N/A'

        # Brand (same as shop on Etsy)
        brand = f"Shop: {shop_name}" if shop_name != 'N/A' else 'N/A'

        # Description - This is the KEY field we want!
        description = listing.get('description', '')

        # Features - Extract from description
        features = []
        if description:
            # Remove HTML tags
            clean_desc = re.sub(r'<[^>]+>', '', description)

            # Split by newlines, periods, or bullet points
            feature_list = re.split(r'[.\n•\-]', clean_desc)
            features = [f.strip() for f in feature_list if f.strip() and len(f.strip()) > 20][:8]

        # Specifications
        specifications = {}

        materials = listing.get('materials', [])
        if materials:
            specifications['Materials'] = ', '.join(materials)

        tags = listing.get('tags', [])
        if tags:
            specifications['Tags'] = ', '.join(tags[:5])

        # Item dimensions/weight
        item_weight = listing.get('item_weight', None)
        item_length = listing.get('item_length', None)
        item_width = listing.get('item_width', None)
        item_height = listing.get('item_height', None)

        if item_weight:
            specifications['Weight'] = f"{item_weight} {listing.get('item_weight_unit', 'oz')}"

        if item_length and item_width and item_height:
            unit = listing.get('item_dimensions_unit', 'in')
            specifications['Dimensions'] = f"{item_length}x{item_width}x{item_height} {unit}"

        # Availability
        state = listing.get('state', '')
        quantity = listing.get('quantity', 0)

        if state == 'active' and quantity > 0:
            availability = f"In stock ({quantity} available)"
        elif state == 'active':
            availability = "In stock"
        else:
            availability = "Out of stock"

        # Additional fields
        is_customizable = listing.get('is_customizable', False)
        is_digital = listing.get('is_digital', False)
        processing_min = listing.get('processing_min', None)
        processing_max = listing.get('processing_max', None)

        if processing_min and processing_max:
            specifications['Processing Time'] = f"{processing_min}-{processing_max} days"
        elif is_customizable:
            specifications['Customizable'] = 'Yes'

        if is_digital:
            specifications['Type'] = 'Digital Download'

        # Shipping info - Check for free shipping
        free_shipping = False
        shipping_profile = listing.get('shipping_profile', {})
        if shipping_profile:
            # If min_processing_days is 0 and max_processing_days is 0, it might be digital or free
            # Etsy API doesn't directly expose free shipping in basic listing
            pass

        return {
            'source': 'Etsy',
            'name': title,
            'price': price,
            'rating': rating,
            'reviews_count': reviews_count,
            'url': url,
            'image_url': image_url,
            'product_id': listing_id,
            'shop_name': shop_name,
            'brand': brand,
            'sponsored': False,
            'free_shipping': free_shipping,
            'favorited': reviews_count,  # Using favorers count
            'features': features,
            'description': description,
            'specifications': specifications,
            'availability': availability
        }

    def cleanup(self):
        """No cleanup needed for API-based scraper"""
        pass
