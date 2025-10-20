import requests
import time
import random
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from config import config

class BaseScraper(ABC):
    """Base class for all scrapers"""
    
    def __init__(self, use_selenium: bool = False):
        self.use_selenium = use_selenium
        self.driver = None
        self.session = requests.Session()
        self.session.headers.update(self._get_headers())
    
    def _get_headers(self) -> Dict[str, str]:
        """Get random user agent headers"""
        return {
            'User-Agent': random.choice(config.USER_AGENTS),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    def _init_selenium(self):
        """Initialize Selenium WebDriver"""
        if not self.driver:
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument(f'user-agent={random.choice(config.USER_AGENTS)}')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    def _close_selenium(self):
        """Close Selenium WebDriver"""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def _fetch_with_requests(self, url: str) -> Optional[str]:
        """Fetch page content using requests"""
        for attempt in range(config.MAX_RETRIES):
            try:
                response = self.session.get(
                    url,
                    timeout=config.REQUEST_TIMEOUT,
                    headers=self._get_headers()
                )
                response.raise_for_status()
                time.sleep(random.uniform(1, 3))  # Random delay
                return response.text
            except requests.RequestException as e:
                print(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt < config.MAX_RETRIES - 1:
                    time.sleep(config.RETRY_DELAY * (attempt + 1))
        return None
    
    def _fetch_with_selenium(self, url: str) -> Optional[str]:
        """Fetch page content using Selenium"""
        try:
            self._init_selenium()
            self.driver.get(url)
            WebDriverWait(self.driver, config.PAGE_LOAD_TIMEOUT).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            time.sleep(random.uniform(2, 4))  # Wait for JS to load
            return self.driver.page_source
        except Exception as e:
            print(f"Selenium fetch failed for {url}: {e}")
            return None
    
    def fetch_page(self, url: str) -> Optional[BeautifulSoup]:
        """Fetch and parse a page"""
        html = self._fetch_with_selenium(url) if self.use_selenium else self._fetch_with_requests(url)
        if html:
            return BeautifulSoup(html, 'lxml')
        return None
    
    @abstractmethod
    def search(self, query: str, max_results: int = 20) -> List[Dict]:
        """Search for products - must be implemented by subclasses"""
        pass
    
    @abstractmethod
    def extract_product(self, element) -> Dict:
        """Extract product data from HTML element"""
        pass
    
    def cleanup(self):
        """Cleanup resources"""
        self._close_selenium()
        self.session.close()