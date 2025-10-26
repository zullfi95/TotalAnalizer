import React from 'react';
import StatsCard from './StatsCard';
import StatsChart from './StatsChart';

interface OverallStatsProps {
  stats: {
    overall_stats: {
      total_matches: number;
      upcoming_matches: number;
      predictions_made: number;
      total_teams: number;
      leagues_count: number;
    };
    predictions_stats: {
      accuracy_percentage: number;
      correct_predictions: number;
      total_predictions: number;
      accuracy_trend: number;
      monthly_accuracy: {
        month: string;
        accuracy: number;
      }[];
    };
  } | null;
}

const OverallStats: React.FC<OverallStatsProps> = ({ stats }) => {
  // Проверяем, что данные загружены
  if (!stats) {
    return (
      <div className="space-y-8 animate-fadeIn">
        <div className="relative overflow-hidden rounded-2xl bg-gradient-to-r from-blue-600 via-purple-600 to-cyan-500 p-8">
          <div className="absolute inset-0 bg-gradient-to-r from-white/[0.05] to-transparent"></div>
          <div className="relative">
            <h2 className="text-3xl font-bold text-white mb-2">Общая статистика системы</h2>
            <p className="text-blue-100">Загрузка данных...</p>
          </div>
        </div>
        <div className="text-center text-gray-300 py-8">
          <div className="text-4xl mb-4">📊</div>
          <div className="text-lg">Загрузка статистики...</div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Header */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-r from-blue-600 via-purple-600 to-cyan-500 p-8">
        <div className="absolute inset-0 bg-gradient-to-r from-white/[0.05] to-transparent"></div>
        <div className="relative">
          <h2 className="text-3xl font-bold text-white mb-2">Общая статистика системы</h2>
          <p className="text-blue-100">Анализ работы AI-предсказаний</p>
        </div>
        <div className="absolute -right-8 -bottom-8 w-32 h-32 bg-white/10 rounded-full blur-2xl"></div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatsCard
          title="Всего матчей"
          value={stats.overall_stats.total_matches}
          icon="⚽"
          color="blue"
        />
        <StatsCard
          title="Предстоящие матчи"
          value={stats.overall_stats.upcoming_matches}
          icon="📅"
          color="purple"
        />
        <StatsCard
          title="Прогнозов сделано"
          value={stats.overall_stats.predictions_made}
          icon="🎯"
          color="green"
        />
        <StatsCard
          title="Команд в системе"
          value={stats.overall_stats.total_teams}
          icon="👥"
          color="orange"
        />
      </div>

      {/* Accuracy Stats */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <StatsChart
            title="Точность прогнозов по месяцам"
            data={(stats.predictions_stats.monthly_accuracy || []).map(item => ({
              label: item.month,
              value: item.accuracy
            }))}
            type="line"
            height={300}
          />
        </div>

        <div className="space-y-6">
          <StatsCard
            title="Общая точность"
            value={`${stats.predictions_stats.accuracy_percentage}%`}
            subtitle={`${stats.predictions_stats.correct_predictions} из ${stats.predictions_stats.total_predictions} прогнозов`}
            trend={{
              value: stats.predictions_stats.accuracy_trend,
              label: 'с прошлого месяца'
            }}
            color="green"
            size="large"
          />

          <div className="bg-white/5 backdrop-blur-xl rounded-2xl border border-white/10 p-6">
            <h3 className="text-lg font-semibold text-white mb-4">Распределение лиг</h3>
            <div className="space-y-4">
              {Array.from({ length: stats.overall_stats.leagues_count }).map((_, i) => (
                <div key={i} className="flex items-center gap-4">
                  <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500/20 to-purple-500/20 flex items-center justify-center">
                    🏆
                  </div>
                  <div className="flex-1">
                    <div className="text-sm font-medium text-white">Лига {i + 1}</div>
                    <div className="text-xs text-gray-400">{Math.floor(Math.random() * 20 + 10)} команд</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default OverallStats;
