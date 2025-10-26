import React from 'react';

interface ChartData {
  label: string;
  value: number;
  color?: string;
}

interface StatsChartProps {
  title: string;
  data: ChartData[];
  type?: 'bar' | 'line';
  height?: number;
}

const StatsChart: React.FC<StatsChartProps> = ({
  title,
  data,
  type = 'bar',
  height = 200
}) => {
  // Проверяем, что данные загружены и не пустые
  if (!data || data.length === 0) {
    return (
      <div className="bg-white/5 backdrop-blur-xl rounded-2xl border border-white/10 p-6">
        <h3 className="text-lg font-semibold text-white mb-6">{title}</h3>
        <div className="flex items-center justify-center h-48 text-gray-400">
          <div className="text-center">
            <div className="text-4xl mb-2">📊</div>
            <div>Нет данных для отображения</div>
          </div>
        </div>
      </div>
    );
  }

  // Фильтруем валидные данные
  const validData = data.filter(d => d && typeof d.value === 'number');
  
  if (validData.length === 0) {
    return (
      <div className="bg-white/5 backdrop-blur-xl rounded-2xl border border-white/10 p-6">
        <h3 className="text-lg font-semibold text-white mb-6">{title}</h3>
        <div className="flex items-center justify-center h-48 text-gray-400">
          <div className="text-center">
            <div className="text-4xl mb-2">📊</div>
            <div>Нет валидных данных для отображения</div>
          </div>
        </div>
      </div>
    );
  }

  const maxValue = Math.max(...validData.map(d => d.value));

  return (
    <div className="bg-white/5 backdrop-blur-xl rounded-2xl border border-white/10 p-6">
      <h3 className="text-lg font-semibold text-white mb-6">{title}</h3>
      
      <div className="relative" style={{ height: `${height}px` }}>
        {/* Y-axis */}
        <div className="absolute left-0 top-0 bottom-0 w-12 flex flex-col justify-between text-xs text-gray-400">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="relative h-0">
              <span className="absolute right-0 transform -translate-y-1/2">
                {Math.round((maxValue * (4 - i)) / 4)}
              </span>
            </div>
          ))}
        </div>

        {/* Grid lines */}
        <div className="absolute left-12 right-0 top-0 bottom-0">
          {[...Array(5)].map((_, i) => (
            <div
              key={i}
              className="absolute w-full border-t border-white/5"
              style={{ top: `${(i * 100) / 4}%` }}
            />
          ))}
        </div>

        {/* Chart */}
        <div className="absolute left-16 right-4 top-0 bottom-0 flex items-end">
          {type === 'bar' ? (
            <div className="flex-1 flex items-end justify-around gap-2">
              {validData.map((item, index) => (
                <div
                  key={index}
                  className="relative group"
                  style={{ width: `${100 / validData.length}%` }}
                >
                  <div
                    className={`w-full rounded-t-lg transition-all duration-300 group-hover:opacity-90
                      ${item.color || 'bg-gradient-to-t from-blue-500 to-cyan-400'}`}
                    style={{
                      height: `${(item.value / maxValue) * 100}%`,
                      minHeight: '4px'
                    }}
                  >
                    {/* Tooltip */}
                    <div className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 opacity-0 group-hover:opacity-100 transition-opacity">
                      <div className="bg-gray-900 text-white text-xs rounded-lg py-1 px-2 whitespace-nowrap">
                        {item.value}
                      </div>
                    </div>
                  </div>
                  <div className="absolute bottom-0 left-1/2 transform -translate-x-1/2 -mb-6 text-xs text-gray-400 whitespace-nowrap">
                    {item.label}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="flex-1 relative">
              <svg
                viewBox={`0 0 ${validData.length - 1} 100`}
                className="w-full h-full"
                preserveAspectRatio="none"
              >
                <defs>
                  <linearGradient id="line-gradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="rgb(6, 182, 212)" stopOpacity="0.5" />
                    <stop offset="100%" stopColor="rgb(59, 130, 246)" stopOpacity="0.1" />
                  </linearGradient>
                </defs>
                
                {/* Area */}
                <path
                  d={`
                    M 0 ${100 - (validData[0].value / maxValue) * 100}
                    ${validData.map((d, i) => `L ${i} ${100 - (d.value / maxValue) * 100}`).join(' ')}
                    L ${validData.length - 1} 100
                    L 0 100
                    Z
                  `}
                  fill="url(#line-gradient)"
                  className="opacity-50"
                />

                {/* Line */}
                <path
                  d={`
                    M 0 ${100 - (validData[0].value / maxValue) * 100}
                    ${validData.map((d, i) => `L ${i} ${100 - (d.value / maxValue) * 100}`).join(' ')}
                  `}
                  fill="none"
                  stroke="rgb(6, 182, 212)"
                  strokeWidth="2"
                  className="transition-all duration-300"
                />

                {/* Points */}
                {validData.map((d, i) => (
                  <circle
                    key={i}
                    cx={i}
                    cy={100 - (d.value / maxValue) * 100}
                    r="4"
                    className="fill-cyan-400 transition-all duration-300 hover:r-6"
                  />
                ))}
              </svg>

              {/* X-axis labels */}
              <div className="absolute bottom-0 left-0 right-0 flex justify-between -mb-6">
                {validData.map((item, index) => (
                  <div key={index} className="text-xs text-gray-400">
                    {item.label}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default StatsChart;
