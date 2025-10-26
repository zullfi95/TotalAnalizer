import React, { useState, useEffect, useMemo, memo } from 'react';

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
  xgboost_prediction?: {
    home_win_prob: number;
    draw_prob: number;
    away_win_prob: number;
    predicted_outcome: string;
    confidence: number;
  };
  gpt_analysis?: {
    predicted_outcome: string;
    confidence_score: number;
    summary: string;
    suggested_score: string;
  };
}

interface MatchesTableProps {
  matches: Match[];
  onMatchSelect: (match: Match) => void;
  onRunPrediction?: (match: Match) => void;
}

const MatchesTable: React.FC<MatchesTableProps> = ({ matches, onMatchSelect, onRunPrediction }) => {
  const [page, setPage] = useState(1);
  const pageSize = 15;

  const [filters, setFilters] = useState({
    league: '',
    team: '',
    date: '',
  });

  // Отладочная информация (только при изменении)
  useEffect(() => {
    console.log('MatchesTable - получены матчи:', matches.length);
    console.log('MatchesTable - матчи с GPT анализом:', matches.filter(m => m.gpt_analysis).length);
  }, [matches.length, matches.filter(m => m.gpt_analysis).length]);

  const filteredMatches = useMemo(() => {
    return matches.filter(match => {
      const leagueMatch = filters.league ? match.league === filters.league : true;
      const teamMatch = filters.team 
        ? match.home_team_name.toLowerCase().includes(filters.team.toLowerCase()) || 
          match.away_team_name.toLowerCase().includes(filters.team.toLowerCase()) 
        : true;
      const dateMatch = filters.date ? new Date(match.match_date).toISOString().split('T')[0] === filters.date : true;
      return leagueMatch && teamMatch && dateMatch;
    });
  }, [matches, filters]);

  const totalPages = Math.max(1, Math.ceil(filteredMatches.length / pageSize));

  useEffect(() => {
    if (page > totalPages) {
      setPage(totalPages);
    }
  }, [filteredMatches.length, totalPages, page]);
  
  const paginatedMatches = useMemo(() => {
    const start = (page - 1) * pageSize;
    return filteredMatches.slice(start, start + pageSize);
  }, [filteredMatches, page, pageSize]);

  const uniqueLeagues = useMemo(() => {
    const leagues = new Set(matches.map(match => match.league));
    return ['', ...Array.from(leagues)]; // Добавляем пустой вариант для сброса фильтра
  }, [matches]);

  const handleFilterChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target;
    setFilters(prev => ({ ...prev, [name]: value }));
    setPage(1); // Сбрасываем на первую страницу при изменении фильтра
  };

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

  const getStatusText = (status: string) => {
    switch (status) {
      case 'scheduled': return 'Запланирован';
      case 'live': return 'В прямом эфире';
      case 'finished': return 'Завершен';
      default: return status;
    }
  };

  const getPredictionText = (outcome: string) => {
    switch (outcome) {
      case 'Home Win': return 'П1';
      case 'Draw': return 'X';
      case 'Away Win': return 'П2';
      default: return outcome;
    }
  };

  return (
    <div className="p-6">
      <h2 className="text-3xl font-bold text-center mb-6 text-white">
        ⚽ Найденные матчи
      </h2>
      
      {matches.length > 0 ? (
        <div className="matches-table-container">
          <table className="matches-table">
            <thead>
              <tr>
                <th>
                  <input
                    type="date"
                    name="date"
                    value={filters.date}
                    onChange={handleFilterChange}
                    className="matches-table-filter-input"
                  />
                </th>
                <th>
                  <select
                    name="league"
                    value={filters.league}
                    onChange={handleFilterChange}
                    className="matches-table-filter-input"
                  >
                    {uniqueLeagues.map(league => (
                      <option key={league} value={league}>
                        {league || 'Все лиги'}
                      </option>
                    ))}
                  </select>
                </th>
                <th>
                  <input
                    type="text"
                    name="team"
                    placeholder="Фильтр по команде"
                    value={filters.team}
                    onChange={handleFilterChange}
                    className="matches-table-filter-input"
                  />
                </th>
                <th>Статус</th>
                <th>Счет</th>
                <th>Прогноз</th>
                <th>Вероятности</th>
                <th>Уверенность</th>
                <th>Действия</th>
              </tr>
            </thead>
            <tbody>
              {paginatedMatches.map((match, index) => (
                <tr key={match.id}>
                  <td className="matches-table-cell-content">{formatDate(match.match_date)}</td>
                  <td className="matches-table-cell-content">
                    {match.league}
                  </td>
                  <td>
                    <div>
                      <div className="matches-table-team-names">{match.home_team_name}</div>
                      <div className="matches-table-team-vs">vs</div>
                      <div className="matches-table-team-names">{match.away_team_name}</div>
                    </div>
                  </td>
                  <td>
                    <span className="matches-table-status-badge">
                      {getStatusText(match.status)}
                    </span>
                  </td>
                  <td>
                    {match.home_score !== null && match.away_score !== null ? (
                      <div className="matches-table-score">
                        {match.home_score} - {match.away_score}
                      </div>
                    ) : (
                      <span className="matches-table-cell-content">-</span>
                    )}
                  </td>
                  <td>
                    {match.gpt_analysis || match.xgboost_prediction ? (
                      <span className="matches-table-prediction-badge">
                        {getPredictionText(match.gpt_analysis?.predicted_outcome || match.xgboost_prediction?.predicted_outcome || 'Неизвестно')}
                      </span>
                    ) : (
                      <span className="matches-table-cell-content">-</span>
                    )}
                  </td>
                  <td>
                    {match.xgboost_prediction ? (
                      <div className="matches-table-probabilities">
                        <div className="matches-table-probability-item">П1: {(match.xgboost_prediction.home_win_prob * 100).toFixed(1)}%</div>
                        <div className="matches-table-probability-item">X: {(match.xgboost_prediction.draw_prob * 100).toFixed(1)}%</div>
                        <div className="matches-table-probability-item">П2: {(match.xgboost_prediction.away_win_prob * 100).toFixed(1)}%</div>
                      </div>
                    ) : (
                      <span className="matches-table-cell-content">-</span>
                    )}
                  </td>
                  <td>
                    {match.gpt_analysis || match.xgboost_prediction ? (
                      <div className="matches-table-confidence">
                        <div className="matches-table-confidence-value">
                          {( (match.gpt_analysis?.confidence_score || (match.xgboost_prediction?.confidence || 0) * 100) ).toFixed(1)}%
                        </div>
                        <div className="matches-table-confidence-bar">
                          <div 
                            className="matches-table-confidence-fill"
                            style={{ width: `${(match.gpt_analysis?.confidence_score || (match.xgboost_prediction?.confidence || 0) * 100)}%` }}
                          ></div>
                        </div>
                      </div>
                    ) : (
                      <span className="matches-table-cell-content">-</span>
                    )}
                  </td>
                  <td>
                    <div className="matches-table-actions">
                      <button
                        onClick={() => onMatchSelect(match)}
                        className="matches-table-button"
                      >
                        Подробнее
                      </button>
                      {onRunPrediction && (
                        <button
                          onClick={() => onRunPrediction(match)}
                          className="matches-table-button"
                        >
                          Прогноз
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {/* Пагинация */}
          <div className="matches-table-pagination">
            <div className="matches-table-pagination-info">
              Страница {page} из {totalPages} · Всего {filteredMatches.length}
            </div>
            <div className="matches-table-pagination-controls">
              <button
                onClick={() => setPage(p => Math.max(1, p - 1))}
                disabled={page === 1}
                className="matches-table-pagination-button"
              >
                Назад
              </button>
              <button
                onClick={() => setPage(p => Math.min(totalPages, p + 1))}
                disabled={page === totalPages}
                className="matches-table-pagination-button"
              >
                Вперед
              </button>
            </div>
          </div>
        </div>
      ) : (
        <div className="matches-table-empty">
          <div className="matches-table-empty-icon">⚽</div>
          <h3 className="matches-table-empty-title">Матчи не найдены</h3>
          <p className="matches-table-empty-text">Попробуйте синхронизировать данные или изменить фильтры</p>
        </div>
      )}
    </div>
  );
};

export default memo(MatchesTable);
