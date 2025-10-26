#!/usr/bin/env python3
"""
Тестирование демо-данных
"""

import asyncio
import sys
import os

# Добавляем путь к проекту
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.real_football_api import RealFootballAPIService

async def test_demo_data():
    """Тестирование создания демо-данных"""
    print("Тестирование демо-данных...")
    
    service = RealFootballAPIService()
    
    # Проверяем настройки API ключей
    print(f"Football Data API Key: {service.football_data_key}")
    print(f"API Sports Key: {service.api_sports_key}")
    
    # Тестируем создание демо-матчей
    print("\nСоздание демо-матчей...")
    matches = await service._create_demo_matches(7)
    
    print(f"Создано {len(matches)} демо-матчей")
    
    if matches:
        print("\nПримеры матчей:")
        for i, match in enumerate(matches[:3]):
            print(f"  {i+1}. {match['home_team_name']} vs {match['away_team_name']} ({match['league']})")
            print(f"     Дата: {match['match_date']}")
            print(f"     Стадион: {match.get('venue', 'N/A')}")
    
    # Тестируем полный процесс
    print("\nТестирование полного процесса...")
    all_matches = await service.get_upcoming_matches(7)
    
    print(f"Итого получено {len(all_matches)} матчей")
    
    if all_matches:
        print("\nСтатистика:")
        leagues = {}
        for match in all_matches:
            league = match.get('league', 'Unknown')
            leagues[league] = leagues.get(league, 0) + 1
        
        for league, count in leagues.items():
            print(f"  {league}: {count} матчей")
    
    return len(all_matches) > 0

if __name__ == "__main__":
    result = asyncio.run(test_demo_data())
    if result:
        print("\nДемо-данные работают!")
    else:
        print("\nПроблема с демо-данными")
