import React, { useState, useEffect, useCallback, memo } from 'react';
import axios from 'axios';
import MatchCard from './components/MatchCard';
import MatchesTable from './components/MatchesTable';
import TeamStats from './components/TeamStats';
import HeadToHead from './components/HeadToHead';
import ApiStatus from './components/ApiStatus';
import Sidebar from './components/Sidebar';
import Chat from './components/Chat';
import OverallStats from './components/OverallStats';
import './App.css';

interface Match {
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
}

function App() {
  const [matches, setMatches] = useState<Match[]>([]);
  const [loading, setLoading] = useState(false);
  const [selectedMatch, setSelectedMatch] = useState<Match | null>(null);
  const [headToHead, setHeadToHead] = useState<any>(null);
  const [leagues, setLeagues] = useState<any[]>([]);
  const [selectedLeague, setSelectedLeague] = useState<string>('');
  const [activeTab, setActiveTab] = useState<'matches' | 'stats' | 'h2h' | 'teams' | 'chat'>('matches');
  const [viewMode, setViewMode] = useState<'cards' | 'table'>('table');
  const [searchTeam, setSearchTeam] = useState('');
  const [selectedTeamId, setSelectedTeamId] = useState<number | null>(null);
  const [selectedTeam, setSelectedTeam] = useState<any>(null);
  const [allTeams, setAllTeams] = useState<any[]>([]);
  const [h2hHomeTeam, setH2hHomeTeam] = useState('');
  const [h2hAwayTeam, setH2hAwayTeam] = useState('');
  const [overallStats, setOverallStats] = useState<any>(null);
  const [currentTime, setCurrentTime] = useState(new Date());


  // Обновление времени каждую секунду
  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(new Date());
    }, 1000);

    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    if (selectedTeamId) {
      fetchTeamDetails(selectedTeamId);
    }
  }, [selectedTeamId]);

  const fetchUpcomingMatches = useCallback(async () => {
    setLoading(true);
    try {
      const response = await axios.get('http://127.0.0.1:8000/api/matches/upcoming', {
        params: {
          days_ahead: 7,
          league: selectedLeague || undefined
        }
      });
      setMatches(response.data);
    } catch (error) {
      console.error('Ошибка загрузки матчей:', error);
    } finally {
      setLoading(false);
    }
  }, [selectedLeague]);

  const fetchLeagues = useCallback(async () => {
    try {
      const response = await axios.get('http://127.0.0.1:8000/api/matches/leagues');
      setLeagues(response.data.leagues);
    } catch (error) {
      console.error('Ошибка загрузки лиг:', error);
    }
  }, []);



  const fetchHeadToHead = async (homeTeam: string, awayTeam: string) => {
    try {
      const response = await axios.get('http://127.0.0.1:8000/api/matches/head-to-head', {
        params: { home_team: homeTeam, away_team: awayTeam }
      });
      setHeadToHead(response.data);
    } catch (error) {
      console.error('Ошибка загрузки H2H:', error);
    }
  };

  const fetchTeamDetails = async (teamId: number) => {
    try {
      const response = await axios.get(`http://127.0.0.1:8000/api/stats/teams/${teamId}`);
      setSelectedTeam(response.data);
    } catch (error) {
      console.error('Ошибка загрузки статистики команды:', error);
    }
  };

  const fetchOverallStats = useCallback(async () => {
    try {
      const response = await axios.get('http://127.0.0.1:8000/api/stats/overall');
      setOverallStats(response.data);
    } catch (error) {
      console.error('Ошибка загрузки общей статистики:', error);
    }
  }, []);

  const fetchAllTeams = useCallback(async () => {
    try {
      const response = await axios.get('http://127.0.0.1:8000/api/teams/');
      setAllTeams(response.data);
    } catch (error) {
      console.error('Ошибка загрузки команд:', error);
    }
  }, []);

  // Загрузка данных при монтировании
  useEffect(() => {
    fetchUpcomingMatches();
    fetchLeagues();
    fetchOverallStats();
    fetchAllTeams();
  }, [fetchUpcomingMatches, fetchLeagues, fetchOverallStats, fetchAllTeams]);

  const runPredictions = async () => {
    setLoading(true);
    try {
      const response = await axios.post('http://127.0.0.1:8000/api/predictions/predict', {
        days_ahead: 7
      });
      console.log('Прогнозы созданы:', response.data);
      await fetchUpcomingMatches(); // Обновляем список матчей
    } catch (error) {
      console.error('Ошибка создания прогнозов:', error);
    } finally {
      setLoading(false);
    }
  };

  const runSinglePrediction = async (match: Match) => {
    try {
      const response = await axios.post('http://127.0.0.1:8000/api/predictions/predict-single', {
        api_match_id: String(match.id), // Используем id матча как api_match_id
        home_team_name: match.home_team_name,
        away_team_name: match.away_team_name,
        league: match.league
      });
      console.log('Прогноз для матча создан:', response.data);
      
      // Обновляем список матчей
      await fetchUpcomingMatches();
      
      // Проверяем, обновились ли данные
      console.log('После обновления - матчи с прогнозами:', matches.filter(m => m.prediction).length);
    } catch (error) {
      console.error('Ошибка создания прогноза для матча:', error);
    }
  };

  const syncMatches = async () => {
    setLoading(true);
    try {
      const response = await axios.post('http://127.0.0.1:8000/api/matches/sync', {
        days_ahead: 7
      });
      console.log('Синхронизация завершена:', response.data);
      await fetchUpcomingMatches();
    } catch (error) {
      console.error('Ошибка синхронизации:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleMatchSelect = (match: Match) => {
    setSelectedMatch(match);
    // Автоматически загружаем H2H для выбранного матча
    if (match.home_team_name && match.away_team_name) {
      fetchHeadToHead(match.home_team_name, match.away_team_name);
    }
  };

  return (
    <div className="min-h-screen flex" style={{
      background: 'linear-gradient(135deg, #0a0a0a 0%, #1a0a2e 25%, #16213e 50%, #0f3460 75%, #0a0a0a 100%)'
    }}>
      {/* Сайдбар */}
      <Sidebar activeTab={activeTab} onTabChange={(tab) => setActiveTab(tab as 'matches' | 'stats' | 'h2h' | 'teams')} />
      
      {/* Основной контент */}
      <div className="flex-1 ml-64">
        <div className="container mx-auto px-6 py-8" style={{ maxWidth: '90%', margin: '0 auto', padding: '2rem 1.5rem' }}>
        <header className="mb-8">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-4xl font-bold text-white mb-2">
                ⚽ Football Prediction System
              </h1>
              <p className="text-lg text-blue-200">
                AI-Powered Champions League Predictions
              </p>
            </div>
            
                   <div className="text-right">
                     <div className="text-sm text-white font-medium">
                       🕐 {currentTime.toLocaleString('ru-RU', {
                         weekday: 'long',
                         day: 'numeric',
                         month: 'long',
                         hour: '2-digit',
                         minute: '2-digit',
                         second: '2-digit'
                       })}
                     </div>
                     <div className="mt-2">
                       <ApiStatus onStatusChange={() => {}} />
                     </div>
                   </div>
          </div>
        </header>

        {/* Контент в зависимости от активной вкладки */}
        {activeTab === 'matches' && (
          <div className="space-y-8">
            {/* Фильтры и управление */}
            <div className="glass-container p-6">
              <div className="flex flex-wrap gap-4 items-center justify-between">
                <div className="flex gap-4">
                  <select
                    value={selectedLeague}
                    onChange={(e) => setSelectedLeague(e.target.value)}
                    className="px-4 py-2 rounded-lg bg-white/10 text-white border border-white/20 focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="">Все лиги</option>
                    {leagues.map((league) => (
                      <option key={league.id} value={league.name}>
                        {league.name}
                      </option>
                    ))}
                  </select>
                  
                  <button
                    onClick={fetchUpcomingMatches}
                    disabled={loading}
                    className="glass-button px-6 py-2 rounded-lg disabled:opacity-50"
                  >
                    {loading ? 'Загрузка...' : 'Обновить'}
                  </button>
                  
                  <button
                    onClick={syncMatches}
                    disabled={loading}
                    className="glass-button sync-button px-6 py-2 rounded-lg disabled:opacity-50"
                    style={{
                      borderColor: 'rgba(0, 255, 136, 0.3)',
                      color: '#ffffff',
                      background: 'rgba(0, 255, 136, 0.2)'
                    }}
                  >
                    Синхронизировать
                  </button>
                  
                  <button
                    onClick={runPredictions}
                    disabled={loading}
                    className="glass-button predict-button px-6 py-2 rounded-lg disabled:opacity-50"
                    style={{
                      borderColor: 'rgba(255, 107, 107, 0.3)',
                      color: '#ffffff',
                      background: 'rgba(255, 107, 107, 0.2)'
                    }}
                  >
                    {loading ? 'Создание прогнозов...' : 'Создать прогнозы'}
                  </button>
                </div>
                
                <div className="flex gap-4 items-center">
                  <div className="text-sm text-gray-300">
                    Найдено матчей: <span className="text-blue-400 font-bold">{matches.length}</span>
                  </div>
                  
                  <div className="flex gap-2">
                    <button
                      onClick={() => setViewMode('table')}
                      className={`px-4 py-2 rounded-lg font-medium transition-all ${
                        viewMode === 'table' 
                          ? 'bg-blue-600 text-white' 
                          : 'bg-white/10 text-blue-200 hover:bg-white/20'
                      }`}
                    >
                      Таблица
                    </button>
                    <button
                      onClick={() => setViewMode('cards')}
                      className={`px-4 py-2 rounded-lg font-medium transition-all ${
                        viewMode === 'cards' 
                          ? 'bg-blue-600 text-white' 
                          : 'bg-white/10 text-blue-200 hover:bg-white/20'
                      }`}
                    >
                      Карточки
                    </button>
                  </div>
                </div>
              </div>
            </div>

            {/* Список матчей */}
            {loading ? (
              <div className="text-center py-12">
                <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-white"></div>
                <p className="text-white mt-4">Загрузка матчей...</p>
              </div>
            ) : matches.length > 0 ? (
              viewMode === 'table' ? (
                <MatchesTable 
                  matches={matches} 
                  onMatchSelect={handleMatchSelect}
                  onRunPrediction={runSinglePrediction}
                />
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {matches.map((match) => (
                    <MatchCard
                      key={match.id}
                      match={match}
                      onSelect={handleMatchSelect}
                    />
                  ))}
                </div>
              )
            ) : (
              <div className="text-center py-12">
                <p className="text-white text-lg">Матчи не найдены</p>
                <p className="text-gray-300 mt-2">Попробуйте синхронизировать данные</p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'stats' && overallStats && (
          <OverallStats stats={overallStats} />
        )}

        {activeTab === 'teams' && (
          <div className="space-y-8">
            <div className="glass-container p-6">
              <h2 className="text-3xl font-bold text-center mb-6 text-white">⚽ Выбор команды</h2>
              <div className="flex gap-4">
                <select
                  value={searchTeam}
                  onChange={(e) => {
                    setSearchTeam(e.target.value);
                    if (e.target.value) {
                      const team = allTeams.find(t => t.name === e.target.value);
                      if (team) {
                        setSelectedTeamId(team.id);
                      }
                    }
                  }}
                  className="flex-1 px-4 py-2 rounded-lg bg-white text-gray-800 border border-gray-300 focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="">Выберите команду...</option>
                  {allTeams.map((team) => (
                    <option key={team.id} value={team.name}>
                      {team.name} ({team.league})
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {selectedTeam && (
              <TeamStats stats={selectedTeam} />
            )}
          </div>
        )}

        {activeTab === 'h2h' && (
          <div className="space-y-8">
            <div className="glass-container p-6">
              <h2 className="text-3xl font-bold text-center mb-6 text-white">⚔️ Head-to-Head</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <input
                  type="text"
                  value={h2hHomeTeam}
                  onChange={(e) => setH2hHomeTeam(e.target.value)}
                  placeholder="Домашняя команда..."
                  className="px-4 py-2 rounded-lg bg-white/10 text-white border border-white/20 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
                <input
                  type="text"
                  value={h2hAwayTeam}
                  onChange={(e) => setH2hAwayTeam(e.target.value)}
                  placeholder="Гостевая команда..."
                  className="px-4 py-2 rounded-lg bg-white/10 text-white border border-white/20 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <button
                onClick={() => h2hHomeTeam && h2hAwayTeam && fetchHeadToHead(h2hHomeTeam, h2hAwayTeam)}
                disabled={!h2hHomeTeam || !h2hAwayTeam}
                className="mt-4 px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
              >
                Получить H2H
              </button>
            </div>

            {headToHead && (
              <HeadToHead h2h={headToHead} />
            )}
          </div>
        )}

        {activeTab === 'chat' && (
          <div className="space-y-8">
            <div className="h-[calc(100vh-250px)]">
              <Chat matchId={selectedMatch?.id} />
            </div>
          </div>
        )}

        {/* Выбранный матч */}
        {selectedMatch && (
          <div className="mt-8 glass-container p-6">
            <h3 className="text-3xl font-bold text-center mb-6 text-white">
              ⚽ Выбранный матч: {selectedMatch.home_team_name} vs {selectedMatch.away_team_name}
            </h3>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div>
                <h4 className="text-lg font-semibold text-white mb-2">Информация о матче</h4>
                <div className="space-y-2 text-gray-300">
                  <p><strong>Лига:</strong> {selectedMatch.league}</p>
                  <p><strong>Дата:</strong> {new Date(selectedMatch.match_date).toLocaleString('ru-RU')}</p>
                  {selectedMatch.venue && <p><strong>Стадион:</strong> {selectedMatch.venue}</p>}
                  <p><strong>Статус:</strong> {selectedMatch.status}</p>
                </div>
              </div>
              
              {selectedMatch.prediction && (
                <div>
                  <h4 className="text-lg font-semibold text-white mb-2">Прогноз</h4>
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-gray-300">Победа хозяев:</span>
                      <span className="text-white font-medium">
                        {(selectedMatch.prediction.home_win_prob * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-300">Ничья:</span>
                      <span className="text-white font-medium">
                        {(selectedMatch.prediction.draw_prob * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-300">Победа гостей:</span>
                      <span className="text-white font-medium">
                        {(selectedMatch.prediction.away_win_prob * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-300">Прогноз:</span>
                      <span className="text-white font-bold">
                        {selectedMatch.prediction.predicted_outcome}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-300">Уверенность:</span>
                      <span className="text-white font-medium">
                        {(selectedMatch.prediction.confidence * 100).toFixed(1)}%
                      </span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
               </div>
             </div>
           </div>
         );
       }

       export default memo(App);
