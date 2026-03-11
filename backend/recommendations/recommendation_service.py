# backend/recommendations/recommendation_service.py
import logging
from collections import Counter
from datetime import datetime, timedelta
import json
import os
from scrapers.amazon_scraper import scrape_amazon
from scrapers.flipkart_scraper import scrape_flipkart

logger = logging.getLogger(__name__)

class RecommendationService:
    def __init__(self):
        self.data_file = 'recommendation_data.json'
        self.search_history = self.load_data()
    
    def load_data(self):
        """Load search history from file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    return json.load(f)
            except:
                return {'users': {}}
        return {'users': {}}
    
    def save_data(self):
        """Save search history to file"""
        try:
            with open(self.data_file, 'w') as f:
                json.dump(self.search_history, f)
        except Exception as e:
            logger.error(f"Error saving data: {e}")
    
    def track_search(self, user_id, search_query):
        """Track user search query"""
        if not user_id:
            user_id = 'anonymous'
        
        # Initialize user data if not exists
        if user_id not in self.search_history['users']:
            self.search_history['users'][user_id] = {
                'searches': [],
                'views': [],
                'preferences': {}
            }
        
        # Add search with timestamp
        self.search_history['users'][user_id]['searches'].append({
            'query': search_query,
            'timestamp': datetime.now().isoformat()
        })
        
        # Keep only last 50 searches
        if len(self.search_history['users'][user_id]['searches']) > 50:
            self.search_history['users'][user_id]['searches'] = \
                self.search_history['users'][user_id]['searches'][-50:]
        
        self.save_data()
    
    def track_view(self, user_id, product):
        """Track product view"""
        if not user_id:
            user_id = 'anonymous'
        
        if user_id not in self.search_history['users']:
            self.search_history['users'][user_id] = {
                'searches': [],
                'views': [],
                'preferences': {}
            }
        
        self.search_history['users'][user_id]['views'].append({
            'product': product,
            'timestamp': datetime.now().isoformat()
        })
        
        if len(self.search_history['users'][user_id]['views']) > 50:
            self.search_history['users'][user_id]['views'] = \
                self.search_history['users'][user_id]['views'][-50:]
        
        self.save_data()
    
    def extract_keywords(self, query):
        """Extract keywords from search query"""
        # Common words to ignore
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 
                     'for', 'of', 'with', 'by', 'under', 'below', 'above', 'price', 
                     'best', 'cheap', 'expensive', 'buy', 'purchase'}
        
        words = query.lower().split()
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        return keywords
    
    def get_user_preferences(self, user_id):
        """Analyze user search history to determine preferences"""
        if not user_id or user_id not in self.search_history['users']:
            return {}
        
        user_data = self.search_history['users'][user_id]
        searches = user_data.get('searches', [])
        views = user_data.get('views', [])
        
        # Count keywords from searches
        keyword_counter = Counter()
        category_counter = Counter()
        brand_counter = Counter()
        
        # Process searches
        for search in searches:
            query = search.get('query', '')
            keywords = self.extract_keywords(query)
            keyword_counter.update(keywords)
            
            # Detect categories
            if any(word in query.lower() for word in ['phone', 'smartphone', 'mobile']):
                category_counter['smartphones'] += 1
            elif any(word in query.lower() for word in ['laptop', 'notebook', 'macbook']):
                category_counter['laptops'] += 1
            elif any(word in query.lower() for word in ['headphone', 'earphone', 'airpods']):
                category_counter['audio'] += 1
            elif any(word in query.lower() for word in ['tv', 'television']):
                category_counter['televisions'] += 1
            elif any(word in query.lower() for word in ['watch', 'smartwatch']):
                category_counter['wearables'] += 1
            
            # Detect brands
            brands = ['apple', 'samsung', 'sony', 'bose', 'dell', 'hp', 'lenovo', 
                     'oneplus', 'xiaomi', 'realme', 'oppo', 'vivo']
            for brand in brands:
                if brand in query.lower():
                    brand_counter[brand] += 1
        
        # Get most common preferences
        preferences = {
            'top_keywords': [k for k, _ in keyword_counter.most_common(5)],
            'top_categories': [k for k, _ in category_counter.most_common(3)],
            'top_brands': [k for k, _ in brand_counter.most_common(3)],
            'recent_searches': [s['query'] for s in searches[-5:]],
            'search_count': len(searches)
        }
        
        return preferences
    
    def get_recommendations(self, user_id, limit=6):
        """Get personalized product recommendations"""
        preferences = self.get_user_preferences(user_id)
        
        if not preferences or preferences.get('search_count', 0) == 0:
            # New user - show popular products
            return self.get_popular_products(limit)
        
        recommendations = []
        categories = preferences.get('top_categories', ['smartphones', 'laptops', 'audio'])
        brands = preferences.get('top_brands', [])
        recent = preferences.get('recent_searches', [])
        
        # Search for products based on preferences
        for category in categories[:2]:  # Use top 2 categories
            query = category
            if brands:
                query = f"{brands[0]} {category}"
            
            # Scrape products
            amazon_products = scrape_amazon(query)[:2]
            flipkart_products = scrape_flipkart(query)[:2]
            
            for product in amazon_products:
                if product and len(recommendations) < limit:
                    product['source'] = 'Amazon'
                    product['recommendation_reason'] = f"Based on your interest in {category}"
                    recommendations.append(product)
            
            for product in flipkart_products:
                if product and len(recommendations) < limit:
                    product['source'] = 'Flipkart'
                    product['recommendation_reason'] = f"Based on your interest in {category}"
                    recommendations.append(product)
        
        # If we need more recommendations, use recent searches
        if len(recommendations) < limit and recent:
            for query in recent[:2]:
                amazon_products = scrape_amazon(query)[:1]
                flipkart_products = scrape_flipkart(query)[:1]
                
                for product in amazon_products:
                    if product and len(recommendations) < limit:
                        product['source'] = 'Amazon'
                        product['recommendation_reason'] = f"Based on your recent search: {query}"
                        recommendations.append(product)
                
                for product in flipkart_products:
                    if product and len(recommendations) < limit:
                        product['source'] = 'Flipkart'
                        product['recommendation_reason'] = f"Based on your recent search: {query}"
                        recommendations.append(product)
        
        return recommendations[:limit]
    
    def get_popular_products(self, limit=6):
        """Get popular products for new users"""
        popular_queries = ['smartphones', 'laptops', 'headphones', 'smartwatches', 'tablets']
        recommendations = []
        
        for query in popular_queries:
            if len(recommendations) >= limit:
                break
            
            amazon_products = scrape_amazon(query)[:1]
            flipkart_products = scrape_flipkart(query)[:1]
            
            for product in amazon_products:
                if product and len(recommendations) < limit:
                    product['source'] = 'Amazon'
                    product['recommendation_reason'] = 'Popular product'
                    recommendations.append(product)
            
            for product in flipkart_products:
                if product and len(recommendations) < limit:
                    product['source'] = 'Flipkart'
                    product['recommendation_reason'] = 'Popular product'
                    recommendations.append(product)
        
        return recommendations

# Create singleton instance
recommendation_service = RecommendationService()

def get_recommendations(user_id, limit=6):
    return recommendation_service.get_recommendations(user_id, limit)

def track_search(user_id, query):
    recommendation_service.track_search(user_id, query)

def track_view(user_id, product):
    recommendation_service.track_view(user_id, product)