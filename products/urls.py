from django.urls import path
from . import views

urlpatterns = [
    path('search/', views.search_products, name='search-products'),
    path('search-by-image/', views.search_by_image_api, name='search-by-image'),
    path('test/', views.test_connection, name='test-connection'),
    path('ai-shopper/chat/', views.ai_shopper_chat, name='ai-shopper-chat'),
    path('ai-shopper/history/', views.ai_shopper_history, name='ai-shopper-history'),
    path('recommendations/', views.get_recommendations, name='get-recommendations'),
    path('track-search/', views.track_search, name='track-search'),
    path('track-view/', views.track_view, name='track-view'),
    path('user-preferences/', views.get_user_preferences, name='user-preferences'),
]