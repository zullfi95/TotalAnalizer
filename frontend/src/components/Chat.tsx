import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';

interface Message {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string;
}

interface ChatProps {
  matchId?: number;
}

const Chat: React.FC<ChatProps> = ({ matchId }) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Инициализация при монтировании - добавляем приветственное сообщение
  useEffect(() => {
    if (messages.length === 0) {
      setMessages([{
        role: 'system',
        content: 'Привет! Я AI-ассистент. Могу помочь с анализом матчей и прогнозами.',
        timestamp: new Date().toISOString()
      }]);
    }
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMessage: Message = {
      role: 'user',
      content: input,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await axios.post('http://127.0.0.1:8000/api/chat/ask', {
        message: input,
        match_id: matchId
      });

      const assistantMessage: Message = {
        role: 'assistant',
        content: response.data.response,
        timestamp: response.data.timestamp
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage: Message = {
        role: 'assistant',
        content: 'Извините, произошла ошибка при отправке сообщения.',
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="flex flex-col h-full bg-gradient-to-br from-gray-900 via-blue-900/20 to-gray-900 rounded-xl overflow-hidden shadow-2xl border border-white/10 backdrop-blur-sm" style={{
      boxShadow: '0 8px 32px 0 rgba(31, 38, 135, 0.37)'
    }}>
      {/* Header with animated gradient */}
      <div className="relative p-5 bg-gradient-to-r from-blue-600 via-purple-600 to-cyan-500 shadow-lg" style={{
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%)',
        backgroundSize: '200% 200%',
        animation: 'gradientShift 10s ease infinite'
      }}>
        <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/20 to-transparent animate-shimmer"></div>
        <div className="relative flex items-center gap-3">
          <div className="w-10 h-10 rounded-full bg-white/20 backdrop-blur-sm flex items-center justify-center shadow-lg">
            <span className="text-2xl">🤖</span>
          </div>
          <div className="flex-1">
            <h3 className="text-xl font-bold text-white drop-shadow-lg flex items-center gap-2">
              AI Аналитик
              <span className="inline-block w-2 h-2 bg-green-400 rounded-full animate-pulse shadow-lg shadow-green-400/50"></span>
            </h3>
            <p className="text-sm text-white/90 flex items-center gap-2">
              {matchId ? (
                <>
                  <span className="w-1.5 h-1.5 bg-yellow-400 rounded-full animate-pulse"></span>
                  Режим анализа матча
                </>
              ) : (
                <>
                  <span className="w-1.5 h-1.5 bg-blue-300 rounded-full animate-pulse"></span>
                  Общий чат
                </>
              )}
            </p>
          </div>
        </div>
      </div>

      {/* Messages area with custom scrollbar */}
      <div className="flex-1 overflow-y-auto p-5 space-y-4 chat-messages" style={{
        scrollbarWidth: 'thin',
        scrollbarColor: '#4a5568 transparent'
      }}>
        <style>{`
          .chat-messages::-webkit-scrollbar {
            width: 6px;
          }
          .chat-messages::-webkit-scrollbar-track {
            background: transparent;
          }
          .chat-messages::-webkit-scrollbar-thumb {
            background: rgba(255, 255, 255, 0.2);
            border-radius: 10px;
          }
          .chat-messages::-webkit-scrollbar-thumb:hover {
            background: rgba(255, 255, 255, 0.3);
          }
          @keyframes gradientShift {
            0%, 100% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
          }
        `}</style>

        {messages.length === 0 && (
          <div className="text-center text-gray-300 mt-12 fade-in">
            <div className="w-20 h-20 mx-auto mb-4 rounded-full bg-gradient-to-r from-blue-500 to-purple-500 flex items-center justify-center animate-pulse shadow-lg">
              <span className="text-4xl">💬</span>
            </div>
            <p className="text-xl font-semibold mb-2">Добро пожаловать!</p>
            <p className="text-sm text-gray-400">Начните диалог с AI аналитиком</p>
            {matchId && (
              <p className="text-xs mt-3 px-3 py-1 inline-block bg-yellow-500/20 text-yellow-300 rounded-full border border-yellow-500/30">
                ✨ Контекст матча активен
              </p>
            )}
          </div>
        )}

        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'} fade-in`}
            style={{ animationDelay: `${index * 0.1}s` }}
          >
            <div className="flex items-start gap-3 max-w-[85%] group">
              {message.role === 'assistant' && (
                <div className="w-8 h-8 rounded-full bg-gradient-to-r from-blue-500 to-purple-500 flex items-center justify-center flex-shrink-0 shadow-lg">
                  <span className="text-sm">🤖</span>
                </div>
              )}
              
              <div className="flex flex-col">
                <div
                  className={`rounded-2xl px-4 py-3 ${
                    message.role === 'user'
                      ? 'bg-gradient-to-r from-blue-500 to-cyan-500 text-white shadow-lg shadow-blue-500/30'
                      : message.role === 'system'
                      ? 'bg-gradient-to-r from-yellow-900/40 to-orange-900/40 text-yellow-100 border border-yellow-500/30 shadow-lg'
                      : 'bg-white/10 backdrop-blur-sm text-gray-100 shadow-lg hover:bg-white/15 transition-colors'
                  }`}
                  style={{
                    backdropFilter: 'blur(10px)',
                  }}
                >
                  <p className="whitespace-pre-wrap leading-relaxed">{message.content}</p>
                </div>
                
                <p className={`text-xs mt-1 px-2 ${message.role === 'user' ? 'text-right text-gray-400' : 'text-left text-gray-500'}`}>
                  {new Date(message.timestamp).toLocaleTimeString('ru-RU', {
                    hour: '2-digit',
                    minute: '2-digit'
                  })}
                </p>
              </div>

              {message.role === 'user' && (
                <div className="w-8 h-8 rounded-full bg-gradient-to-r from-cyan-400 to-blue-500 flex items-center justify-center flex-shrink-0 shadow-lg">
                  <span className="text-sm">👤</span>
                </div>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start fade-in">
            <div className="flex items-start gap-3">
              <div className="w-8 h-8 rounded-full bg-gradient-to-r from-blue-500 to-purple-500 flex items-center justify-center shadow-lg">
                <span className="text-sm">🤖</span>
              </div>
              <div className="bg-white/10 backdrop-blur-sm text-gray-100 rounded-2xl px-4 py-3 shadow-lg">
                <div className="flex space-x-2">
                  <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '0s' }}></div>
                  <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                  <div className="w-2 h-2 bg-cyan-400 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                </div>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input area with modern design */}
      <div className="p-4 bg-gradient-to-t from-gray-900 via-gray-800/50 to-transparent border-t border-white/10">
        <div className="flex gap-3 items-end">
          <div className="flex-1 relative">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Напишите сообщение..."
              className="w-full px-4 py-3 bg-white/10 backdrop-blur-sm border border-white/20 rounded-xl text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none transition-all hover:bg-white/15"
              rows={3}
              disabled={loading}
            />
            <div className="absolute bottom-2 right-2 text-xs text-gray-400">
              {input.length > 0 && input.length}/500
            </div>
          </div>
          
          <button
            onClick={sendMessage}
            disabled={loading || !input.trim()}
            className="px-6 py-3 bg-gradient-to-r from-blue-500 to-purple-500 text-white rounded-xl font-medium hover:from-blue-600 hover:to-purple-600 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg shadow-blue-500/30 hover:shadow-blue-500/50 hover:scale-105 active:scale-95 flex items-center gap-2"
          >
            {loading ? (
              <>
                <svg className="animate-spin h-5 w-5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                <span>Отправка...</span>
              </>
            ) : (
              <>
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                </svg>
                <span>Отправить</span>
              </>
            )}
          </button>
        </div>
        
        {matchId && (
          <div className="mt-2 text-xs text-center text-yellow-300/70 flex items-center justify-center gap-2">
            <span className="w-1 h-1 bg-yellow-400 rounded-full animate-pulse"></span>
            Анализируется контекст матча
          </div>
        )}
      </div>
    </div>
  );
};

export default Chat;
