import React, { useState, useEffect } from 'react';
import axios from 'axios';

interface ApiStatusProps {
  onStatusChange?: (status: 'online' | 'offline' | 'demo') => void;
}

const ApiStatus: React.FC<ApiStatusProps> = ({ onStatusChange }) => {
  const [status, setStatus] = useState<'checking' | 'online' | 'offline' | 'demo'>('checking');
  const [apiInfo, setApiInfo] = useState<any>(null);

  const checkApiStatus = async () => {
    try {
      const response = await axios.get('http://127.0.0.1:8000/health');
      setApiInfo(response.data);
      
      // Проверяем статус модели
      if (response.data.model_status === 'loaded') {
        setStatus('online');
        onStatusChange?.('online');
      } else {
        setStatus('demo');
        onStatusChange?.('demo');
      }
    } catch (error) {
      setStatus('offline');
      onStatusChange?.('offline');
          }
    };

  useEffect(() => {
    checkApiStatus();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const getStatusColor = () => {
    switch (status) {
      case 'online': return 'text-green-400';
      case 'demo': return 'text-yellow-400';
      case 'offline': return 'text-red-400';
      default: return 'text-gray-400';
    }
  };

  const getStatusText = () => {
    switch (status) {
      case 'online': return 'API Online';
      case 'demo': return 'Demo Mode';
      case 'offline': return 'API Offline';
      default: return 'Checking...';
    }
  };

  const getStatusIcon = () => {
    switch (status) {
      case 'online': return '🟢';
      case 'demo': return '🟡';
      case 'offline': return '🔴';
      default: return '⏳';
    }
  };

  return (
    <div className="bg-white/10 backdrop-blur-sm rounded-xl p-4 border border-white/20">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <span className="text-2xl">{getStatusIcon()}</span>
          <div>
            <div className={`text-sm font-medium ${getStatusColor()}`}>
              {getStatusText()}
            </div>
            {apiInfo && (
              <div className="text-xs text-gray-400">
                Model: {apiInfo.model_status || 'Unknown'}
              </div>
            )}
          </div>
        </div>
        
        <button
          onClick={checkApiStatus}
          className="px-3 py-1 text-xs bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
        >
          Refresh
        </button>
      </div>
      
      {status === 'demo' && (
        <div className="mt-3 p-2 bg-yellow-500/10 border border-yellow-500/20 rounded-lg">
          <div className="text-xs text-yellow-300">
            💡 Demo Mode: Using simulated data for testing
          </div>
        </div>
      )}
      
      {status === 'offline' && (
        <div className="mt-3 p-2 bg-red-500/10 border border-red-500/20 rounded-lg">
          <div className="text-xs text-red-300">
            ⚠️ Backend API is not responding. Please check if the server is running.
          </div>
        </div>
      )}
    </div>
  );
};

export default ApiStatus;

