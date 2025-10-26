import React from 'react';

interface SidebarProps {
  activeTab: string;
  onTabChange: (tab: string) => void;
}

const Sidebar: React.FC<SidebarProps> = ({ activeTab, onTabChange }) => {
  const menuItems = [
    { id: 'matches', label: 'Матчи', icon: '⚽' },
    { id: 'stats', label: 'Статистика', icon: '📊' },
    { id: 'h2h', label: 'H2H', icon: '⚔️' },
    { id: 'teams', label: 'Команды', icon: '👥' },
    { id: 'chat', label: 'Чат с AI', icon: '💬' }
  ];

  return (
    <div className="fixed left-0 top-0 h-full w-64 glass-sidebar z-50">
      <div className="p-6">
        {/* Логотип */}
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-white mb-2">
            ⚽ Football AI
          </h1>
          <p className="text-sm text-gray-400">
            Prediction System
          </p>
        </div>

        {/* Навигационное меню */}
        <nav className="space-y-2">
          {menuItems.map((item) => (
            <button
              key={item.id}
              onClick={() => onTabChange(item.id)}
              className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition-all duration-200 ${
                activeTab === item.id
                  ? 'bg-blue-600 text-white shadow-lg'
                  : 'text-gray-300 hover:bg-gray-800/50 hover:text-white'
              }`}
            >
              <span className="text-xl">{item.icon}</span>
              <span className="font-medium">{item.label}</span>
            </button>
          ))}
        </nav>

        {/* Дополнительная информация */}
        <div className="mt-8 p-4 bg-gray-800/50 rounded-lg">
          <div className="text-xs text-gray-400 mb-2">Версия системы</div>
          <div className="text-sm text-white font-medium">v2.1.0</div>
        </div>
      </div>
    </div>
  );
};

export default Sidebar;
