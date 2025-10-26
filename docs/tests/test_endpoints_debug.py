#!/usr/bin/env python3
"""
Диагностика API endpoints
"""

import requests
import json

def test_endpoints_debug():
    """Диагностика API endpoints с подробными ошибками"""
    print("🔍 ДИАГНОСТИКА API ENDPOINTS")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    # Тест основных endpoints
    endpoints = [
        ("/api/matches/upcoming", "Будущие матчи"),
        ("/api/enhanced-data/team-statistics/Arsenal", "Статистика Arsenal"),
        ("/api/enhanced-data/team-injuries/Arsenal", "Травмы Arsenal"),
        ("/api/enhanced-data/league-standings/PL", "Турнирная таблица PL"),
        ("/api/matches/leagues", "Лиги")
    ]
    
    for endpoint, name in endpoints:
        try:
            print(f"\n📡 Тестируем {name}:")
            response = requests.get(f"{base_url}{endpoint}")
            print(f"   Статус: {response.status_code}")
            
            if response.status_code == 200:
                print(f"   ✅ Успешно")
                try:
                    data = response.json()
                    if isinstance(data, list):
                        print(f"   📊 Элементов: {len(data)}")
                    elif isinstance(data, dict):
                        print(f"   📊 Ключи: {list(data.keys())}")
                except:
                    print(f"   📄 Ответ не JSON")
            else:
                print(f"   ❌ Ошибка: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   📝 Детали: {json.dumps(error_data, indent=2, ensure_ascii=False)}")
                except:
                    print(f"   📝 Текст: {response.text[:200]}...")
                    
        except Exception as e:
            print(f"   ❌ Исключение: {e}")

if __name__ == "__main__":
    test_endpoints_debug()
