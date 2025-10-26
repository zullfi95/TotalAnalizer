import React from 'react';
import StatsCard from './StatsCard';

// Определяем интерфейсы для новых данных
interface TeamInfo {
  id: number;
  name: string;
  country: string;
  league: string;
}

interface ApiStats {
  form: string;
  goals_for_average: any;
  goals_against_average: any;
  wins_home: number;
  wins_away: number;
  draws_home: number;
  draws_away: number;
  losses_home: number;
  losses_away: number;
  clean_sheet_home: number;
  clean_sheet_away: number;
}

interface Injury {
  player_name: string;
  reason: string;
  type: string;
}

interface RecentMatch {
  id: number;
  api_match_id: string;
  home_team_name: string;
  away_team_name: string;
  league: string;
  match_date: string;
  home_score?: number;
  away_score?: number;
  gpt_analysis?: {
    summary: string;
    predicted_outcome: string;
    confidence_score: number;
  };
}

interface TeamStatsData {
  team_info: TeamInfo;
  api_stats: ApiStats | null | { error: string };
  injuries: Injury[] | null | { error: string };
  recent_matches: RecentMatch[];
}

interface TeamStatsProps {
  stats: TeamStatsData;
}

const TeamStats: React.FC<TeamStatsProps> = ({ stats }) => {
  if (!stats || !stats.team_info) {
    return <div className="text-center text-gray-300 py-8">Загрузка данных о команде...</div>;
  }

  // Логируем для отладки
  console.log('TeamStats received:', stats);

  const { team_info, api_stats, injuries, recent_matches } = stats;
  const hasApiStats = api_stats && !('error' in api_stats);
  const hasInjuries = injuries && !('error' in injuries) && Array.isArray(injuries) && injuries.length > 0;

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Заголовок */}
      <div className="glass-container p-6 text-center">
        <h2 className="text-4xl font-bold text-white">{team_info.name}</h2>
        <p className="text-xl text-gray-300">{team_info.league} - {team_info.country}</p>
      </div>

             {/* Информация о команде из БД */}
       <div className="glass-container p-6">
         <h3 className="text-2xl font-semibold text-white mb-4">Информация о команде</h3>
         <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
           <StatsCard title="ID команды" value={team_info.id} icon="🆔" />
           <StatsCard title="Лига" value={team_info.league} icon="🏆" />
           <StatsCard title="Страна" value={team_info.country} icon="🌍" />
           <StatsCard title="Матчей в БД" value={recent_matches.length} icon="📊" />
         </div>
       </div>

       {/* Основная статистика и травмы */}
       <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
         <div className="lg:col-span-2 glass-container p-6">
           <h3 className="text-2xl font-semibold text-white mb-4">Ключевая статистика</h3>
           {hasApiStats ? (
             <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
               <StatsCard title="Форма" value={api_stats.form || 'N/A'} icon="📊" />
               <StatsCard title="Ср. голы (забито)" value={parseFloat(api_stats.goals_for_average?.total || 0).toFixed(2)} icon="⚽️" />
               <StatsCard title="Ср. голы (пропущено)" value={parseFloat(api_stats.goals_against_average?.total || 0).toFixed(2)} icon="🥅" />
               <StatsCard title="Победы (дома/гости)" value={`${api_stats.wins_home} / ${api_stats.wins_away}`} icon="🏆" />
               <StatsCard title="Ничьи (дома/гости)" value={`${api_stats.draws_home} / ${api_stats.draws_away}`} icon="🤝" />
               <StatsCard title="Поражения (дома/гости)" value={`${api_stats.losses_home} / ${api_stats.losses_away}`} icon="💔" />
             </div>
           ) : (
             <div className="space-y-4">
               <p className="text-yellow-400 font-semibold">⚠️ Статистика из внешнего API недоступна</p>
               <p className="text-gray-400 text-sm">
                 Возможные причины:
                 <ul className="list-disc ml-6 mt-2 space-y-1">
                   <li>Команда не имеет API ID в базе данных</li>
                   <li>Данные не синхронизированы с внешним API</li>
                   <li>Проблемы с подключением к API</li>
                 </ul>
               </p>
               <p className="text-gray-300 mt-4">
                 <strong>Решение:</strong> Используйте кнопку "Синхронизировать матчи" на главной странице, чтобы обновить данные команд из внешнего API.
               </p>
             </div>
           )}
         </div>
        
        <div className="glass-container p-6">
          <h3 className="text-2xl font-semibold text-white mb-4">Травмы</h3>
          {hasInjuries ? (
            <ul className="space-y-3 max-h-60 overflow-y-auto">
              {(injuries as Injury[]).map((injury, index) => (
                <li key={index} className="text-gray-300">
                  <strong>{injury.player_name}</strong> - {injury.reason}
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-gray-400">Нет информации о травмированных игроках.</p>
          )}
        </div>
      </div>

      {/* Последние матчи */}
      <div className="glass-container p-6">
        <h3 className="text-2xl font-semibold text-white mb-4">Последние матчи и анализы</h3>
        <div className="space-y-4">
          {recent_matches && recent_matches.length > 0 ? (
            recent_matches.map(match => {
              // Определяем результат матча
              const isFinished = match.home_score !== null && match.away_score !== null;
              const homeWon = isFinished && match.home_score! > match.away_score!;
              const draw = isFinished && match.home_score === match.away_score;
              const awayWon = isFinished && match.home_score! < match.away_score!;
              
              // Проверяем, было ли предсказание правильным
              let predictionCorrect = null;
              if (isFinished && match.gpt_analysis) {
                const predicted = match.gpt_analysis.predicted_outcome.toLowerCase();
                if (homeWon && (predicted.includes('home') || predicted.includes('победа хозяев') || predicted.includes('home win'))) {
                  predictionCorrect = true;
                } else if (draw && (predicted.includes('draw') || predicted.includes('ничья') || predicted.includes('tie'))) {
                  predictionCorrect = true;
                } else if (awayWon && (predicted.includes('away') || predicted.includes('победа гостей') || predicted.includes('away win'))) {
                  predictionCorrect = true;
                } else if (isFinished) {
                  predictionCorrect = false;
                }
              }
              
              return (
                <div key={match.id} className="bg-white/5 p-4 rounded-lg border-l-4 border-blue-500">
                  <div className="flex justify-between items-center">
                    <div className="flex-1">
                      <p className="text-sm text-gray-400">{new Date(match.match_date).toLocaleDateString()}</p>
                      <div className="flex items-center gap-3 mt-1">
                        <p className="text-lg font-bold text-white">{match.home_team_name}</p>
                        {isFinished ? (
                          <span className="text-2xl font-bold text-blue-400">
                            {match.home_score} - {match.away_score}
                          </span>
                        ) : (
                          <span className="text-lg text-gray-500">vs</span>
                        )}
                        <p className="text-lg font-bold text-white">{match.away_team_name}</p>
                      </div>
                      
                      {/* Результат матча */}
                      {isFinished && (
                        <div className="mt-2 flex gap-2">
                          {homeWon && <span className="px-2 py-1 bg-green-600 text-white text-xs rounded">🏆 Победа хозяев</span>}
                          {draw && <span className="px-2 py-1 bg-yellow-600 text-white text-xs rounded">🤝 Ничья</span>}
                          {awayWon && <span className="px-2 py-1 bg-green-600 text-white text-xs rounded">🏆 Победа гостей</span>}
                        </div>
                      )}
                    </div>
                    
                    {/* Предсказание */}
                    <div className="text-right ml-4">
                      {match.gpt_analysis ? (
                        <div className="space-y-1">
                          <p className="text-sm font-semibold text-green-400">{match.gpt_analysis.predicted_outcome}</p>
                          <p className="text-xs text-gray-300">Уверенность: {match.gpt_analysis.confidence_score}%</p>
                          {predictionCorrect !== null && (
                            <div className="mt-2">
                              {predictionCorrect ? (
                                <span className="px-2 py-1 bg-green-600 text-white text-xs rounded">✅ Правильно</span>
                              ) : (
                                <span className="px-2 py-1 bg-red-600 text-white text-xs rounded">❌ Неправильно</span>
                              )}
                            </div>
                          )}
                        </div>
                      ) : (
                        <p className="text-sm text-gray-500">Нет анализа</p>
                      )}
                    </div>
                  </div>
                  
                  {match.gpt_analysis && (
                    <p className="text-sm text-gray-400 mt-3 border-t border-white/10 pt-3">
                      <strong>Вывод:</strong> {match.gpt_analysis.summary}
                    </p>
                  )}
                </div>
              );
            })
          ) : (
            <p className="text-gray-400">Нет информации о последних матчах.</p>
          )}
        </div>
      </div>
    </div>
  );
};

export default TeamStats;
