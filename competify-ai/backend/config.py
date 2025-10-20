import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    SCRAPERAPI_KEY = os.getenv("SCRAPERAPI_KEY", "")  # Optional: for anti-bot protection
    ETSY_API_KEY = os.getenv("ETSY_API_KEY", "")  # Get from https://www.etsy.com/developers/
    
    # Scraper Settings
    REQUEST_TIMEOUT = 10
    MAX_RETRIES = 3
    RETRY_DELAY = 2
    
    # User Agents (rotate to avoid detection)
    USER_AGENTS = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    ]
    
    # Scraping Limits
    MAX_PRODUCTS_PER_SEARCH = 50
    PAGE_LOAD_TIMEOUT = 15

config = Config()