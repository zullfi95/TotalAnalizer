#!/usr/bin/env python3
"""
Тест исправленных API endpoints
"""

import requests

def test_endpoints():
    """Тестируем все API endpoints"""
    print("🔗 ТЕСТИРОВАНИЕ ИСПРАВЛЕННЫХ ENDPOINTS")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    endpoints = [
        ("/api/matches/upcoming", "Upcoming matches"),
        ("/api/teams", "Teams"),
        ("/api/predictions", "Predictions"),
        ("/api/enhanced-data/league-standings/PL", "League standings"),
        ("/api/stats", "Stats"),
        ("/api/model", "Model info")
    ]
    
    for endpoint, name in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}")
            print(f"\n📡 {name}:")
            print(f"   URL: {endpoint}")
            print(f"   Статус: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    if isinstance(data, list):
                        print(f"   ✅ Элементов: {len(data)}")
                    elif isinstance(data, dict):
                        print(f"   ✅ Получен объект")
                except:
                    print(f"   ✅ Ответ получен")
            else:
                print(f"   ❌ Ошибка: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Исключение: {e}")
    
    # Специальная проверка для матчей
    print(f"\n🎯 ПРОВЕРКА МАТЧЕЙ:")
    try:
        response = requests.get(f"{base_url}/api/matches/upcoming")
        if response.status_code == 200:
            matches = response.json()
            print(f"   ✅ Матчей: {len(matches)}")
            
            if matches:
                match = matches[0]
                print(f"   Команды: {match.get('home_team')} vs {match.get('away_team')}")
                print(f"   Прогноз: {'Есть' if match.get('prediction') else 'Нет'}")
                print(f"   GPT: {'Есть' if match.get('gpt_analysis') else 'Нет'}")
        else:
            print(f"   ❌ Ошибка: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Ошибка: {e}")

if __name__ == "__main__":
    test_endpoints()
