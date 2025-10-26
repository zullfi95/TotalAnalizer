import React, { useState, useEffect } from 'react';
import axios from 'axios';
import MatchCard from './components/MatchCard';
import TeamStats from './components/TeamStats';
import HeadToHead from './components/HeadToHead';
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

interface Team {
  id: number;
  name: string;
  league: string;
  country: string;
}

function App() {
  const [matches, setMatches] = useState<Match[]>([]);
  const [loading, setLoading] = useState(false);
  const [selectedMatch, setSelectedMatch] = useState<Match | null>(null);
  const [teamStats, setTeamStats] = useState<any>(null);
  const [headToHead, setHeadToHead] = useState<any>(null);
  const [leagues, setLeagues] = useState<any[]>([]);
  const [selectedLeague, setSelectedLeague] = useState<string>('');
  const [activeTab, setActiveTab] = useState<'matches' | 'stats' | 'h2h'>('matches');
  const [searchTeam, setSearchTeam] = useState('');
  const [h2hHomeTeam, setH2hHomeTeam] = useState('');
  const [h2hAwayTeam, setH2hAwayTeam] = useState('');

  // Загрузка данных при монтировании
  useEffect(() => {
    fetchUpcomingMatches();
    fetchLeagues();
  }, []);

  const fetchUpcomingMatches = async () => {
    setLoading(true);
    try {
      const response = await axios.get('http://127.0.0.1:8000/matches/upcoming', {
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
  };

  const fetchLeagues = async () => {
    try {
      const response = await axios.get('http://127.0.0.1:8000/matches/leagues');
      setLeagues(response.data.leagues);
    } catch (error) {
      console.error('Ошибка загрузки лиг:', error);
    }
  };

  const fetchTeamStats = async (teamName: string) => {
    try {
      const response = await axios.get(`http://127.0.0.1:8000/matches/team/${teamName}/stats`);
      setTeamStats(response.data);
    } catch (error) {
      console.error('Ошибка загрузки статистики команды:', error);
    }
  };

  const fetchHeadToHead = async (homeTeam: string, awayTeam: string) => {
    try {
      const response = await axios.get('http://127.0.0.1:8000/matches/head-to-head', {
        params: { home_team: homeTeam, away_team: awayTeam }
      });
      setHeadToHead(response.data);
    } catch (error) {
      console.error('Ошибка загрузки H2H:', error);
    }
  };

  const syncMatches = async () => {
    setLoading(true);
    try {
      const response = await axios.post('http://127.0.0.1:8000/matches/sync', {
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
    <div className="min-h-screen bg-gradient-to-br from-blue-900 via-purple-900 to-indigo-900">
      <div className="container mx-auto px-4 py-8">
        <header className="text-center mb-12">
          <h1 className="text-5xl font-bold text-white mb-4">
            ⚽ Football Prediction System
          </h1>
          <p className="text-xl text-blue-200">
            AI-Powered Champions League Predictions
          </p>
          
          {/* Навигация */}
          <div className="flex justify-center space-x-4 mt-6">
            <button
              onClick={() => setActiveTab('matches')}
              className={`px-6 py-3 rounded-lg font-medium transition-all ${
                activeTab === 'matches' 
                  ? 'bg-blue-600 text-white' 
                  : 'bg-white/10 text-blue-200 hover:bg-white/20'
              }`}
            >
              Матчи
            </button>
            <button
              onClick={() => setActiveTab('stats')}
              className={`px-6 py-3 rounded-lg font-medium transition-all ${
                activeTab === 'stats' 
                  ? 'bg-blue-600 text-white' 
                  : 'bg-white/10 text-blue-200 hover:bg-white/20'
              }`}
            >
              Статистика
            </button>
            <button
              onClick={() => setActiveTab('h2h')}
              className={`px-6 py-3 rounded-lg font-medium transition-all ${
                activeTab === 'h2h' 
                  ? 'bg-blue-600 text-white' 
                  : 'bg-white/10 text-blue-200 hover:bg-white/20'
              }`}
            >
              H2H
            </button>
          </div>
        </header>

        {/* Контент в зависимости от активной вкладки */}
        {activeTab === 'matches' && (
          <div className="space-y-8">
            {/* Фильтры и управление */}
            <div className="bg-white/10 backdrop-blur-sm rounded-xl p-6 border border-white/20">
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
                    className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
                  >
                    {loading ? 'Загрузка...' : 'Обновить'}
                  </button>
                  
                  <button
                    onClick={syncMatches}
                    disabled={loading}
                    className="px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 transition-colors"
                  >
                    Синхронизировать
                  </button>
                </div>
                
                <div className="text-sm text-gray-300">
                  Найдено матчей: {matches.length}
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
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {matches.map((match) => (
                  <MatchCard
                    key={match.id}
                    match={match}
                    onSelect={handleMatchSelect}
                  />
                ))}
              </div>
            ) : (
              <div className="text-center py-12">
                <p className="text-white text-lg">Матчи не найдены</p>
                <p className="text-gray-300 mt-2">Попробуйте синхронизировать данные</p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'stats' && (
          <div className="space-y-8">
            <div className="bg-white/10 backdrop-blur-sm rounded-xl p-6 border border-white/20">
              <h2 className="text-2xl font-bold text-white mb-4">Статистика команды</h2>
              <div className="flex gap-4">
                <input
                  type="text"
                  value={searchTeam}
                  onChange={(e) => setSearchTeam(e.target.value)}
                  placeholder="Введите название команды..."
                  className="flex-1 px-4 py-2 rounded-lg bg-white/10 text-white border border-white/20 focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
                <button
                  onClick={() => searchTeam && fetchTeamStats(searchTeam)}
                  disabled={!searchTeam}
                  className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
                >
                  Поиск
                </button>
              </div>
            </div>

            {teamStats && (
              <TeamStats stats={teamStats} />
            )}
          </div>
        )}

        {activeTab === 'h2h' && (
          <div className="space-y-8">
            <div className="bg-white/10 backdrop-blur-sm rounded-xl p-6 border border-white/20">
              <h2 className="text-2xl font-bold text-white mb-4">Head-to-Head</h2>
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

        {/* Выбранный матч */}
        {selectedMatch && (
          <div className="mt-8 bg-white/10 backdrop-blur-sm rounded-xl p-6 border border-white/20">
            <h3 className="text-2xl font-bold text-white mb-4">
              Выбранный матч: {selectedMatch.home_team_name} vs {selectedMatch.away_team_name}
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
  );
}

export default App;
