#!/usr/bin/env python3
"""
Демонстрация Football Prediction System
"""

import asyncio
import aiohttp
import json
from datetime import datetime

async def demo_api_calls():
    """Демонстрация API вызовов"""
    print("🏆 Football Prediction System - Демонстрация")
    print("=" * 60)
    
    base_url = "http://127.0.0.1:8000"
    
    try:
        async with aiohttp.ClientSession() as session:
            # Проверка здоровья системы
            print("\n🔍 Проверка статуса системы...")
            async with session.get(f"{base_url}/health") as response:
                if response.status == 200:
                    health_data = await response.json()
                    print(f"✅ Система работает: {health_data.get('status', 'unknown')}")
                    print(f"📊 Модель: {health_data.get('model_status', 'unknown')}")
                else:
                    print(f"❌ Система недоступна: {response.status}")
                    return
            
            # Получение матчей
            print("\n⚽ Получение предстоящих матчей...")
            async with session.get(f"{base_url}/matches/upcoming?days_ahead=7") as response:
                if response.status == 200:
                    matches = await response.json()
                    print(f"✅ Найдено матчей: {len(matches)}")
                    
                    for i, match in enumerate(matches[:3], 1):  # Показываем первые 3
                        print(f"\n📅 Матч {i}:")
                        print(f"   🏠 {match['home_team_name']} vs {match['away_team_name']}")
                        print(f"   🏆 Лига: {match['league']}")
                        print(f"   📅 Дата: {match['match_date']}")
                        
                        if match.get('prediction'):
                            pred = match['prediction']
                            print(f"   🤖 Прогноз: {pred['predicted_outcome']}")
                            print(f"   📊 Уверенность: {pred['confidence']:.1%}")
                else:
                    print(f"❌ Ошибка получения матчей: {response.status}")
            
            # Получение лиг
            print("\n🏆 Получение списка лиг...")
            async with session.get(f"{base_url}/matches/leagues") as response:
                if response.status == 200:
                    leagues_data = await response.json()
                    leagues = leagues_data.get('leagues', [])
                    print(f"✅ Найдено лиг: {len(leagues)}")
                    for league in leagues:
                        print(f"   • {league['name']} ({league['country']})")
                else:
                    print(f"❌ Ошибка получения лиг: {response.status}")
            
            # Тест H2H
            print("\n⚔️ Тест Head-to-Head...")
            async with session.get(f"{base_url}/matches/head-to-head?home_team=Liverpool&away_team=Manchester City") as response:
                if response.status == 200:
                    h2h_data = await response.json()
                    print(f"✅ H2H данные получены:")
                    print(f"   📊 Всего матчей: {h2h_data['total_matches']}")
                    print(f"   🏠 Победы {h2h_data['home_team']}: {h2h_data['home_wins']}")
                    print(f"   🏠 Победы {h2h_data['away_team']}: {h2h_data['away_wins']}")
                    print(f"   🤝 Ничьи: {h2h_data['draws']}")
                else:
                    print(f"❌ Ошибка получения H2H: {response.status}")
            
            # Синхронизация матчей
            print("\n🔄 Синхронизация матчей...")
            async with session.post(f"{base_url}/matches/sync?days_ahead=7") as response:
                if response.status == 200:
                    sync_data = await response.json()
                    print(f"✅ Синхронизация завершена:")
                    print(f"   📊 Найдено матчей: {sync_data['total_found']}")
                    print(f"   💾 Синхронизировано: {sync_data['synced']}")
                else:
                    print(f"❌ Ошибка синхронизации: {response.status}")
    
    except aiohttp.ClientConnectorError:
        print("❌ Не удается подключиться к API")
        print("💡 Убедитесь, что backend запущен на http://127.0.0.1:8000")
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def print_system_info():
    """Вывод информации о системе"""
    print("\n📋 Информация о системе:")
    print("   🎯 Назначение: Прогнозирование футбольных матчей")
    print("   🤖 AI: XGBoost + GPT анализ")
    print("   🏆 Фокус: Команды Лиги Чемпионов")
    print("   🎨 Дизайн: Неоновый стиль")
    print("   🔄 API: Football-Data.org + API-Sports")
    print("   📱 Frontend: React + TypeScript")
    print("   🖥️ Backend: FastAPI + SQLAlchemy")

def print_next_steps():
    """Следующие шаги"""
    print("\n🚀 Следующие шаги:")
    print("   1. Откройте http://localhost:3000 в браузере")
    print("   2. Изучите интерфейс дашборда")
    print("   3. Попробуйте фильтры и поиск")
    print("   4. Настройте API ключи для реальных данных")
    print("   5. Создайте собственные прогнозы")

async def main():
    """Главная функция"""
    print_system_info()
    await demo_api_calls()
    print_next_steps()
    
    print("\n🎉 Демонстрация завершена!")
    print("💡 Для полной функциональности настройте API ключи")

if __name__ == "__main__":
    asyncio.run(main())

