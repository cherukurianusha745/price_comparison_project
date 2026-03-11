# backend/scrapers/flipkart_scraper.py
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

class FlipkartScraper:
    def __init__(self):
        self.driver = None
    
    def _get_driver(self):
        chrome_options = Options()
        chrome_options.add_argument('--headless=new')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=chrome_options)
    
    def clean_price(self, price_text):
        if not price_text:
            return None
        cleaned = re.sub(r'[^\d]', '', str(price_text))
        return int(cleaned) if cleaned else None
    
    def extract_price_from_text(self, text):
        if not text:
            return None
        patterns = [
            r'[₹Rs\.\s]*([\d,]+)\s*(?:Rupees?)?',
            r'([\d,]+)\s*(?:Rupees?|₹|Rs\.?)',
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                price_clean = re.sub(r'[^\d]', '', match.group(1))
                if price_clean and len(price_clean) >= 2:
                    return int(price_clean)
        return None
    
    def scrape(self, query, max_items=1):
        """Scrape Flipkart for products - more robust for broad searches"""
        url = f"https://www.flipkart.com/search?q={query.replace(' ', '%20')}"
        products = []
        driver = None
        
        try:
            logger.info(f"🚀 Loading Flipkart: {url}")
            driver = self._get_driver()
            driver.get(url)
            
            time.sleep(3)
            
            # Close popup if exists
            try:
                close_btn = driver.find_elements("xpath", "//button[contains(text(), '✕')]")
                if close_btn:
                    close_btn[0].click()
                    time.sleep(1)
            except:
                pass
            
            # Scroll to load products
            driver.execute_script("window.scrollTo(0, 500);")
            time.sleep(1)
            driver.execute_script("window.scrollTo(0, 1000);")
            time.sleep(1)
            
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # Find products with multiple selectors
            items = []
            selectors = ['div[data-id]', 'div._1AtVbE', 'div._2kHMtA', 'div.CGtC98']
            for selector in selectors:
                items = soup.select(selector)
                if items:
                    logger.info(f"✅ Found items with selector: {selector}")
                    break
            
            logger.info(f"📦 Total items found: {len(items)}")
            
            # Try to find ANY valid product (check up to 10 items)
            for i, item in enumerate(items[:10]):
                try:
                    logger.info(f"Checking item {i+1}")
                    
                    # Title - try multiple selectors
                    title = None
                    title_selectors = ['a.IRpwTa', 'a.s1Q9rs', 'div._4rR01T', 'div._2WkVRV', 'div[data-id] a']
                    for selector in title_selectors:
                        title_elem = item.select_one(selector)
                        if title_elem:
                            title = title_elem.text.strip()
                            if title and len(title) > 5:
                                break
                    
                    if not title:
                        # Try any link with text
                        links = item.find_all('a')
                        for link in links:
                            if link.text and len(link.text.strip()) > 10:
                                title = link.text.strip()
                                break
                    
                    if not title:
                        continue
                    
                    # Price - try multiple methods
                    price = None
                    
                    # Method 1: Direct price selectors
                    price_selectors = ['div.Nx9bqj', 'div._30jeq3', 'div._1_WHN1']
                    for selector in price_selectors:
                        price_elem = item.select_one(selector)
                        if price_elem:
                            price = self.clean_price(price_elem.text)
                            if price:
                                break
                    
                    # Method 2: Regex on item text
                    if not price:
                        item_text = item.get_text()
                        price = self.extract_price_from_text(item_text)
                    
                    # Method 3: Look for any number that could be a price
                    if not price:
                        numbers = re.findall(r'(\d{4,})', item_text)
                        if numbers:
                            price = int(numbers[0])
                    
                    if not price:
                        price = 0  # Fallback price
                    
                    # Image
                    img_elem = item.select_one('img')
                    image = ''
                    if img_elem:
                        image = (img_elem.get('src') or img_elem.get('data-src') or '')
                    
                    # Link
                    link_elem = item.select_one('a')
                    link = ''
                    if link_elem and link_elem.get('href'):
                        href = link_elem['href']
                        if href.startswith('http'):
                            link = href
                        else:
                            link = f"https://www.flipkart.com{href}"
                    
                    # If no link found, create search link
                    if not link:
                        link = f"https://www.flipkart.com/search?q={query.replace(' ', '%20')}"
                    
                    # Rating
                    rating_elem = (item.select_one('div._3LWZlK') or item.select_one('span._2_R_DZ'))
                    rating = rating_elem.text.strip() if rating_elem else 'Check on Flipkart'
                    
                    product = {
                        'title': title[:200],
                        'price': price,
                        'currency': '₹',
                        'image': image,
                        'link': link,
                        'rating': rating,
                        'store': 'Flipkart'
                    }
                    products.append(product)
                    logger.info(f"✅ Selected Flipkart product: {title[:50]}... - ₹{price}")
                    break
                    
                except Exception as e:
                    logger.error(f"Error checking item {i+1}: {e}")
                    continue
            
        except Exception as e:
            logger.error(f"Flipkart scraping error: {e}")
        finally:
            if driver:
                driver.quit()
        
        if not products:
            logger.warning("⚠️ No products found on Flipkart, returning fallback")
            # Return a fallback product
            products.append({
                'title': f'{query} on Flipkart',
                'price': 0,
                'currency': '₹',
                'image': '',
                'link': f'https://www.flipkart.com/search?q={query.replace(" ", "%20")}',
                'rating': 'Check on Flipkart',
                'store': 'Flipkart'
            })
        
        logger.info(f"🏁 Returning {len(products)} Flipkart product")
        return products

flipkart_scraper = FlipkartScraper()

def scrape_flipkart(query):
    return flipkart_scraper.scrape(query)