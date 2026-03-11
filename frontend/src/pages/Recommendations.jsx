import React, { useState, useEffect } from 'react';
import { useTheme } from '../context/ThemeContext';
import { Sparkles, Loader, TrendingUp, Clock, Star } from 'lucide-react';
import ProductCard from '../components/Recommendations/ProductCard';

const Recommendations = () => {
  const { theme } = useTheme();
  const [recommendations, setRecommendations] = useState([]);
  const [preferences, setPreferences] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchAllData();
  }, []);

  const fetchAllData = async () => {
    try {
      setLoading(true);
      
      // Fetch recommendations
      const recResponse = await fetch('http://127.0.0.1:8000/api/recommendations/?limit=12');
      const recData = await recResponse.json();
      
      // Fetch user preferences
      const prefResponse = await fetch('http://127.0.0.1:8000/api/user-preferences/');
      const prefData = await prefResponse.json();
      
      if (recData.success) {
        setRecommendations(recData.recommendations);
      }
      
      if (prefData.success) {
        setPreferences(prefData.preferences);
      }
    } catch (error) {
      console.error('Error fetching data:', error);
      setError('Failed to load recommendations');
    } finally {
      setLoading(false);
    }
  };

  const bgClasses = theme === 'dark'
    ? 'bg-black'
    : 'bg-gray-50';

  const cardClasses = theme === 'dark'
    ? 'bg-gray-900 border-gray-800'
    : 'bg-white border-gray-200';

  const textPrimaryClasses = theme === 'dark'
    ? 'text-white'
    : 'text-gray-900';

  const textSecondaryClasses = theme === 'dark'
    ? 'text-gray-400'
    : 'text-gray-500';

  if (loading) {
    return (
      <div className={`min-h-screen p-8 ${bgClasses}`}>
        <div className="flex justify-center items-center h-64">
          <Loader className="animate-spin w-8 h-8 text-indigo-600" />
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className={`min-h-screen p-8 ${bgClasses}`}>
        <div className={`p-8 rounded-lg text-center ${cardClasses}`}>
          <p className="text-red-500">{error}</p>
        </div>
      </div>
    );
  }

  return (
    <div className={`min-h-screen p-8 ${bgClasses}`}>
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className={`text-3xl font-bold mb-2 flex items-center gap-2 ${textPrimaryClasses}`}>
            <Sparkles className="w-8 h-8 text-yellow-500" />
            Personalized Recommendations
          </h1>
          
          {preferences && preferences.search_count > 0 ? (
            <div className={`p-4 rounded-lg ${cardClasses}`}>
              <p className={`text-sm mb-3 ${textSecondaryClasses}`}>
                Based on your {preferences.search_count} searches
              </p>
              <div className="flex flex-wrap gap-4">
                {preferences.top_categories?.length > 0 && (
                  <div className="flex items-center gap-2">
                    <TrendingUp className="w-4 h-4 text-indigo-600" />
                    <span className={textSecondaryClasses}>
                      Interested in: {preferences.top_categories.join(', ')}
                    </span>
                  </div>
                )}
                {preferences.top_brands?.length > 0 && (
                  <div className="flex items-center gap-2">
                    <Star className="w-4 h-4 text-indigo-600" />
                    <span className={textSecondaryClasses}>
                      Preferred brands: {preferences.top_brands.join(', ')}
                    </span>
                  </div>
                )}
                {preferences.recent_searches?.length > 0 && (
                  <div className="flex items-center gap-2">
                    <Clock className="w-4 h-4 text-indigo-600" />
                    <span className={textSecondaryClasses}>
                      Recent: {preferences.recent_searches.slice(0, 3).join(' • ')}
                    </span>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <p className={`text-sm ${textSecondaryClasses}`}>
              Start searching for products to get personalized recommendations!
            </p>
          )}
        </div>

        {/* Recommendations Grid */}
        {recommendations.length > 0 ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
            {recommendations.map((product, index) => (
              <ProductCard key={`${product.store}-${index}`} product={product} />
            ))}
          </div>
        ) : (
          <div className={`p-12 text-center rounded-lg ${cardClasses}`}>
            <p className={textSecondaryClasses}>
              No recommendations available yet. Try searching for products!
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Recommendations;