import React, { useState, useRef } from "react";
import { Search, Loader, ExternalLink, TrendingUp, Award, AlertCircle, Camera, X } from "lucide-react";
import { searchProducts, searchByImage } from "../services/api";

const SearchResults = () => {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [imageFile, setImageFile] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const fileInputRef = useRef(null);

  const handleSearch = async () => {
    if (!query.trim()) return;

    setLoading(true);
    setError(null);
    setImageFile(null);
    setImagePreview(null);

    try {
      const data = await searchProducts(query);
      console.log('Search results:', data);
      
      if (data && data.success) {
        setResults(data);
        if (data.amazon?.price === 0 && data.flipkart?.price === 0) {
          setError('Showing search links - Click to view products on the websites');
        }
      } else {
        setError('No results found');
      }
    } catch (error) {
      console.error("Search failed", error);
      setError('Search failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleImageUpload = (event) => {
    const file = event.target.files[0];
    if (file) {
      setImageFile(file);
      
      // Create preview
      const reader = new FileReader();
      reader.onloadend = () => {
        setImagePreview(reader.result);
      };
      reader.readAsDataURL(file);
      
      // Automatically search with image
      handleImageSearch(file);
    }
  };

  const handleImageSearch = async (file) => {
    setLoading(true);
    setError(null);
    setQuery("");

    try {
      const data = await searchByImage(file);
      console.log('Image search results:', data);
      
      if (data && data.success) {
        setResults(data);
        if (data.query) {
          setQuery(data.query);
        }
      } else {
        setError('No results found from image');
      }
    } catch (error) {
      console.error("Image search failed", error);
      setError('Failed to search by image. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const clearImageUpload = () => {
    setImageFile(null);
    setImagePreview(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') handleSearch();
  };

  // Helper function to check if product is a fallback
  const isFallbackProduct = (product) => {
    return product?.price === 0 || product?.title?.includes('on Amazon') || product?.title?.includes('on Flipkart');
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="flex items-center gap-3">
            <TrendingUp className="w-8 h-8 text-blue-600" />
            <h1 className="text-2xl font-bold text-gray-900">
              Price Comparison
            </h1>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Search Bar with Image Upload */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-8">
          <div className="flex flex-col gap-4">
            {/* Search Input and Buttons */}
            <div className="flex gap-2">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Search product (ex: iPhone 13, Nike Shoes, Tshirts)"
                className="flex-1 border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              <button
                onClick={handleSearch}
                disabled={loading}
                className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 flex items-center gap-2"
              >
                <Search className="w-5 h-5" />
                Search
              </button>
              
              {/* Image Upload Button */}
              <button
                onClick={() => fileInputRef.current?.click()}
                disabled={loading}
                className="px-4 py-3 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 disabled:opacity-50 flex items-center gap-2"
                title="Search by image"
              >
                <Camera className="w-5 h-5" />
                <span className="hidden sm:inline">Upload</span>
              </button>
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                onChange={handleImageUpload}
                className="hidden"
              />
            </div>

            {/* Image Preview */}
            {imagePreview && (
              <div className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
                <img 
                  src={imagePreview} 
                  alt="Preview" 
                  className="w-12 h-12 object-cover rounded-lg"
                />
                <div className="flex-1">
                  <p className="text-sm text-gray-600">Searching by image...</p>
                  <p className="text-xs text-gray-500 truncate">{imageFile?.name}</p>
                </div>
                <button
                  onClick={clearImageUpload}
                  className="p-1 hover:bg-gray-200 rounded-full"
                >
                  <X className="w-4 h-4 text-gray-500" />
                </button>
              </div>
            )}

            <p className="text-xs text-gray-500">
              Try specific searches like "Men's Cotton Tshirt" for better results
            </p>
          </div>
        </div>

        {/* Loading */}
        {loading && (
          <div className="bg-white rounded-lg shadow-md p-12 text-center">
            <Loader className="animate-spin w-12 h-12 text-blue-600 mx-auto mb-4" />
            <p className="text-lg text-gray-600">Searching for best deals...</p>
          </div>
        )}

        {/* Error/Warning Message */}
        {error && !loading && (
          <div className={`${error.includes('Showing') ? 'bg-blue-50 border-blue-200' : 'bg-red-50 border-red-200'} border rounded-lg p-4 mb-6 text-center`}>
            <div className="flex items-center justify-center gap-2">
              <AlertCircle className={`w-5 h-5 ${error.includes('Showing') ? 'text-blue-600' : 'text-red-600'}`} />
              <p className={`${error.includes('Showing') ? 'text-blue-700' : 'text-red-700'}`}>{error}</p>
            </div>
          </div>
        )}

        {/* Results */}
        {results && !loading && (
          <div className="space-y-6">
            <h2 className="text-2xl font-bold text-gray-900">
              Best Price for "{results.query}"
            </h2>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Amazon Card */}
              {results.amazon ? (
                <div className={`bg-white rounded-lg shadow-md overflow-hidden ${isFallbackProduct(results.amazon) ? 'border-2 border-yellow-200' : ''}`}>
                  <div className="h-48 bg-gray-100 p-4 relative">
                    {isFallbackProduct(results.amazon) && (
                      <div className="absolute top-2 right-2 bg-yellow-100 text-yellow-700 text-xs px-2 py-1 rounded">
                        Direct Link
                      </div>
                    )}
                    {results.amazon.image ? (
                      <img 
                        src={results.amazon.image} 
                        alt={results.amazon.title}
                        className="w-full h-full object-contain"
                        onError={(e) => {
                          e.target.onerror = null;
                          e.target.src = 'https://via.placeholder.com/300?text=Amazon';
                        }}
                      />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center text-gray-400">
                        <img 
                          src="https://via.placeholder.com/300?text=Amazon" 
                          alt="Amazon"
                          className="w-full h-full object-contain"
                        />
                      </div>
                    )}
                  </div>
                  <div className="p-6">
                    <div className="flex items-center justify-between mb-2">
                      <h3 className="text-xl font-bold text-gray-800">Amazon</h3>
                      {results.amazon.price > 0 && results.amazon.price < (results.flipkart?.price || Infinity) && (
                        <span className="bg-yellow-400 text-xs px-2 py-1 rounded-full flex items-center gap-1">
                          <Award className="w-3 h-3" /> Best Price
                        </span>
                      )}
                    </div>
                    
                    {results.amazon.price > 0 ? (
                      <p className="text-3xl font-bold text-green-600 mb-2">
                        ₹{results.amazon.price?.toLocaleString()}
                      </p>
                    ) : (
                      <p className="text-lg text-gray-500 mb-2">Price not available</p>
                    )}
                    
                    <p className="text-sm text-gray-600 mb-4 line-clamp-2">
                      {results.amazon.title}
                    </p>
                    
                    {results.amazon.rating && results.amazon.rating !== 'No ratings' && (
                      <p className="text-sm text-gray-500 mb-4">
                        Rating: {results.amazon.rating}
                      </p>
                    )}
                    
                    <a
                      href={results.amazon.link}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center justify-center gap-2 w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition-colors"
                    >
                      {isFallbackProduct(results.amazon) ? 'Search on Amazon' : 'View on Amazon'}
                      <ExternalLink className="w-4 h-4" />
                    </a>
                  </div>
                </div>
              ) : (
                <div className="bg-gray-50 rounded-lg p-12 text-center border-2 border-dashed border-gray-200">
                  <p className="text-gray-500">No Amazon product found</p>
                </div>
              )}

              {/* Flipkart Card */}
              {results.flipkart ? (
                <div className={`bg-white rounded-lg shadow-md overflow-hidden ${isFallbackProduct(results.flipkart) ? 'border-2 border-yellow-200' : ''}`}>
                  <div className="h-48 bg-gray-100 p-4 relative">
                    {isFallbackProduct(results.flipkart) && (
                      <div className="absolute top-2 right-2 bg-yellow-100 text-yellow-700 text-xs px-2 py-1 rounded">
                        Direct Link
                      </div>
                    )}
                    {results.flipkart.image ? (
                      <img 
                        src={results.flipkart.image} 
                        alt={results.flipkart.title}
                        className="w-full h-full object-contain"
                        onError={(e) => {
                          e.target.onerror = null;
                          e.target.src = 'https://via.placeholder.com/300?text=Flipkart';
                        }}
                      />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center text-gray-400">
                        <img 
                          src="https://via.placeholder.com/300?text=Flipkart" 
                          alt="Flipkart"
                          className="w-full h-full object-contain"
                        />
                      </div>
                    )}
                  </div>
                  <div className="p-6">
                    <div className="flex items-center justify-between mb-2">
                      <h3 className="text-xl font-bold text-gray-800">Flipkart</h3>
                      {results.flipkart.price > 0 && results.flipkart.price < (results.amazon?.price || Infinity) && (
                        <span className="bg-yellow-400 text-xs px-2 py-1 rounded-full flex items-center gap-1">
                          <Award className="w-3 h-3" /> Best Price
                        </span>
                      )}
                    </div>
                    
                    {results.flipkart.price > 0 ? (
                      <p className="text-3xl font-bold text-green-600 mb-2">
                        ₹{results.flipkart.price?.toLocaleString()}
                      </p>
                    ) : (
                      <p className="text-lg text-gray-500 mb-2">Price not available</p>
                    )}
                    
                    <p className="text-sm text-gray-600 mb-4 line-clamp-2">
                      {results.flipkart.title}
                    </p>
                    
                    {results.flipkart.rating && results.flipkart.rating !== 'No ratings' && (
                      <p className="text-sm text-gray-500 mb-4">
                        Rating: {results.flipkart.rating}
                      </p>
                    )}
                    
                    <a
                      href={results.flipkart.link}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center justify-center gap-2 w-full bg-purple-600 text-white py-3 rounded-lg hover:bg-purple-700 transition-colors"
                    >
                      {isFallbackProduct(results.flipkart) ? 'Search on Flipkart' : 'View on Flipkart'}
                      <ExternalLink className="w-4 h-4" />
                    </a>
                  </div>
                </div>
              ) : (
                <div className="bg-gray-50 rounded-lg p-12 text-center border-2 border-dashed border-gray-200">
                  <p className="text-gray-500">No Flipkart product found</p>
                </div>
              )}
            </div>

            {/* Savings Summary */}
            {results.amazon && results.flipkart && results.amazon.price > 0 && results.flipkart.price > 0 && (
              <div className="bg-green-50 border border-green-200 rounded-lg p-6 text-center">
                {results.amazon.price < results.flipkart.price ? (
                  <p className="text-green-700 font-medium text-lg">
                    🏆 Amazon is cheaper by ₹{(results.flipkart.price - results.amazon.price).toLocaleString()}
                  </p>
                ) : results.flipkart.price < results.amazon.price ? (
                  <p className="text-green-700 font-medium text-lg">
                    🏆 Flipkart is cheaper by ₹{(results.amazon.price - results.flipkart.price).toLocaleString()}
                  </p>
                ) : (
                  <p className="text-green-700 font-medium text-lg">
                    Both stores have the same price!
                  </p>
                )}
              </div>
            )}

            {/* Message for fallback products */}
            {results.amazon && results.flipkart && 
             isFallbackProduct(results.amazon) && isFallbackProduct(results.flipkart) && (
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 text-center">
                <p className="text-yellow-700">
                  ⚡ Direct links to search results. Click the buttons above to view products on the websites.
                </p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default SearchResults;