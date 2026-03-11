# backend/products/views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.conf import settings
import os
import uuid
import logging
import sys
import re
from pathlib import Path

# Add backend to path
backend_path = str(Path(__file__).resolve().parent.parent / 'backend')
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

# Import scrapers
try:
    from scrapers.amazon_scraper import scrape_amazon
    from scrapers.flipkart_scraper import scrape_flipkart
    from scrapers.comparator import compare_products
    from scrapers.image_search import search_by_image
    print("✅ Scrapers imported successfully")
except ImportError as e:
    print(f"❌ Scraper import error: {e}")
    def scrape_amazon(query): return []
    def scrape_flipkart(query): return []
    def compare_products(a, b): return {'matches': [], 'match_count': 0}
    def search_by_image(path): return None

logger = logging.getLogger(__name__)

@api_view(['GET'])
def search_products(request):
    """
    Search products by text query
    GET /api/search/?q=iphone 13
    """
    query = request.query_params.get('q', '').strip()
    
    if not query:
        return Response({
            'success': False,
            'error': 'Search query is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        logger.info(f"Searching for: {query}")
        
        # Scrape one product from each site
        amazon_products = scrape_amazon(query)
        flipkart_products = scrape_flipkart(query)
        
        # Get single products
        amazon_product = amazon_products[0] if amazon_products else None
        flipkart_product = flipkart_products[0] if flipkart_products else None
        
        response_data = {
            'success': True,
            'query': query,
            'amazon': amazon_product,
            'flipkart': flipkart_product,
            'has_amazon': amazon_product is not None,
            'has_flipkart': flipkart_product is not None
        }
        
        logger.info(f"Returning response - Amazon: {amazon_product is not None}, Flipkart: {flipkart_product is not None}")
        return Response(response_data)
        
    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        import traceback
        traceback.print_exc()
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def search_by_image_api(request):
    """
    Search products by image upload
    POST /api/search-by-image/
    """
    if 'image' not in request.FILES:
        return Response({
            'success': False,
            'error': 'No image provided'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    image_file = request.FILES['image']
    
    # Log image details for debugging
    logger.info(f"Received image: {image_file.name}, Size: {image_file.size}, Type: {image_file.content_type}")
    
    # Validate file type
    allowed_types = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp']
    if image_file.content_type not in allowed_types:
        return Response({
            'success': False,
            'error': f'Invalid file type. Please upload JPEG or PNG. Got: {image_file.content_type}'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Validate file size (max 5MB)
    if image_file.size > 5 * 1024 * 1024:
        return Response({
            'success': False,
            'error': 'File too large. Maximum size is 5MB.'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Create uploads directory if it doesn't exist
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'uploads')
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save image temporarily
        file_name = f"uploads/{uuid.uuid4()}_{image_file.name}"
        file_path = default_storage.save(file_name, ContentFile(image_file.read()))
        full_path = default_storage.path(file_path)
        
        logger.info(f"Image saved: {full_path}")
        
        # Extract search query from image - use filename as fallback
        query = search_by_image(full_path)
        
        # If no query extracted, use filename
        if not query:
            # Extract from filename
            query = os.path.splitext(image_file.name)[0]
            # Clean up the query - remove special characters
            query = re.sub(r'[^\w\s]', ' ', query)
            query = ' '.join([word for word in query.split() if len(word) > 2])
            logger.info(f"Using filename as query: {query}")
        
        if not query:
            query = "product"  # Default fallback
        
        logger.info(f"Final search query: {query}")
        
        # Search products with extracted query
        amazon_products = scrape_amazon(query)
        flipkart_products = scrape_flipkart(query)
        
        # Get single products
        amazon_product = amazon_products[0] if amazon_products else None
        flipkart_product = flipkart_products[0] if flipkart_products else None
        
        # Clean up - delete temporary file
        try:
            default_storage.delete(file_path)
            logger.info(f"Deleted temporary file: {file_path}")
        except Exception as e:
            logger.warning(f"Failed to delete temp file: {e}")
        
        # Prepare response (matching the text search format)
        response_data = {
            'success': True,
            'query': query,
            'image_search': True,
            'amazon': amazon_product,
            'flipkart': flipkart_product,
            'has_amazon': amazon_product is not None,
            'has_flipkart': flipkart_product is not None
        }
        
        logger.info(f"Image search complete - Amazon: {amazon_product is not None}, Flipkart: {flipkart_product is not None}")
        return Response(response_data)
        
    except Exception as e:
        logger.error(f"Image search error: {str(e)}")
        import traceback
        traceback.print_exc()
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def ai_shopper_chat(request):
    """
    AI Shopper chat endpoint
    POST /api/ai-shopper/chat/
    {
        "message": "Compare iphone 13 prices"
    }
    """
    try:
        data = request.data
        message = data.get('message', '').strip()
        
        if not message:
            return Response({
                'success': False,
                'error': 'Message is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get user ID if authenticated
        user_id = request.user.id if request.user.is_authenticated else None
        
        # Import here to avoid circular imports
        try:
            from ai_shopper.ai_service import get_ai_response
        except ImportError:
            # Fallback if ai_shopper module doesn't exist yet
            logger.error("AI Shopper module not found")
            return Response({
                'success': False,
                'error': 'AI Shopper service not available'
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        
        # Get AI response
        response_text = get_ai_response(message, user_id)
        
        return Response({
            'success': True,
            'response': response_text,
            'timestamp': str(uuid.uuid4())[:8]
        })
        
    except Exception as e:
        logger.error(f"AI Shopper error: {str(e)}")
        import traceback
        traceback.print_exc()
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def ai_shopper_history(request):
    """
    Get AI Shopper chat history
    GET /api/ai-shopper/history/
    """
    # In a real app, you'd fetch from database
    # For now, return mock history
    return Response({
        'success': True,
        'history': [
            {
                'id': 1,
                'user_message': 'Compare iphone 13 prices',
                'ai_response': 'I found iPhone 13 on Amazon for ₹53,900 and on Flipkart for ₹54,900. Amazon has the better deal!',
                'timestamp': '2024-03-06T10:30:00Z'
            },
            {
                'id': 2,
                'user_message': 'Best laptop under 50000',
                'ai_response': 'Here are some laptops under ₹50,000...',
                'timestamp': '2024-03-06T09:15:00Z'
            }
        ]
    })


@api_view(['GET'])
def test_connection(request):
    """Test endpoint to check if backend is reachable"""
    return Response({
        'success': True,
        'message': 'Backend connection successful',
        'status': 'online',
        'timestamp': str(uuid.uuid4())[:8]
    })
@api_view(['GET'])
def get_recommendations(request):
    """
    Get personalized product recommendations
    GET /api/recommendations/
    """
    try:
        # Get user ID if authenticated
        user_id = request.user.id if request.user.is_authenticated else 'anonymous'
        
        # Get limit from query params (default 6)
        limit = int(request.query_params.get('limit', 6))
        
        # Import recommendation service
        from recommendations.recommendation_service import get_recommendations as get_recs
        
        # Get recommendations
        recommendations = get_recs(user_id, limit)
        
        return Response({
            'success': True,
            'recommendations': recommendations,
            'count': len(recommendations)
        })
        
    except Exception as e:
        logger.error(f"Recommendations error: {str(e)}")
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def track_search(request):
    """
    Track user search query
    POST /api/track-search/
    {
        "query": "iphone 13"
    }
    """
    try:
        data = request.data
        query = data.get('query', '').strip()
        
        if not query:
            return Response({
                'success': False,
                'error': 'Query is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user_id = request.user.id if request.user.is_authenticated else 'anonymous'
        
        from recommendations.recommendation_service import track_search as track
        track(user_id, query)
        
        return Response({
            'success': True,
            'message': 'Search tracked successfully'
        })
        
    except Exception as e:
        logger.error(f"Track search error: {str(e)}")
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def track_view(request):
    """
    Track product view
    POST /api/track-view/
    {
        "product": { ... }
    }
    """
    try:
        data = request.data
        product = data.get('product')
        
        if not product:
            return Response({
                'success': False,
                'error': 'Product is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user_id = request.user.id if request.user.is_authenticated else 'anonymous'
        
        from recommendations.recommendation_service import track_view as track
        track(user_id, product)
        
        return Response({
            'success': True,
            'message': 'View tracked successfully'
        })
        
    except Exception as e:
        logger.error(f"Track view error: {str(e)}")
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def get_user_preferences(request):
    """
    Get user preferences based on search history
    GET /api/user-preferences/
    """
    try:
        user_id = request.user.id if request.user.is_authenticated else 'anonymous'
        
        from recommendations.recommendation_service import recommendation_service
        preferences = recommendation_service.get_user_preferences(user_id)
        
        return Response({
            'success': True,
            'preferences': preferences
        })
        
    except Exception as e:
        logger.error(f"User preferences error: {str(e)}")
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)