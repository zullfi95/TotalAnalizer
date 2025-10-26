import React from 'react';

interface HeadToHeadProps {
  h2h: {
    home_team: string;
    away_team: string;
    head_to_head: Array<any>;
  } | null;
}

const HeadToHead: React.FC<HeadToHeadProps> = ({ h2h }) => {
  // Проверяем, что данные загружены
  if (!h2h) {
    return (
      <div className="bg-white/10 backdrop-blur-sm rounded-xl p-6 border border-white/20">
        <div className="text-center text-gray-300">
          Загрузка данных очных встреч...
        </div>
      </div>
    );
  }

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('ru-RU', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric'
    });
  };

  const getResultColor = (result: string) => {
    switch (result) {
      case 'home': return 'text-green-400';
      case 'away': return 'text-blue-400';
      case 'draw': return 'text-yellow-400';
      default: return 'text-gray-400';
    }
  };

  const getResultText = (result: string) => {
    switch (result) {
      case 'home': return 'Победа хозяев';
      case 'away': return 'Победа гостей';
      case 'draw': return 'Ничья';
      default: return result;
    }
  };

  // Обрабатываем данные H2H
  const h2hData = h2h.head_to_head || [];
  const totalMatches = h2hData.length;
  const homeWins = h2hData.filter((match: any) => match.result === 'home').length;
  const awayWins = h2hData.filter((match: any) => match.result === 'away').length;
  const draws = h2hData.filter((match: any) => match.result === 'draw').length;

  const homeWinPercentage = totalMatches > 0 
    ? ((homeWins / totalMatches) * 100).toFixed(1)
    : '0.0';

  const awayWinPercentage = totalMatches > 0 
    ? ((awayWins / totalMatches) * 100).toFixed(1)
    : '0.0';

  const drawPercentage = totalMatches > 0 
    ? ((draws / totalMatches) * 100).toFixed(1)
    : '0.0';

  return (
    <div className="bg-white/10 backdrop-blur-sm rounded-xl p-6 border border-white/20">
      <div className="text-center mb-6">
        <h3 className="text-xl font-bold text-white mb-2">
          {h2h.home_team} vs {h2h.away_team}
        </h3>
        <div className="text-sm text-gray-300">
          История встреч ({totalMatches} матчей)
        </div>
      </div>

      {/* Общая статистика */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="text-center">
          <div className="text-2xl font-bold text-green-400">{homeWins}</div>
          <div className="text-sm text-gray-300">Победы {h2h.home_team}</div>
          <div className="text-xs text-gray-400">{homeWinPercentage}%</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-yellow-400">{draws}</div>
          <div className="text-sm text-gray-300">Ничьи</div>
          <div className="text-xs text-gray-400">{drawPercentage}%</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-blue-400">{awayWins}</div>
          <div className="text-sm text-gray-300">Победы {h2h.away_team}</div>
          <div className="text-xs text-gray-400">{awayWinPercentage}%</div>
        </div>
      </div>

      {/* Последние встречи */}
      {h2hData.length > 0 && (
        <div>
          <div className="text-sm text-gray-300 mb-3">Последние встречи:</div>
          <div className="space-y-2">
            {h2hData.slice(0, 5).map((match: any, index: number) => (
              <div key={index} className="flex items-center justify-between p-3 bg-white/5 rounded-lg">
                <div className="flex-1">
                  <div className="text-sm text-white">
                    {match.home_team || h2h.home_team} vs {match.away_team || h2h.away_team}
                  </div>
                  <div className="text-xs text-gray-400">
                    {match.date ? formatDate(match.date) : 'Дата неизвестна'}
                  </div>
                </div>
                <div className="text-center">
                  <div className="text-sm font-bold text-white">
                    {match.home_score || 0} - {match.away_score || 0}
                  </div>
                  <div className={`text-xs font-medium ${getResultColor(match.result || 'unknown')}`}>
                    {getResultText(match.result || 'unknown')}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Сообщение, если нет данных */}
      {h2hData.length === 0 && (
        <div className="text-center text-gray-400 py-8">
          <div className="text-4xl mb-4">📊</div>
          <div className="text-lg mb-2">Нет данных о встречах</div>
          <div className="text-sm">История очных встреч между этими командами не найдена</div>
        </div>
      )}

      {/* Прогресс-бары */}
      <div className="mt-6 space-y-3">
        <div>
          <div className="flex justify-between text-sm mb-1">
            <span className="text-gray-300">Победы {h2h.home_team}</span>
            <span className="text-white">{homeWinPercentage}%</span>
          </div>
          <div className="w-full bg-gray-700 rounded-full h-2">
            <div 
              className="bg-green-500 h-2 rounded-full transition-all duration-500"
              style={{ width: `${homeWinPercentage}%` }}
            ></div>
          </div>
        </div>

        <div>
          <div className="flex justify-between text-sm mb-1">
            <span className="text-gray-300">Ничьи</span>
            <span className="text-white">{drawPercentage}%</span>
          </div>
          <div className="w-full bg-gray-700 rounded-full h-2">
            <div 
              className="bg-yellow-500 h-2 rounded-full transition-all duration-500"
              style={{ width: `${drawPercentage}%` }}
            ></div>
          </div>
        </div>

        <div>
          <div className="flex justify-between text-sm mb-1">
            <span className="text-gray-300">Победы {h2h.away_team}</span>
            <span className="text-white">{awayWinPercentage}%</span>
          </div>
          <div className="w-full bg-gray-700 rounded-full h-2">
            <div 
              className="bg-blue-500 h-2 rounded-full transition-all duration-500"
              style={{ width: `${awayWinPercentage}%` }}
            ></div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default HeadToHead;
