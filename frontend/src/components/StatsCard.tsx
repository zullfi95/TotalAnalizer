import React from 'react';

interface StatsCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon?: string;
  trend?: {
    value: number;
    label: string;
  };
  color?: 'blue' | 'green' | 'purple' | 'orange' | 'red';
  size?: 'normal' | 'large';
}

const StatsCard: React.FC<StatsCardProps> = ({
  title,
  value,
  subtitle,
  icon,
  trend,
  color = 'blue',
  size = 'normal'
}) => {
  const getGradient = () => {
    switch (color) {
      case 'blue':
        return 'from-blue-500/20 to-cyan-500/20 border-blue-500/30';
      case 'green':
        return 'from-green-500/20 to-emerald-500/20 border-green-500/30';
      case 'purple':
        return 'from-purple-500/20 to-pink-500/20 border-purple-500/30';
      case 'orange':
        return 'from-orange-500/20 to-amber-500/20 border-orange-500/30';
      case 'red':
        return 'from-red-500/20 to-rose-500/20 border-red-500/30';
      default:
        return 'from-blue-500/20 to-cyan-500/20 border-blue-500/30';
    }
  };

  const getTrendColor = (value: number) => {
    if (value > 0) return 'text-green-400';
    if (value < 0) return 'text-red-400';
    return 'text-gray-400';
  };

  const getTrendIcon = (value: number) => {
    if (value > 0) return '↑';
    if (value < 0) return '↓';
    return '→';
  };

  return (
    <div 
      className={`
        relative overflow-hidden rounded-2xl border backdrop-blur-xl
        bg-gradient-to-br ${getGradient()}
        ${size === 'large' ? 'col-span-full' : ''}
        group hover:shadow-lg hover:shadow-blue-500/10 transition-all duration-300
      `}
      style={{
        background: `
          radial-gradient(circle at 0% 0%, ${color === 'blue' ? 'rgba(59, 130, 246, 0.1)' : 'transparent'} 0%, transparent 50%),
          radial-gradient(circle at 100% 100%, ${color === 'blue' ? 'rgba(6, 182, 212, 0.1)' : 'transparent'} 0%, transparent 50%)
        `
      }}
    >
      <div className="absolute inset-0 bg-gradient-to-r from-white/[0.04] to-transparent opacity-0 group-hover:opacity-100 transition-opacity"></div>
      
      <div className="p-6 relative">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-sm font-medium text-gray-400">{title}</h3>
          {icon && (
            <div className={`
              w-8 h-8 rounded-lg flex items-center justify-center
              bg-gradient-to-br ${getGradient()} shadow-lg
            `}>
              <span className="text-lg">{icon}</span>
            </div>
          )}
        </div>

        <div className="space-y-2">
          <div className="flex items-baseline gap-2">
            <div className={`
              ${size === 'large' ? 'text-5xl' : 'text-3xl'}
              font-bold text-white
            `}>
              {value}
            </div>
            {trend && (
              <div className={`flex items-center ${getTrendColor(trend.value)}`}>
                <span className="text-sm font-medium">
                  {getTrendIcon(trend.value)} {Math.abs(trend.value)}%
                </span>
              </div>
            )}
          </div>

          {subtitle && (
            <p className="text-sm text-gray-400">{subtitle}</p>
          )}
        </div>

        <div className="absolute bottom-0 right-0 w-32 h-32 bg-gradient-to-br from-white/[0.02] to-transparent rounded-tl-full"></div>
      </div>
    </div>
  );
};

export default StatsCard;
