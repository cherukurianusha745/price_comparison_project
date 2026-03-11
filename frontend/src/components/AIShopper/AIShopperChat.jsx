import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Loader, ExternalLink } from 'lucide-react';
import { useTheme } from '../../context/ThemeContext';
import ReactMarkdown from 'react-markdown';

const AIShopperChat = () => {
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'bot',
      content: "👋 Hi! I'm your AI Shopping Assistant. I can help you compare prices across Amazon and Flipkart, find the best deals, and answer questions about products. Try asking:\n\n- Compare iPhone 13 prices\n- Best laptop under 50000\n- Price of Samsung S23\n- Best deal on headphones"
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);
  const { theme } = useTheme();

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: input
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await fetch('http://127.0.0.1:8000/api/ai-shopper/chat/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message: input })
      });

      const data = await response.json();

      if (data.success) {
        const botMessage = {
          id: Date.now() + 1,
          type: 'bot',
          content: data.response
        };
        setMessages(prev => [...prev, botMessage]);
      } else {
        throw new Error(data.error || 'Failed to get response');
      }
    } catch (error) {
      console.error('Chat error:', error);
      const errorMessage = {
        id: Date.now() + 1,
        type: 'bot',
        content: 'Sorry, I encountered an error. Please try again.'
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // Theme-based classes
  const containerClasses = theme === 'dark'
    ? 'bg-black'
    : 'bg-gray-50';

  const chatContainerClasses = theme === 'dark'
    ? 'bg-gray-900'
    : 'bg-white';

  const userMessageClasses = theme === 'dark'
    ? 'bg-indigo-600 text-white'
    : 'bg-indigo-600 text-white';

  const botMessageClasses = theme === 'dark'
    ? 'bg-gray-800 text-gray-200'
    : 'bg-gray-100 text-gray-800';

  const inputClasses = theme === 'dark'
    ? 'bg-gray-800 text-white border-gray-700 focus:ring-indigo-500'
    : 'bg-white text-gray-900 border-gray-300 focus:ring-indigo-500';

  return (
    <div className={`flex flex-col h-full ${containerClasses}`}>
      {/* Chat Header */}
      <div className="p-4 border-b border-gray-200 dark:border-gray-800">
        <div className="flex items-center gap-3">
          <Bot className="w-6 h-6 text-indigo-600" />
          <h2 className={`text-lg font-semibold ${theme === 'dark' ? 'text-white' : 'text-gray-900'}`}>
            AI Shopping Assistant
          </h2>
        </div>
        <p className={`text-sm mt-1 ${theme === 'dark' ? 'text-gray-400' : 'text-gray-500'}`}>
          Ask me about prices, deals, and product comparisons
        </p>
      </div>

      {/* Messages Area */}
      <div className={`flex-1 overflow-y-auto p-4 space-y-4 ${chatContainerClasses}`}>
        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[80%] rounded-lg p-4 ${
                message.type === 'user' ? userMessageClasses : botMessageClasses
              }`}
            >
              <div className="flex items-start gap-2">
                {message.type === 'bot' && <Bot className="w-4 h-4 mt-1 flex-shrink-0" />}
                {message.type === 'user' && <User className="w-4 h-4 mt-1 flex-shrink-0" />}
                <div className="prose prose-sm dark:prose-invert max-w-none">
                  <ReactMarkdown
                    components={{
                      a: ({ node, ...props }) => (
                        <a
                          {...props}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-indigo-400 hover:text-indigo-300 underline inline-flex items-center gap-1"
                        >
                          {props.children}
                          <ExternalLink className="w-3 h-3" />
                        </a>
                      )
                    }}
                  >
                    {message.content}
                  </ReactMarkdown>
                </div>
              </div>
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className={`rounded-lg p-4 ${botMessageClasses}`}>
              <div className="flex items-center gap-2">
                <Bot className="w-4 h-4" />
                <Loader className="w-4 h-4 animate-spin" />
                <span>Thinking...</span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="p-4 border-t border-gray-200 dark:border-gray-800">
        <div className="flex gap-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask about products, prices, or deals..."
            rows="1"
            className={`flex-1 resize-none rounded-lg border px-4 py-3 focus:outline-none focus:ring-2 transition-shadow ${inputClasses}`}
            style={{ minHeight: '44px' }}
          />
          <button
            onClick={handleSend}
            disabled={loading || !input.trim()}
            className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
          >
            <Send className="w-5 h-5" />
          </button>
        </div>
        <p className={`text-xs mt-2 ${theme === 'dark' ? 'text-gray-500' : 'text-gray-400'}`}>
          Examples: "Compare iPhone 13 prices", "Best laptop under 50000", "Price of Samsung S23"
        </p>
      </div>
    </div>
  );
};

export default AIShopperChat;