# backend/test_flipkart.py
import logging
from scrapers.flipkart_scraper import scrape_flipkart

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def test_flipkart():
    query = "iphone 13"
    print(f"\n{'='*60}")
    print(f"TESTING FLIPKART SCRAPER FOR: '{query}'")
    print('='*60)
    
    products = scrape_flipkart(query)
    
    print(f"\n📊 RESULTS:")
    print(f"Found {len(products)} products")
    
    if products:
        print(f"\n🛒 Products:")
        for i, p in enumerate(products[:5], 1):
            print(f"\n{i}. {p['title'][:100]}...")
            print(f"   Price: ₹{p['price']}")
            print(f"   Store: {p['store']}")
            print(f"   Link: {p['link'][:100]}...")
    else:
        print("\n❌ No products found")
        print("\n🔍 Check 'flipkart_debug.html' for HTML structure")
    
    return products

if __name__ == "__main__":
    test_flipkart()