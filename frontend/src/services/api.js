// frontend/src/services/api.js
import axios from 'axios';

// Create API instance
const API = axios.create({
  baseURL: 'http://127.0.0.1:8000/api/',
  timeout: 60000, // 30 seconds
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
  }
});

// Request interceptor for debugging
API.interceptors.request.use(
  (config) => {
    console.log('='.repeat(50));
    console.log('🚀 REQUEST:', config.method.toUpperCase(), config.url);
    console.log('📍 Full URL:', `${config.baseURL}${config.url}`);
    console.log('📦 Data:', config.data || 'No data');
    console.log('='.repeat(50));
    return config;
  },
  (error) => {
    console.error('❌ Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for debugging
API.interceptors.response.use(
  (response) => {
    console.log('='.repeat(50));
    console.log('✅ RESPONSE:', response.status, response.config.url);
    console.log('📊 Data:', response.data);
    console.log('='.repeat(50));
    return response;
  },
  (error) => {
    console.log('='.repeat(50));
    console.log('❌ ERROR RESPONSE:');
    
    if (error.code === 'ECONNABORTED') {
      console.error('⏰ Request Timeout');
    } else if (error.response) {
      console.error('📍 URL:', error.config?.url);
      console.error('📦 Status:', error.response.status);
      console.error('📊 Error Data:', error.response.data);
    } else if (error.request) {
      console.error('📡 No Response from Server');
    } else {
      console.error('❌ Error:', error.message);
    }
    
    console.log('='.repeat(50));
    return Promise.reject(error);
  }
);

// API Functions
export const searchProducts = async (query) => {
  try {
    const response = await API.get(`search/?q=${encodeURIComponent(query)}`);
    return response.data;
  } catch (error) {
    console.error('Search products error:', error);
    throw error;
  }
};

export const searchByImage = async (imageFile) => {
  const formData = new FormData();
  formData.append('image', imageFile);

  try {
    const response = await API.post('search-by-image/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  } catch (error) {
    console.error('Image search error:', error);
    throw error;
  }
};

export const testConnection = async () => {
  try {
    const response = await API.get('test/');
    return response.data;
  } catch (error) {
    console.error('Connection test failed:', error);
    throw error;
  }
};

export default API;