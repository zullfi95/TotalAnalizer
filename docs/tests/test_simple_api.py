#!/usr/bin/env python3
"""
Простой тест API
"""

import requests
import json

def test_api():
    """Тестирование API"""
    print("Тестирование API...")
    
    # Тестируем health
    try:
        response = requests.get("http://127.0.0.1:8000/health")
        print(f"Health: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"Health error: {e}")
    
    # Тестируем upcoming matches
    try:
        response = requests.get("http://127.0.0.1:8000/matches/upcoming?days_ahead=7")
        print(f"Upcoming: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Found {len(data)} matches")
            if data:
                print("First match:", data[0])
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Upcoming error: {e}")
    
    # Тестируем sync
    try:
        response = requests.post("http://127.0.0.1:8000/matches/sync", json={"days_ahead": 7})
        print(f"Sync: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Sync result: {data}")
        else:
            print(f"Sync error: {response.text}")
    except Exception as e:
        print(f"Sync error: {e}")

if __name__ == "__main__":
    test_api()

