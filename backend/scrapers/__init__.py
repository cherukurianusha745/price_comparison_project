# backend/scrapers/__init__.py
from .amazon_scraper import scrape_amazon
from .flipkart_scraper import scrape_flipkart
from .comparator import compare_products
from .image_search import search_by_image

__all__ = ['scrape_amazon', 'scrape_flipkart', 'compare_products', 'search_by_image']