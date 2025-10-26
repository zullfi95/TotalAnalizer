"""
Сервис кэширования для API запросов
"""

import time
import json
import hashlib
from typing import Dict, Any, Optional
from datetime import datetime, timedelta, timezone

class CacheService:
    """Сервис кэширования API запросов"""
    
    def __init__(self):
        self.cache = {}
        self.default_ttl = {
            'weather': 6 * 3600,      # 6 часов
            'team_stats': 24 * 3600,  # 24 часа
            'injuries': 12 * 3600,    # 12 часов
            'standings': 7 * 24 * 3600, # 7 дней
            'h2h': 30 * 24 * 3600,    # 30 дней
            'gpt_analysis': 7 * 24 * 3600, # 7 дней
            'default': 3600           # 1 час
        }
    
    def _generate_key(self, prefix: str, params: Dict[str, Any]) -> str:
        """Генерирует ключ кэша на основе параметров"""
        # Сортируем параметры для консистентности
        sorted_params = sorted(params.items())
        params_str = json.dumps(sorted_params, sort_keys=True)
        
        # Создаем хэш
        hash_obj = hashlib.md5(params_str.encode())
        return f"{prefix}:{hash_obj.hexdigest()}"
    
    def get(self, prefix: str, params: Dict[str, Any]) -> Optional[Any]:
        """Получить данные из кэша"""
        key = self._generate_key(prefix, params)
        
        if key not in self.cache:
            return None
        
        data, timestamp, ttl = self.cache[key]
        current_time = time.time()
        
        # Проверяем, не истек ли кэш
        if current_time - timestamp > ttl:
            del self.cache[key]
            return None
        
        print(f"📦 Кэш HIT для {prefix}")
        return data
    
    def set(self, prefix: str, params: Dict[str, Any], data: Any, ttl: Optional[int] = None) -> None:
        """Сохранить данные в кэш"""
        key = self._generate_key(prefix, params)
        
        if ttl is None:
            ttl = self.default_ttl.get(prefix, self.default_ttl['default'])
        
        self.cache[key] = (data, time.time(), ttl)
        print(f"💾 Кэш SET для {prefix} (TTL: {ttl}s)")
    
    def invalidate(self, prefix: str, params: Optional[Dict[str, Any]] = None) -> None:
        """Инвалидировать кэш"""
        if params is None:
            # Удаляем все ключи с данным префиксом
            keys_to_remove = [key for key in self.cache.keys() if key.startswith(f"{prefix}:")]
            for key in keys_to_remove:
                del self.cache[key]
            print(f"🗑️ Кэш INVALIDATED для {prefix} (все ключи)")
        else:
            key = self._generate_key(prefix, params)
            if key in self.cache:
                del self.cache[key]
                print(f"🗑️ Кэш INVALIDATED для {prefix}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Получить статистику кэша"""
        current_time = time.time()
        active_entries = 0
        expired_entries = 0
        
        for key, (data, timestamp, ttl) in self.cache.items():
            if current_time - timestamp > ttl:
                expired_entries += 1
            else:
                active_entries += 1
        
        return {
            'total_entries': len(self.cache),
            'active_entries': active_entries,
            'expired_entries': expired_entries,
            'cache_size_mb': sum(len(str(data)) for data, _, _ in self.cache.values()) / 1024 / 1024
        }
    
    def cleanup_expired(self) -> int:
        """Очистить истекшие записи"""
        current_time = time.time()
        expired_keys = []
        
        for key, (data, timestamp, ttl) in self.cache.items():
            if current_time - timestamp > ttl:
                expired_keys.append(key)
        
        for key in expired_keys:
            del self.cache[key]
        
        print(f"🧹 Очищено {len(expired_keys)} истекших записей")
        return len(expired_keys)

# Глобальный экземпляр кэша
cache_service = CacheService()