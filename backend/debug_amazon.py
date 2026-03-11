# backend/debug_amazon.py
import logging
from scrapers.amazon_scraper import scrape_amazon
import sys

logging.basicConfig(level=logging.INFO)

def debug_amazon():
    query = "iphone 13"
    print(f"\n{'='*60}")
    print(f"DEBUG AMAZON FOR: '{query}'")
    print('='*60)
    
    products = scrape_amazon(query)
    
    print(f"\n📊 RESULTS:")
    print(f"Found {len(products)} products with links")
    
    if products:
        print(f"\n✅ Products with links:")
        for i, p in enumerate(products[:5]):
            print(f"\n{i+1}. {p['title'][:80]}...")
            print(f"   Price: ₹{p['price']}")
            print(f"   Link: {p['link']}")
    else:
        print("\n❌ No products found with links")
        
        # Try to see raw HTML for debugging
        print("\n🔍 Checking if Amazon is accessible...")
        import requests
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            response = requests.get(f"https://www.amazon.in/s?k={query}", headers=headers, timeout=10)
            print(f"Amazon response status: {response.status_code}")
            if response.status_code == 200:
                print("✅ Amazon is accessible")
            else:
                print(f"❌ Amazon returned status {response.status_code}")
        except Exception as e:
            print(f"❌ Error accessing Amazon: {e}")

if __name__ == "__main__":
    debug_amazon()