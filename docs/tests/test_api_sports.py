#!/usr/bin/env python3
"""
Тестирование API Sports
"""

import requests
import asyncio
import aiohttp
from datetime import datetime, timedelta
import pytest
from services.real_football_api import RealFootballAPIService
from config import settings

@pytest.mark.asyncio
async def test_api_sports():
    """
    Test API-Sports functionality by fetching today's matches.
    """
    print("Тестирование API Sports...")
    
    api_key = "5c317985a7ec8e835f4386322790fe86"
    start_date = datetime.now().strftime('%Y-%m-%d')
    end_date = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')
    
    url = "https://v3.football.api-sports.io/fixtures"
    headers = {
        'User-Agent': 'Football-Prediction-System/1.0',
        'x-apisports-key': api_key
    }
    params = {
        'date': f"{start_date}/{end_date}",
        'status': 'NS',  # Not Started
        'timezone': 'Europe/London'
    }
    
    print(f"URL: {url}")
    print(f"Headers: {headers}")
    print(f"Params: {params}")
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, params=params) as response:
                print(f"Status: {response.status}")
                text = await response.text()
                print(f"Response: {text[:500]}...")
                
                if response.status == 200:
                    data = await response.json()
                    print(f"Success! Found {len(data.get('response', []))} matches")
                    return True
                else:
                    print(f"Error: {response.status}")
                    return False
                    
    except Exception as e:
        print(f"Exception: {e}")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_api_sports())
    if result:
        print("API Sports работает!")
    else:
        print("API Sports не работает")

