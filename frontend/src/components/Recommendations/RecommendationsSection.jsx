import React, { useState, useEffect } from 'react';
import { useTheme } from '../../context/ThemeContext';
import { useNavigate } from 'react-router-dom';
import { ChevronRight, Sparkles, Loader } from 'lucide-react';
import ProductCard from './ProductCard';

const RecommendationsSection = () => {
  const { theme } = useTheme();
  const navigate = useNavigate();
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [preferences, setPreferences] = useState(null);
  const [error, setError] = useState(null);

  // Theme-based classes
  const sectionClasses = theme === 'dark'
    ? 'lg:col-span-7 bg-black border-gray-900'
    : 'lg:col-span-7 bg-white border-gray-200';

  const textPrimaryClasses = theme === 'dark'
    ? 'text-white'
    : 'text-gray-900';

  const textSecondaryClasses = theme === 'dark'
    ? 'text-gray-400'
    : 'text-gray-500';

  const linkClasses = theme === 'dark'
    ? 'text-indigo-400 hover:text-indigo-300'
    : 'text-indigo-600 hover:text-indigo-700';

  useEffect(() => {
    fetchRecommendations();
    fetchUserPreferences();
  }, []);

  const fetchRecommendations = async () => {
    try {
      setLoading(true);
      const response = await fetch('http://127.0.0.1:8000/api/recommendations/');
      const data = await response.json();
      
      if (data.success) {
        setRecommendations(data.recommendations);
      } else {
        setError('Failed to load recommendations');
      }
    } catch (error) {
      console.error('Error fetching recommendations:', error);
      setError('Error loading recommendations');
    } finally {
      setLoading(false);
    }
  };

  const fetchUserPreferences = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/api/user-preferences/');
      const data = await response.json();
      
      if (data.success) {
        setPreferences(data.preferences);
      }
    } catch (error) {
      console.error('Error fetching preferences:', error);
    }
  };

  const handleViewAll = () => {
    navigate('/recommendations');
  };

  const getRecommendationReason = () => {
    if (!preferences || preferences.search_count === 0) {
      return "Popular products you might like";
    }
    
    if (preferences.top_categories && preferences.top_categories.length > 0) {
      const categories = preferences.top_categories.join(', ');
      return `Based on your interest in ${categories}`;
    }
    
    if (preferences.recent_searches && preferences.recent_searches.length > 0) {
      return `Based on your recent search for "${preferences.recent_searches[0]}"`;
    }
    
    return "Recommended for you";
  };

  if (loading) {
    return (
      <div className={`rounded-xl p-6 border shadow-xl transition-colors ${sectionClasses}`}>
        <div className="flex items-center justify-between mb-6">
          <div>
            <h3 className={`font-semibold flex items-center gap-2 ${textPrimaryClasses}`}>
              Recommended for You
              <Sparkles className="w-4 h-4 text-yellow-500" />
            </h3>
          </div>
        </div>
        <div className="flex justify-center items-center py-12">
          <Loader className="animate-spin w-8 h-8 text-indigo-600" />
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className={`rounded-xl p-6 border shadow-xl transition-colors ${sectionClasses}`}>
        <div className="flex items-center justify-between mb-6">
          <div>
            <h3 className={`font-semibold flex items-center gap-2 ${textPrimaryClasses}`}>
              Recommended for You
              <Sparkles className="w-4 h-4 text-yellow-500" />
            </h3>
          </div>
        </div>
        <p className={`text-center py-8 ${textSecondaryClasses}`}>{error}</p>
      </div>
    );
  }

  return (
    <div className={`rounded-xl p-6 border shadow-xl transition-colors ${sectionClasses}`}>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className={`font-semibold flex items-center gap-2 ${textPrimaryClasses}`}>
            Recommended for You
            <Sparkles className="w-4 h-4 text-yellow-500" />
          </h3>
          <p className={`text-sm ${textSecondaryClasses}`}>
            {getRecommendationReason()}
          </p>
        </div>
        <button 
          onClick={handleViewAll}
          className={`flex items-center gap-1 text-sm font-medium ${linkClasses}`}
        >
          View All
          <ChevronRight className="w-4 h-4" />
        </button>
      </div>

      {recommendations.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {recommendations.map((product, index) => (
            <ProductCard key={`${product.store}-${index}`} product={product} />
          ))}
        </div>
      ) : (
        <p className={`text-center py-8 ${textSecondaryClasses}`}>
          No recommendations yet. Start searching to get personalized recommendations!
        </p>
      )}
    </div>
  );
};

export default RecommendationsSection;