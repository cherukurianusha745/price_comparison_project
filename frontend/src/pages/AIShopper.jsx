import React from 'react';
import AIShopperChat from '../components/AIShopper/AIShopperChat';
import { useTheme } from '../context/ThemeContext';

const AIShopper = () => {
  const { theme } = useTheme();

  const bgClasses = theme === 'dark'
    ? 'bg-black'
    : 'bg-gray-50';

  return (
    <div className={`h-full ${bgClasses}`}>
      <AIShopperChat />
    </div>
  );
};

export default AIShopper;