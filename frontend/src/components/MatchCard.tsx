import React from 'react';

interface MatchCardProps {
  match: {
    id: number;
    home_team_name: string;
    away_team_name: string;
    league: string;
    match_date: string;
    venue?: string;
    status: string;
    home_score?: number;
    away_score?: number;
    prediction?: {
      home_win_prob: number;
      draw_prob: number;
      away_win_prob: number;
      predicted_outcome: string;
      confidence: number;
    };
  };
  onSelect: (match: any) => void;
}

const MatchCard: React.FC<MatchCardProps> = ({ match, onSelect }) => {
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('ru-RU', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'scheduled': return 'text-blue-500';
      case 'live': return 'text-red-500';
      case 'finished': return 'text-green-500';
      default: return 'text-gray-500';
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'scheduled': return 'Запланирован';
      case 'live': return 'В прямом эфире';
      case 'finished': return 'Завершен';
      default: return status;
    }
  };

  const getPredictionColor = (outcome: string) => {
    switch (outcome) {
      case 'Home Win': return 'bg-green-100 text-green-800';
      case 'Draw': return 'bg-yellow-100 text-yellow-800';
      case 'Away Win': return 'bg-blue-100 text-blue-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div 
      className="glass-container p-6 hover:bg-white/20 transition-all duration-300 cursor-pointer"
      onClick={() => onSelect(match)}
    >
      <div className="flex justify-between items-start mb-4">
        <div className="flex-1">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-lg font-bold text-white">
              {match.home_team_name} vs {match.away_team_name}
            </h3>
            <span className={`text-sm font-medium ${getStatusColor(match.status)}`}>
              {getStatusText(match.status)}
            </span>
          </div>
          
          <div className="text-sm text-gray-300 mb-2">
            {match.league} • {formatDate(match.match_date)}
          </div>
          
          {match.venue && (
            <div className="text-sm text-gray-400">
              📍 {match.venue}
            </div>
          )}
        </div>
      </div>

      {/* Счет матча */}
      {(match.home_score !== null && match.away_score !== null) && (
        <div className="text-center mb-4">
          <div className="text-3xl font-bold text-white">
            {match.home_score} - {match.away_score}
          </div>
        </div>
      )}

      {/* Прогноз */}
      {match.prediction && (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-300">Прогноз:</span>
            <span className={`px-3 py-1 rounded-full text-xs font-medium ${getPredictionColor(match.prediction.predicted_outcome)}`}>
              {match.prediction.predicted_outcome}
            </span>
          </div>
          
          <div className="space-y-2">
            <div className="flex justify-between text-sm">
              <span className="text-gray-300">Победа хозяев:</span>
              <span className="text-white font-medium">
                {(match.prediction.home_win_prob * 100).toFixed(1)}%
              </span>
            </div>
            <div className="w-full bg-gray-700 rounded-full h-2">
              <div 
                className="bg-green-500 h-2 rounded-full transition-all duration-500"
                style={{ width: `${match.prediction.home_win_prob * 100}%` }}
              ></div>
            </div>
            
            <div className="flex justify-between text-sm">
              <span className="text-gray-300">Ничья:</span>
              <span className="text-white font-medium">
                {(match.prediction.draw_prob * 100).toFixed(1)}%
              </span>
            </div>
            <div className="w-full bg-gray-700 rounded-full h-2">
              <div 
                className="bg-yellow-500 h-2 rounded-full transition-all duration-500"
                style={{ width: `${match.prediction.draw_prob * 100}%` }}
              ></div>
            </div>
            
            <div className="flex justify-between text-sm">
              <span className="text-gray-300">Победа гостей:</span>
              <span className="text-white font-medium">
                {(match.prediction.away_win_prob * 100).toFixed(1)}%
              </span>
            </div>
            <div className="w-full bg-gray-700 rounded-full h-2">
              <div 
                className="bg-blue-500 h-2 rounded-full transition-all duration-500"
                style={{ width: `${match.prediction.away_win_prob * 100}%` }}
              ></div>
            </div>
          </div>
          
          <div className="flex justify-between text-sm pt-2 border-t border-white/20">
            <span className="text-gray-300">Уверенность:</span>
            <span className="text-white font-medium">
              {(match.prediction.confidence * 100).toFixed(1)}%
            </span>
          </div>
        </div>
      )}

      {/* Кнопка для получения детальной информации */}
      <div className="mt-4 text-center">
        <button className="text-blue-400 hover:text-blue-300 text-sm font-medium transition-colors">
          Подробнее →
        </button>
      </div>
    </div>
  );
};

export default MatchCard;
