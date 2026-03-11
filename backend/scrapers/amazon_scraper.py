# backend/scrapers/amazon_scraper.py
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time
import random
import logging
import re
import sys
import os

if sys.platform == 'win32':
    os.environ['PATH'] += os.pathsep + os.path.dirname(sys.executable)

logger = logging.getLogger(__name__)

class AmazonScraper:
    def __init__(self):
        self.driver = None
    
    def _get_driver(self):
        chrome_options = Options()
        chrome_options.add_argument('--headless=new')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        ]
        chrome_options.add_argument(f'user-agent={random.choice(user_agents)}')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=chrome_options)
    
    def clean_price(self, price_text):
        if not price_text:
            return None
        cleaned = re.sub(r'[^\d]', '', str(price_text))
        return int(cleaned) if cleaned else None
    
    def scrape(self, query, max_items=1):
        """Scrape Amazon for products - more robust for broad searches"""
        url = f"https://www.amazon.in/s?k={query.replace(' ', '+')}"
        products = []
        driver = None
        
        try:
            driver = self._get_driver()
            logger.info(f"🚀 Loading Amazon: {url}")
            driver.get(url)
            
            time.sleep(random.uniform(3, 4))
            
            # Scroll to load products
            driver.execute_script("window.scrollTo(0, 500);")
            time.sleep(1)
            driver.execute_script("window.scrollTo(0, 1000);")
            time.sleep(1)
            
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # Find product containers - multiple selectors for reliability
            items = []
            selectors = [
                'div[data-component-type="s-search-result"]',
                '.s-result-item',
                '[data-asin]:not([data-asin=""])'
            ]
            
            for selector in selectors:
                items = soup.select(selector)
                if items:
                    logger.info(f"✅ Found {len(items)} items with selector: {selector}")
                    break
            
            # Try to find ANY valid product (check up to 10 items)
            for i, item in enumerate(items[:10]):
                try:
                    logger.info(f"Checking item {i+1} for valid data")
                    
                    # Extract title - try multiple selectors
                    title = None
                    title_selectors = ['h2 span', 'h2 a span', '.a-text-normal']
                    for selector in title_selectors:
                        title_elem = item.select_one(selector)
                        if title_elem:
                            title = title_elem.text.strip()
                            if title and len(title) > 5:
                                break
                    
                    if not title:
                        continue
                    
                    # Extract price - try multiple methods
                    price = None
                    
                    # Method 1: Direct price selectors
                    price_selectors = ['.a-price-whole', '.a-price .a-offscreen', '.a-price']
                    for selector in price_selectors:
                        price_elem = item.select_one(selector)
                        if price_elem:
                            price_text = price_elem.text.strip()
                            price = self.clean_price(price_text)
                            if price:
                                break
                    
                    # Method 2: Look for any price-like text
                    if not price:
                        all_text = item.get_text()
                        price_match = re.search(r'[₹]\s*([\d,]+)', all_text)
                        if price_match:
                            price = self.clean_price(price_match.group(1))
                    
                    if not price:
                        continue
                    
                    # Extract image
                    img_elem = item.select_one('img.s-image') or item.select_one('img')
                    image = img_elem['src'] if img_elem else ''
                    
                    # Extract link - try multiple methods
                    link = ''
                    
                    # Method 1: h2 a
                    link_elem = item.select_one('h2 a')
                    if link_elem and link_elem.get('href'):
                        href = link_elem['href']
                        if href.startswith('http'):
                            link = href
                        elif href.startswith('/'):
                            link = f"https://amazon.in{href}"
                    
                    # Method 2: any link with /dp/
                    if not link:
                        all_links = item.find_all('a', href=True)
                        for a in all_links:
                            href = a['href']
                            if '/dp/' in href or '/product/' in href:
                                if href.startswith('http'):
                                    link = href
                                elif href.startswith('/'):
                                    link = f"https://amazon.in{href}"
                                else:
                                    link = f"https://amazon.in/{href}"
                                break
                    
                    # If still no link, create a search link as fallback
                    if not link:
                        link = f"https://www.amazon.in/s?k={query.replace(' ', '+')}"
                        logger.info("⚠️ Using fallback search link")
                    
                    # Extract rating (optional)
                    rating_elem = item.select_one('.a-icon-alt')
                    rating = rating_elem.text if rating_elem else 'No ratings'
                    
                    # Create product even with fallback link
                    product = {
                        'title': title[:200],  # Limit title length
                        'price': price,
                        'currency': '₹',
                        'image': image,
                        'link': link,
                        'rating': rating,
                        'store': 'Amazon'
                    }
                    products.append(product)
                    logger.info(f"✅ Selected Amazon product: {title[:50]}... - ₹{price}")
                    break  # Stop after finding one valid product
                    
                except Exception as e:
                    logger.error(f"Error checking item {i+1}: {e}")
                    continue
            
        except Exception as e:
            logger.error(f"Amazon scraping error: {e}")
        finally:
            if driver:
                driver.quit()
        
        if not products:
            logger.warning("⚠️ No products found on Amazon, returning fallback")
            # Return a fallback product so frontend shows something
            products.append({
                'title': f'{query} on Amazon',
                'price': 0,
                'currency': '₹',
                'image': '',
                'link': f'https://www.amazon.in/s?k={query.replace(" ", "+")}',
                'rating': 'Check on Amazon',
                'store': 'Amazon'
            })
        
        logger.info(f"🏁 Returning {len(products)} Amazon product")
        return products

amazon_scraper = AmazonScraper()

def scrape_amazon(query):
    return amazon_scraper.scrape(query)