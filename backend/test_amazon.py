# backend/test_amazon_links.py
import logging
from scrapers.amazon_scraper import scrape_amazon

logging.basicConfig(level=logging.INFO)

def test_amazon_links():
    query = "iphone 13"
    print(f"\n{'='*60}")
    print(f"TESTING AMAZON LINKS FOR: '{query}'")
    print('='*60)
    
    products = scrape_amazon(query)
    
    print(f"\n📊 RESULTS:")
    print(f"Found {len(products)} products with links")
    
    if products:
        print(f"\n🔗 Sample links:")
        for i, p in enumerate(products[:5]):
            print(f"{i+1}. {p['title'][:50]}...")
            print(f"   Link: {p['link']}")
            print()

if __name__ == "__main__":
    test_amazon_links()