# backend/scrapers/image_search.py
import os
import logging
import re

logger = logging.getLogger(__name__)

class ImageSearchScraper:
    def __init__(self):
        pass
    
    def search_by_image(self, image_path):
        """Extract search query from image filename"""
        try:
            # Get filename from path
            filename = os.path.basename(image_path)
            logger.info(f"Processing image: {filename}")
            
            # Remove extension and clean up
            query = os.path.splitext(filename)[0]
            
            # Remove UUID part if present (format: uuid_filename)
            if '_' in query:
                parts = query.split('_', 1)
                if len(parts) > 1 and len(parts[0]) == 36:  # UUID is 36 chars
                    query = parts[1]
            
            # Replace underscores and hyphens with spaces
            query = query.replace('_', ' ').replace('-', ' ')
            
            # Remove special characters
            query = re.sub(r'[^\w\s]', '', query)
            
            # Remove extra spaces
            query = ' '.join(query.split())
            
            logger.info(f"Extracted query: {query}")
            return query if query else None
            
        except Exception as e:
            logger.error(f"Error in image search: {e}")
            return None

# Create singleton instance
image_searcher = ImageSearchScraper()

def search_by_image(image_path):
    """Search products using an image"""
    return image_searcher.search_by_image(image_path)