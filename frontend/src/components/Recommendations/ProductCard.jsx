import React from 'react';
import { useTheme } from '../../context/ThemeContext';
import { Star, ShoppingCart, Heart, ExternalLink } from 'lucide-react';

const ProductCard = ({ product }) => {
  const { theme } = useTheme();

  if (!product) return null;

  // Theme-based classes
  const cardClasses = theme === 'dark'
    ? 'bg-gray-900 border-gray-800 hover:border-gray-700'
    : 'bg-white border-gray-200 hover:border-gray-300';

  const textPrimaryClasses = theme === 'dark'
    ? 'text-white'
    : 'text-gray-900';

  const textSecondaryClasses = theme === 'dark'
    ? 'text-gray-400'
    : 'text-gray-500';

  const storeClasses = theme === 'dark'
    ? 'text-indigo-400 bg-gray-800'
    : 'text-indigo-600 bg-indigo-50';

  const buttonClasses = theme === 'dark'
    ? 'bg-indigo-600 hover:bg-indigo-700 text-white'
    : 'bg-indigo-600 hover:bg-indigo-700 text-white';

  const getStoreIcon = (store) => {
    switch(store?.toLowerCase()) {
      case 'amazon':
        return '🛒';
      case 'flipkart':
        return '🛍️';
      default:
        return '📦';
    }
  };

  const formatPrice = (price) => {
    if (!price) return 'Price not available';
    return `₹${price.toLocaleString('en-IN')}`;
  };

  const getRatingDisplay = (rating) => {
    if (!rating || rating === 'No ratings') return 'No ratings';
    if (typeof rating === 'string' && rating.includes('out of')) {
      return rating.split(' ')[0];
    }
    return rating;
  };

  return (
    <div className={`rounded-lg border p-3 transition-all duration-300 hover:shadow-lg ${cardClasses}`}>
      <div className="relative mb-3">
        {product.image ? (
          <img 
            src={product.image} 
            alt={product.title}
            className="w-full h-32 object-contain rounded-lg bg-gray-100 dark:bg-gray-800"
            onError={(e) => {
              e.target.onerror = null;
              e.target.src = 'https://via.placeholder.com/150?text=No+Image';
            }}
          />
        ) : (
          <div className={`w-full h-32 ${theme === 'dark' ? 'bg-gray-800' : 'bg-gray-100'} rounded-lg flex items-center justify-center text-4xl`}>
            {getStoreIcon(product.store)}
          </div>
        )}
        <button className="absolute top-2 right-2 p-1.5 bg-white/90 dark:bg-gray-800/90 rounded-full hover:bg-white dark:hover:bg-gray-700 transition-colors">
          <Heart className="w-4 h-4 text-gray-600 dark:text-gray-300" />
        </button>
        {product.recommendation_reason && (
          <span className="absolute bottom-2 left-2 px-2 py-1 bg-indigo-600 text-white text-xs font-medium rounded-full max-w-[80%] truncate">
            {product.recommendation_reason}
          </span>
        )}
      </div>

      <h4 className={`font-medium text-sm mb-1 line-clamp-2 ${textPrimaryClasses}`}>
        {product.title || product.name}
      </h4>

      <div className="flex items-center gap-1 mb-2">
        <Star className="w-3 h-3 fill-yellow-400 text-yellow-400" />
        <span className={`text-xs ${textSecondaryClasses}`}>
          {getRatingDisplay(product.rating)}
        </span>
        {product.store && (
          <span className={`text-xs ml-auto px-2 py-0.5 rounded-full ${storeClasses}`}>
            {product.store}
          </span>
        )}
      </div>

      <div className="flex items-center justify-between mb-3">
        <span className={`text-lg font-bold ${textPrimaryClasses}`}>
          {formatPrice(product.price)}
        </span>
      </div>

      <a
        href={product.link || '#'}
        target="_blank"
        rel="noopener noreferrer"
        className={`w-full py-2 rounded-lg text-xs font-medium flex items-center justify-center gap-1 transition-colors ${buttonClasses}`}
      >
        <ShoppingCart className="w-3 h-3" />
        View on {product.store || 'Store'}
        <ExternalLink className="w-3 h-3" />
      </a>
    </div>
  );
};

export default ProductCard;