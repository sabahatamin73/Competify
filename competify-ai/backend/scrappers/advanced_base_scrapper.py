"""Advanced base scraper with bot detection evasion"""
import time
import random
from typing import Optional
from bs4 import BeautifulSoup

# Python 3.12+ fix: Inject distutils before any imports
import sys
try:
    import distutils
except ImportError:
    try:
        from setuptools import _distutils
        sys.modules['distutils'] = _distutils
        sys.modules['distutils.cmd'] = _distutils.cmd
        sys.modules['distutils.command'] = _distutils.command
        sys.modules['distutils.core'] = _distutils.core
        sys.modules['distutils.errors'] = _distutils.errors
    except (ImportError, AttributeError):
        pass

try:
    import undetected_chromedriver as uc
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    UNDETECTED_AVAILABLE = True
except ImportError as e:
    UNDETECTED_AVAILABLE = False
    # Silently fail - Etsy API is preferred anyway

from fake_useragent import UserAgent


class AdvancedBaseScraper:
    """Base scraper with advanced bot evasion techniques"""

    def __init__(self):
        self.driver = None
        self.ua = UserAgent()

    def _init_undetected_chrome(self):
        """Initialize undetected Chrome driver"""
        if not UNDETECTED_AVAILABLE:
            raise ImportError("undetected-chromedriver not installed")

        if not self.driver:
            options = uc.ChromeOptions()

            # Basic options
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-blink-features=AutomationControlled')

            # Headless mode (optional - sometimes headless gets detected)
            # options.add_argument('--headless=new')

            # Disable automation flags
            options.add_argument('--disable-infobars')
            options.add_argument('--disable-extensions')

            # Random user agent
            options.add_argument(f'user-agent={self.ua.random}')

            # Window size (important - bots often have small windows)
            options.add_argument('--window-size=1920,1080')

            # Additional stability options
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-software-rasterizer')
            options.add_argument('--disable-dev-tools')
            options.add_argument('--no-first-run')
            options.add_argument('--no-default-browser-check')
            options.add_argument('--disable-background-networking')

            # Disable images for faster loading (optional)
            # prefs = {"profile.managed_default_content_settings.images": 2}
            # options.add_experimental_option("prefs", prefs)

            try:
                # Create undetected Chrome driver with error handling
                print("   [*] Initializing Chrome browser...")
                self.driver = uc.Chrome(
                    options=options,
                    version_main=None,
                    use_subprocess=True  # More stable on Windows
                )

                # Additional stealth techniques
                self.driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                    'source': '''
                        Object.defineProperty(navigator, 'webdriver', {
                            get: () => undefined
                        });

                        // Override permissions
                        const originalQuery = window.navigator.permissions.query;
                        window.navigator.permissions.query = (parameters) => (
                            parameters.name === 'notifications' ?
                                Promise.resolve({ state: Notification.permission }) :
                                originalQuery(parameters)
                        );

                        // Chrome runtime
                        window.chrome = {
                            runtime: {}
                        };

                        // Languages
                        Object.defineProperty(navigator, 'languages', {
                            get: () => ['en-US', 'en']
                        });

                        // Plugins
                        Object.defineProperty(navigator, 'plugins', {
                            get: () => [1, 2, 3, 4, 5]
                        });
                    '''
                })

                print("[+] Undetected Chrome driver initialized")

            except Exception as e:
                print(f"[!] Failed to initialize undetected Chrome: {e}")
                raise

    def _human_like_delay(self, min_seconds=1, max_seconds=3):
        """Add human-like random delay"""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)

    def _scroll_page(self):
        """Simulate human scrolling behavior"""
        if not self.driver:
            return

        try:
            # Get page height
            total_height = self.driver.execute_script("return document.body.scrollHeight")

            # Scroll in chunks
            current_position = 0
            while current_position < total_height:
                # Random scroll amount
                scroll_amount = random.randint(200, 500)
                current_position += scroll_amount

                self.driver.execute_script(f"window.scrollTo(0, {current_position});")

                # Human-like pause
                time.sleep(random.uniform(0.1, 0.3))

                # Update total height (in case page loaded more content)
                total_height = self.driver.execute_script("return document.body.scrollHeight")

                # Don't scroll forever
                if current_position > 3000:
                    break

        except Exception as e:
            print(f"Scroll error: {e}")

    def _move_mouse_randomly(self):
        """Simulate random mouse movements (requires action chains)"""
        if not self.driver:
            return

        try:
            from selenium.webdriver.common.action_chains import ActionChains

            actions = ActionChains(self.driver)

            # Random movements
            for _ in range(3):
                x_offset = random.randint(-100, 100)
                y_offset = random.randint(-100, 100)
                actions.move_by_offset(x_offset, y_offset)
                actions.pause(random.uniform(0.1, 0.3))

            actions.perform()

        except Exception as e:
            print(f"Mouse movement error: {e}")

    def fetch_page_advanced(self, url: str, wait_for_selector: str = None, max_wait: int = 10) -> Optional[BeautifulSoup]:
        """
        Fetch page with advanced bot evasion

        Args:
            url: URL to fetch
            wait_for_selector: CSS selector to wait for (optional)
            max_wait: Maximum seconds to wait for page load
        """
        try:
            self._init_undetected_chrome()

            print(f"   [*] Navigating to URL...")
            self.driver.get(url)

            # Wait for page to start loading
            self._human_like_delay(2, 4)

            # Scroll to simulate human behavior
            print(f"   [*] Simulating human scrolling...")
            self._scroll_page()

            # Wait for specific element if provided
            if wait_for_selector:
                print(f"   [*] Waiting for selector: {wait_for_selector}")
                try:
                    WebDriverWait(self.driver, max_wait).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, wait_for_selector))
                    )
                    print(f"   [+] Selector found!")
                except Exception as e:
                    print(f"   [!] Selector not found: {e}")

            # Additional wait for JavaScript
            self._human_like_delay(2, 3)

            # Get page source
            html = self.driver.page_source

            if html:
                return BeautifulSoup(html, 'lxml')
            return None

        except Exception as e:
            print(f"   [!] Error fetching page: {e}")
            return None

    def cleanup(self):
        """Close browser and cleanup"""
        if self.driver:
            try:
                # Try graceful shutdown first
                self.driver.quit()
                time.sleep(0.5)  # Give it time to cleanup
                print("   [+] Browser closed")
            except OSError as e:
                # Windows handle errors are common and can be ignored
                if "WinError 6" in str(e) or "invalid" in str(e).lower():
                    pass  # Ignore Windows handle errors
                else:
                    print(f"   [!] Error closing browser: {e}")
            except Exception as e:
                print(f"   [!] Error closing browser: {e}")
            finally:
                self.driver = None
