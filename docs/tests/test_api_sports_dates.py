#!/usr/bin/env python3
"""
Тестирование API Sports с разными датами
"""

import requests
import asyncio
import aiohttp
import pytest
from services.real_football_api import RealFootballAPIService
from config import settings
from datetime import datetime, timedelta

@pytest.mark.asyncio
async def test_api_sports_dates():
    """
    Test API-Sports functionality by fetching matches for a specific date range.
    """
    print("Тестирование API Sports с разными датами...")
    
    api_key = "5c317985a7ec8e835f4386322790fe86"
    
    # Тестируем разные даты
    dates_to_test = [
        datetime.now().strftime('%Y-%m-%d'),
        (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d'),
        (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d'),
        (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d'),
        (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'),
    ]
    
    url = "https://v3.football.api-sports.io/fixtures"
    headers = {
        'User-Agent': 'Football-Prediction-System/1.0',
        'x-apisports-key': api_key
    }
    
    total_matches = 0
    
    for date in dates_to_test:
        print(f"\nТестируем дату: {date}")
        params = {
            'date': date,
            'status': 'NS',  # Not Started
            'timezone': 'Europe/London'
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, params=params) as response:
                    print(f"Status: {response.status}")
                    
                    if response.status == 200:
                        data = await response.json()
                        matches = data.get('response', [])
                        print(f"Найдено матчей: {len(matches)}")
                        total_matches += len(matches)
                        
                        if matches:
                            print("Примеры матчей:")
                            for match in matches[:3]:
                                home = match.get('teams', {}).get('home', {}).get('name', 'N/A')
                                away = match.get('teams', {}).get('away', {}).get('name', 'N/A')
                                league = match.get('league', {}).get('name', 'N/A')
                                print(f"  {home} vs {away} ({league})")
                    else:
                        text = await response.text()
                        print(f"Error: {text[:200]}...")
                        
        except Exception as e:
            print(f"Exception: {e}")
    
    print(f"\nВсего найдено матчей: {total_matches}")
    return total_matches > 0

if __name__ == "__main__":
    result = asyncio.run(test_api_sports_dates())
    if result:
        print("API Sports нашел матчи!")
    else:
        print("API Sports не нашел матчи")

