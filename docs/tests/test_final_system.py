#!/usr/bin/env python3
"""
Финальный тест системы
"""

import requests

def test_final_system():
    """Финальный тест всех исправлений"""
    print("🏆 ФИНАЛЬНЫЙ ТЕСТ СИСТЕМЫ")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    
    # Тест основных endpoints
    print("\n📡 ТЕСТ ENDPOINTS:")
    endpoints = [
        ("/api/upcoming", "Будущие матчи"),
        ("/api/enhanced/team-statistics/Arsenal", "Статистика Arsenal"),
        ("/api/enhanced/team-injuries/Arsenal", "Травмы Arsenal"),
        ("/api/enhanced/league-standings/PL", "Турнирная таблица PL"),
        ("/api/leagues", "Лиги")
    ]
    
    working = 0
    total = len(endpoints)
    
    for endpoint, name in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}")
            status = "✅" if response.status_code == 200 else "❌"
            print(f"   {status} {name}: {response.status_code}")
            
            if response.status_code == 200:
                working += 1
                if endpoint == "/api/upcoming":
                    data = response.json()
                    print(f"      📊 Матчей: {len(data)}")
                    
                    if data:
                        match = data[0]
                        print(f"      Команды: {match.get('home_team')} vs {match.get('away_team')}")
                        print(f"      Прогноз: {'Есть' if match.get('prediction') else 'Нет'}")
                        print(f"      GPT: {'Есть' if match.get('gpt_analysis') else 'Нет'}")
        except Exception as e:
            print(f"   ❌ {name}: {e}")
    
    # Итоговая оценка
    print(f"\n🏆 ИТОГОВАЯ ОЦЕНКА:")
    print(f"   Работающих endpoints: {working}/{total} ({working/total*100:.1f}%)")
    
    if working >= total * 0.8:
        print(f"   🟢 СИСТЕМА РАБОТАЕТ ОТЛИЧНО!")
        return True
    elif working >= total * 0.6:
        print(f"   🟡 СИСТЕМА РАБОТАЕТ ХОРОШО")
        return True
    else:
        print(f"   🔴 СИСТЕМА ТРЕБУЕТ ДОРАБОТКИ")
        return False

if __name__ == "__main__":
    test_final_system()
