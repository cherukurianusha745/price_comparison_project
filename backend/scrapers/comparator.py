# backend/scrapers/comparator.py
import logging

logger = logging.getLogger(__name__)

class ProductComparator:
    def __init__(self):
        pass
    
    def calculate_similarity(self, title1, title2):
        """Calculate similarity between two product titles"""
        # Convert to lowercase and split
        words1 = set(title1.lower().split())
        words2 = set(title2.lower().split())
        
        # Remove common words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                     'of', 'with', 'by', 'from', 'up', 'about', 'into', 'through', 'during',
                     'with', 'without', 'including', 'plus', 'free', 'new', 'latest', 'gb', 'ram'}
        
        words1 = {w for w in words1 if w not in stop_words and len(w) > 2}
        words2 = {w for w in words2 if w not in stop_words and len(w) > 2}
        
        if not words1 or not words2:
            return 0
        
        # Calculate Jaccard similarity
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0
    
    def compare_all(self, amazon_products, flipkart_products):
        """Compare all products and return structured results"""
        matches = []
        
        if not amazon_products or not flipkart_products:
            logger.warning("No products to compare")
            return {
                'matches': [],
                'match_count': 0,
                'unmatched_amazon': amazon_products or [],
                'unmatched_flipkart': flipkart_products or [],
                'total_amazon': len(amazon_products or []),
                'total_flipkart': len(flipkart_products or [])
            }
        
        for amazon in amazon_products:
            best_match = None
            best_score = 0
            
            for flipkart in flipkart_products:
                similarity = self.calculate_similarity(
                    amazon.get('title', ''), 
                    flipkart.get('title', '')
                )
                
                if similarity > best_score and similarity >= 0.3:
                    best_score = similarity
                    best_match = flipkart
            
            if best_match:
                # Determine best store
                amazon_price = amazon.get('price', 0)
                flipkart_price = best_match.get('price', 0)
                
                if amazon_price and flipkart_price:
                    if amazon_price < flipkart_price:
                        best_store = 'Amazon'
                        savings = flipkart_price - amazon_price
                        savings_percentage = round((savings / flipkart_price) * 100, 2) if flipkart_price else 0
                    else:
                        best_store = 'Flipkart'
                        savings = amazon_price - flipkart_price
                        savings_percentage = round((savings / amazon_price) * 100, 2) if amazon_price else 0
                    
                    match = {
                        'id': f"match_{len(matches)}",
                        'title': amazon.get('title', ''),
                        'amazon': {
                            'price': amazon_price,
                            'currency': amazon.get('currency', '₹'),
                            'link': amazon.get('link', ''),
                            'image': amazon.get('image', ''),
                            'rating': amazon.get('rating', ''),
                            'store': 'Amazon'
                        },
                        'flipkart': {
                            'price': flipkart_price,
                            'currency': best_match.get('currency', '₹'),
                            'link': best_match.get('link', ''),
                            'image': best_match.get('image', ''),
                            'rating': best_match.get('rating', ''),
                            'store': 'Flipkart'
                        },
                        'best_store': best_store,
                        'savings': savings,
                        'savings_percentage': savings_percentage,
                        'similarity_score': round(best_score * 100, 2)
                    }
                    matches.append(match)
        
        # Sort by savings (highest first)
        matches.sort(key=lambda x: x['savings'], reverse=True)
        
        # Get unmatched products
        matched_amazon_titles = {m['title'] for m in matches}
        matched_flipkart_titles = {m['flipkart']['title'] for m in matches if 'flipkart' in m}
        
        unmatched_amazon = [p for p in amazon_products if p.get('title') not in matched_amazon_titles]
        unmatched_flipkart = [p for p in flipkart_products if p.get('title') not in matched_flipkart_titles]
        
        return {
            'matches': matches,
            'match_count': len(matches),
            'unmatched_amazon': unmatched_amazon[:5],
            'unmatched_flipkart': unmatched_flipkart[:5],
            'total_amazon': len(amazon_products),
            'total_flipkart': len(flipkart_products)
        }

# Create singleton instance
comparator = ProductComparator()

def compare_products(amazon_products, flipkart_products):
    """Convenience function"""
    return comparator.compare_all(amazon_products, flipkart_products)