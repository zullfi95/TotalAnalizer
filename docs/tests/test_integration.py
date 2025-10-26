#!/usr/bin/env python3
"""
Тестирование интеграции фронтенда и бэкенда
"""

import pytest
import aiohttp
import json
from datetime import datetime

# Base URL for the running FastAPI application
base_url = "http://localhost:8000"

@pytest.mark.asyncio
async def test_api_endpoints():
    """
    Test that the main API endpoints are responding correctly.
    """
    print("🧪 Тестирование интеграции Frontend ↔ Backend")
    print("=" * 60)
    
    tests_passed = 0
    tests_total = 0
    
    async with aiohttp.ClientSession() as session:
        
        # Тест 1: Health check
        tests_total += 1
        print("\n1️⃣ Тест Health Check...")
        try:
            async with session.get(f"{base_url}/health") as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"✅ Health: {data.get('status', 'unknown')}")
                    print(f"📊 Model: {data.get('model_status', 'unknown')}")
                    tests_passed += 1
                else:
                    print(f"❌ Health check failed: {response.status}")
        except Exception as e:
            print(f"❌ Health check error: {e}")
        
        # Тест 2: Matches endpoint
        tests_total += 1
        print("\n2️⃣ Тест Matches API...")
        try:
            async with session.get(f"{base_url}/api/matches/upcoming?days_ahead=7") as response:
                if response.status == 200:
                    matches = await response.json()
                    print(f"✅ Matches API: {len(matches)} матчей")
                    
                    if matches:
                        match = matches[0]
                        print(f"   📅 Пример: {match.get('home_team_name', 'N/A')} vs {match.get('away_team_name', 'N/A')}")
                        print(f"   🏆 Лига: {match.get('league', 'N/A')}")
                        print(f"   📍 Стадион: {match.get('venue', 'N/A')}")
                    tests_passed += 1
                else:
                    print(f"❌ Matches API failed: {response.status}")
        except Exception as e:
            print(f"❌ Matches API error: {e}")
        
        # Тест 3: Leagues endpoint
        tests_total += 1
        print("\n3️⃣ Тест Leagues API...")
        try:
            async with session.get(f"{base_url}/api/matches/leagues") as response:
                if response.status == 200:
                    data = await response.json()
                    leagues = data.get('leagues', [])
                    print(f"✅ Leagues API: {len(leagues)} лиг")
                    for league in leagues[:3]:  # Показываем первые 3
                        print(f"   🏆 {league.get('name', 'N/A')} ({league.get('country', 'N/A')})")
                    tests_passed += 1
                else:
                    print(f"❌ Leagues API failed: {response.status}")
        except Exception as e:
            print(f"❌ Leagues API error: {e}")
        
        # Тест 4: Team stats endpoint
        tests_total += 1
        print("\n4️⃣ Тест Team Stats API...")
        try:
            async with session.get(f"{base_url}/api/enhanced-data/team-statistics/Liverpool") as response:
                if response.status == 200:
                    stats = await response.json()
                    print(f"✅ Team Stats API: {stats.get('team_name', 'N/A')}")
                    print(f"   📊 Сезон: {stats.get('season', 0)}")
                    tests_passed += 1
                else:
                    print(f"❌ Team Stats API failed: {response.status}")
        except Exception as e:
            print(f"❌ Team Stats API error: {e}")
        
        # Тест 5: Head-to-Head endpoint
        tests_total += 1
        print("\n5️⃣ Тест H2H API...")
        try:
            async with session.get(f"{base_url}/api/matches/head-to-head?home_team=Liverpool&away_team=Manchester City") as response:
                if response.status == 200:
                    h2h = await response.json()
                    print(f"✅ H2H API: {h2h.get('total_matches', 0)} матчей")
                    print(f"   🏠 Победы {h2h.get('home_team', 'N/A')}: {h2h.get('home_wins', 0)}")
                    print(f"   🏠 Победы {h2h.get('away_team', 'N/A')}: {h2h.get('away_wins', 0)}")
                    tests_passed += 1
                else:
                    print(f"❌ H2H API failed: {response.status}")
        except Exception as e:
            print(f"❌ H2H API error: {e}")
        
        # Тест 6: Sync API
        tests_total += 1
        print("\n6️⃣ Тест Sync API...")
        try:
            async with session.post(f"{base_url}/api/matches/sync") as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"✅ Sync API: {data.get('message', 'OK')}")
                    tests_passed += 1
                else:
                    print(f"❌ Sync API failed: {response.status}")
        except Exception as e:
            print(f"❌ Sync API error: {e}")
    
    print("\n" + "="*60)
    
    # Результаты тестирования
    print(f"\n📊 Результаты тестирования:")
    print(f"✅ Пройдено: {tests_passed}/{tests_total}")
    print(f"❌ Провалено: {tests_total - tests_passed}/{tests_total}")
    
    if tests_passed == tests_total:
        print("🎉 Все тесты пройдены! Интеграция работает корректно.")
        return True
    else:
        print("⚠️ Некоторые тесты провалены. Проверьте настройки.")
        return False

@pytest.mark.asyncio
async def test_frontend_compatibility():
    """
    Test that the key endpoints provide data in a format the frontend expects.
    """
    print("\n🎨 Тестирование совместимости с фронтендом...")
    
    async with aiohttp.ClientSession() as session:
        try:
            # Тестируем endpoint, который использует фронтенд
            async with session.get(f"{base_url}/api/matches/upcoming?days_ahead=7&league=") as response:
                if response.status == 200:
                    matches = await response.json()
                    
                    # Проверяем структуру данных
                    if matches:
                        match = matches[0]
                        required_fields = ['id', 'home_team_name', 'away_team_name', 'league', 'match_date', 'status']
                        
                        missing_fields = []
                        for field in required_fields:
                            if field not in match:
                                missing_fields.append(field)
                        
                        if missing_fields:
                            print(f"❌ Отсутствуют поля: {missing_fields}")
                            return False
                        else:
                            print("✅ Структура данных корректна")
                            return True
                    else:
                        print("⚠️ Нет данных для проверки структуры")
                        return True
                else:
                    print(f"❌ API недоступен: {response.status}")
                    return False
        except Exception as e:
            print(f"❌ Ошибка тестирования: {e}")
            return False

def print_recommendations():
    """Рекомендации по улучшению"""
    print("\n💡 Рекомендации:")
    print("1. Убедитесь, что backend запущен: python main.py")
    print("2. Убедитесь, что frontend запущен: cd frontend && npm start")
    print("3. Проверьте настройки API ключей в .env файле")
    print("4. Проверьте логи в консоли на наличие ошибок")
    print("5. Убедитесь, что порты 3000 и 8000 свободны")

async def main():
    """Главная функция тестирования"""
    print("🔍 Football Prediction System - Тестирование интеграции")
    print("=" * 70)
    
    # Тестируем API endpoints
    api_success = await test_api_endpoints()
    
    # Тестируем совместимость с фронтендом
    frontend_success = await test_frontend_compatibility()
    
    # Выводим рекомендации
    print_recommendations()
    
    # Итоговый результат
    if api_success and frontend_success:
        print("\n🎉 Интеграция работает корректно!")
        print("🚀 Система готова к использованию")
    else:
        print("\n⚠️ Обнаружены проблемы с интеграцией")
        print("🔧 Проверьте настройки и логи")

if __name__ == "__main__":
    pytest.main()

