# backend/products/serializers.py
from rest_framework import serializers

class ProductSerializer(serializers.Serializer):
    title = serializers.CharField()
    price = serializers.IntegerField()
    currency = serializers.CharField(default='₹')
    link = serializers.URLField(allow_blank=True)
    image = serializers.URLField(allow_blank=True)
    rating = serializers.CharField(allow_blank=True)
    store = serializers.CharField()

class StoreProductSerializer(serializers.Serializer):
    price = serializers.IntegerField()
    currency = serializers.CharField(default='₹')
    link = serializers.URLField(allow_blank=True)
    image = serializers.URLField(allow_blank=True)
    rating = serializers.CharField(allow_blank=True)
    store = serializers.CharField()

class MatchSerializer(serializers.Serializer):
    id = serializers.CharField(required=False)
    title = serializers.CharField()
    amazon = StoreProductSerializer()
    flipkart = StoreProductSerializer()
    best_store = serializers.CharField()
    savings = serializers.IntegerField()
    savings_percentage = serializers.FloatField()
    similarity_score = serializers.FloatField()

class ComparisonResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField()
    query = serializers.CharField(required=False)
    matches = MatchSerializer(many=True)
    match_count = serializers.IntegerField()
    total_amazon = serializers.IntegerField()
    total_flipkart = serializers.IntegerField()
    unmatched_amazon = ProductSerializer(many=True, required=False)
    unmatched_flipkart = ProductSerializer(many=True, required=False)
    image_search = serializers.BooleanField(required=False)