# backend/ai_shopper/ai_service.py
import logging
import re
from scrapers.amazon_scraper import scrape_amazon
from scrapers.flipkart_scraper import scrape_flipkart

logger = logging.getLogger(__name__)

class AIShopperService:
    def __init__(self):
        self.context = {}
        self.last_search = {}
    
    def extract_product_query(self, message):
        """Extract product name from user message"""
        message_lower = message.lower()
        
        # Common patterns
        patterns = [
            (r'compare\s+(\w+(?:\s+\w+){0,3})', 'single'),  # compare iphone 13
            (r'price of\s+(\w+(?:\s+\w+){0,3})', 'single'),  # price of iphone 13
            (r'best deal on\s+(\w+(?:\s+\w+){0,3})', 'single'),  # best deal on iphone 13
            (r'(\w+(?:\s+\w+){0,3})\s+price', 'single'),  # iphone 13 price
            (r'how much is\s+(\w+(?:\s+\w+){0,3})', 'single'),  # how much is iphone 13
            (r'(\w+(?:\s+\w+){0,3})\s+vs\s+(\w+(?:\s+\w+){0,3})', 'comparison'),  # iphone 13 vs samsung s23
            (r'compare\s+(\w+(?:\s+\w+){0,3})\s+and\s+(\w+(?:\s+\w+){0,3})', 'comparison'),  # compare iphone 13 and samsung s23
            (r'(\w+(?:\s+\w+){0,3})\s+comparison', 'single'),  # iphone 13 comparison
            (r'under\s+(\d+)', 'budget'),  # under 50000
            (r'less than\s+(\d+)', 'budget'),  # less than 50000
            (r'below\s+(\d+)', 'budget'),  # below 50000
        ]
        
        for pattern, type_ in patterns:
            match = re.search(pattern, message_lower)
            if match:
                if type_ == 'comparison' and len(match.groups()) >= 2:
                    return {'type': 'comparison', 'products': [match.group(1), match.group(2)]}
                elif type_ == 'budget':
                    return {'type': 'budget', 'budget': int(match.group(1))}
                else:
                    return {'type': 'single', 'query': match.group(1)}
        
        # If no pattern matches, return the whole message as query
        return {'type': 'single', 'query': message}
    
    def format_price(self, price):
        """Format price with commas"""
        if not price or price == 0:
            return "Price not available"
        return f"₹{price:,}"
    
    def format_product_response(self, product, store):
        """Format single product response"""
        if not product:
            return f"❌ No {store} products found for this query."
        
        title = product.get('title', 'N/A')[:80] + '...' if len(product.get('title', '')) > 80 else product.get('title', 'N/A')
        price = self.format_price(product.get('price', 0))
        rating = product.get('rating', 'No ratings')
        link = product.get('link', '#')
        
        return f"""
**{store}**: {title}
💰 Price: {price}
⭐ Rating: {rating}
🔗 [View on {store}]({link})
        """
    
    def get_best_deal(self, amazon_product, flipkart_product):
        """Compare and return best deal"""
        if not amazon_product and not flipkart_product:
            return "No products found on either platform. Please try a different search term."
        
        if not amazon_product:
            return f"Only available on Flipkart:\n{self.format_product_response(flipkart_product, 'Flipkart')}"
        
        if not flipkart_product:
            return f"Only available on Amazon:\n{self.format_product_response(amazon_product, 'Amazon')}"
        
        amazon_price = amazon_product.get('price', 0)
        flipkart_price = flipkart_product.get('price', 0)
        
        if amazon_price == 0 or flipkart_price == 0:
            return f"""
**Amazon**: {self.format_price(amazon_price)}
**Flipkart**: {self.format_price(flipkart_price)}

{self.format_product_response(amazon_product, 'Amazon') if amazon_price > 0 else ''}
{self.format_product_response(flipkart_product, 'Flipkart') if flipkart_price > 0 else ''}
"""
        
        if amazon_price < flipkart_price:
            savings = flipkart_price - amazon_price
            return f"""
🎯 **Best Deal: Amazon**
💰 Price: {self.format_price(amazon_price)}
💸 You save: {self.format_price(savings)} compared to Flipkart
⭐ Rating: {amazon_product.get('rating', 'No ratings')}

{self.format_product_response(amazon_product, 'Amazon')}

**For comparison:**
Flipkart price: {self.format_price(flipkart_price)}
{self.format_product_response(flipkart_product, 'Flipkart')}
"""
        elif flipkart_price < amazon_price:
            savings = amazon_price - flipkart_price
            return f"""
🎯 **Best Deal: Flipkart**
💰 Price: {self.format_price(flipkart_price)}
💸 You save: {self.format_price(savings)} compared to Amazon
⭐ Rating: {flipkart_product.get('rating', 'No ratings')}

{self.format_product_response(flipkart_product, 'Flipkart')}

**For comparison:**
Amazon price: {self.format_price(amazon_price)}
{self.format_product_response(amazon_product, 'Amazon')}
"""
        else:
            return f"""
💰 Both stores have the same price: {self.format_price(amazon_price)}

**Amazon:**
{self.format_product_response(amazon_product, 'Amazon')}

**Flipkart:**
{self.format_product_response(flipkart_product, 'Flipkart')}
"""
    
    def get_comparison(self, product1, product2):
        """Compare two different products"""
        response = f"## Comparing **{product1}** vs **{product2}**\n\n"
        
        # Search for first product
        amazon1 = scrape_amazon(product1)
        flipkart1 = scrape_flipkart(product1)
        
        # Search for second product
        amazon2 = scrape_amazon(product2)
        flipkart2 = scrape_flipkart(product2)
        
        amazon1_product = amazon1[0] if amazon1 else None
        flipkart1_product = flipkart1[0] if flipkart1 else None
        amazon2_product = amazon2[0] if amazon2 else None
        flipkart2_product = flipkart2[0] if flipkart2 else None
        
        response += f"### {product1}\n"
        if amazon1_product:
            response += f"**Amazon**: {self.format_price(amazon1_product.get('price', 0))}\n"
        if flipkart1_product:
            response += f"**Flipkart**: {self.format_price(flipkart1_product.get('price', 0))}\n"
        
        if not amazon1_product and not flipkart1_product:
            response += "No products found on either platform.\n"
        
        response += f"\n### {product2}\n"
        if amazon2_product:
            response += f"**Amazon**: {self.format_price(amazon2_product.get('price', 0))}\n"
        if flipkart2_product:
            response += f"**Flipkart**: {self.format_price(flipkart2_product.get('price', 0))}\n"
        
        if not amazon2_product and not flipkart2_product:
            response += "No products found on either platform.\n"
        
        # Determine which is cheaper
        prices1 = []
        if amazon1_product and amazon1_product.get('price', 0) > 0:
            prices1.append(amazon1_product.get('price', 0))
        if flipkart1_product and flipkart1_product.get('price', 0) > 0:
            prices1.append(flipkart1_product.get('price', 0))
        
        prices2 = []
        if amazon2_product and amazon2_product.get('price', 0) > 0:
            prices2.append(amazon2_product.get('price', 0))
        if flipkart2_product and flipkart2_product.get('price', 0) > 0:
            prices2.append(flipkart2_product.get('price', 0))
        
        min1 = min(prices1) if prices1 else float('inf')
        min2 = min(prices2) if prices2 else float('inf')
        
        response += "\n### Verdict\n"
        if min1 < min2 and min1 != float('inf'):
            response += f"✅ **{product1} is cheaper** starting at {self.format_price(min1)}"
        elif min2 < min1 and min2 != float('inf'):
            response += f"✅ **{product2} is cheaper** starting at {self.format_price(min2)}"
        elif min1 == min2 and min1 != float('inf'):
            response += "✅ Both products have similar pricing"
        else:
            response += "Unable to compare prices - products may be unavailable."
        
        return response
    
    def get_budget_recommendations(self, budget):
        """Get recommendations under budget"""
        # This is a simplified version - you'd need to implement product search with price filtering
        return f"I can help you find products under ₹{budget:,}. Please specify what type of product you're looking for (laptop, phone, etc.)"
    
    def process_message(self, message, user_id=None):
        """Process user message and return AI response"""
        logger.info(f"Processing message: {message}")
        
        # Extract query
        query_info = self.extract_product_query(message)
        
        # Handle budget queries
        if query_info.get('type') == 'budget':
            budget = query_info.get('budget', 0)
            return self.get_budget_recommendations(budget)
        
        # Handle comparison of two products
        if query_info.get('type') == 'comparison':
            products = query_info.get('products', [])
            if len(products) >= 2:
                return self.get_comparison(products[0], products[1])
        
        # Handle single product query
        query = query_info.get('query', message)
        
        # Check for keywords
        message_lower = message.lower()
        
        # Scrape products
        amazon_products = scrape_amazon(query)
        flipkart_products = scrape_flipkart(query)
        
        amazon_product = amazon_products[0] if amazon_products else None
        flipkart_product = flipkart_products[0] if flipkart_products else None
        
        # Store in context
        self.last_search = {
            'query': query,
            'amazon': amazon_product,
            'flipkart': flipkart_product
        }
        
        # Generate response based on intent
        if 'best deal' in message_lower or 'cheapest' in message_lower or 'best price' in message_lower:
            return self.get_best_deal(amazon_product, flipkart_product)
        
        elif 'compare' in message_lower:
            return f"""
## Price Comparison for **{query}**

{self.format_product_response(amazon_product, 'Amazon') if amazon_product else 'No Amazon products found'}

{self.format_product_response(flipkart_product, 'Flipkart') if flipkart_product else 'No Flipkart products found'}

**Summary:**
{self.get_best_deal(amazon_product, flipkart_product)}
"""
        
        elif 'price' in message_lower or 'cost' in message_lower or 'how much' in message_lower:
            response = f"## Price Information for **{query}**\n\n"
            if amazon_product:
                response += f"📦 **Amazon**: {self.format_price(amazon_product.get('price', 0))}\n"
            if flipkart_product:
                response += f"🛒 **Flipkart**: {self.format_price(flipkart_product.get('price', 0))}\n"
            
            if not amazon_product and not flipkart_product:
                response += f"No products found for '{query}'.\n"
            elif amazon_product and flipkart_product:
                if amazon_product.get('price', 0) < flipkart_product.get('price', 0) and flipkart_product.get('price', 0) > 0:
                    response += f"\n✅ Best price is on **Amazon**!"
                elif flipkart_product.get('price', 0) < amazon_product.get('price', 0):
                    response += f"\n✅ Best price is on **Flipkart**!"
            
            return response
        
        else:
            # General response
            if not amazon_product and not flipkart_product:
                return f"I couldn't find any products matching '{query}'. Please try a different search term."
            
            return f"""
## Here's what I found for **{query}**

{self.format_product_response(amazon_product, 'Amazon') if amazon_product else ''}

{self.format_product_response(flipkart_product, 'Flipkart') if flipkart_product else ''}

You can ask me:
- "Compare prices for {query}"
- "Best deal for {query}"
- "Price of {query}"
- "Compare {query} with another product"
"""

# Create singleton instance
ai_shopper_service = AIShopperService()

def get_ai_response(message, user_id=None):
    """Get AI response for user message"""
    return ai_shopper_service.process_message(message, user_id)