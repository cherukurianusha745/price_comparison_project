import React from "react";
import { useNavigate } from "react-router-dom";
import { Bot } from "lucide-react";
import { useTheme } from '../../context/ThemeContext';

const AIShopperCard = () => {
  const navigate = useNavigate();
  const { theme } = useTheme();

  const cardClasses = theme === 'dark'
    ? 'bg-gray-900'
    : 'bg-white';

  const textClasses = theme === 'dark'
    ? 'text-gray-300'
    : 'text-gray-500';

  return (
    <div className={`rounded-xl shadow p-6 flex flex-col w-full h-full justify-between ${cardClasses}`}>
      <div>
        <div className="flex gap-2 items-center mb-3">
          <Bot className="text-indigo-600" />
          <h3 className={`font-semibold ${theme === 'dark' ? 'text-white' : 'text-gray-900'}`}>
            AI Price Comparison Assistant
          </h3>
        </div>

        <p className={`text-sm ${textClasses}`}>
          Compare prices instantly across Amazon and Flipkart using AI. Get the best deals and product recommendations.
        </p>
      </div>

      <button
        onClick={() => navigate("/ai-shopper")}
        className="mt-6 bg-indigo-600 text-white py-2 rounded-lg hover:bg-indigo-700 transition-colors"
      >
        Chat with AI Assistant
      </button>

    </div>
  );
};

export default AIShopperCard;