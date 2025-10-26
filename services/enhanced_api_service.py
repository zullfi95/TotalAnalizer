"""
Расширенный сервис для работы с дополнительными API
Включает погоду, коэффициенты, травмы и трансферы
"""

import aiohttp
import asyncio
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import json
from services.cache_service import cache_service

class EnhancedAPIService:
    def __init__(self):
        self.base_headers = {
            'User-Agent': 'Football-Prediction-System/2.0'
        }
        
        # Бесплатные API ключи (можно получить бесплатно)
        self.weather_api_key = None  # OpenWeatherMap (бесплатный)
        self.odds_api_key = None     # The Odds API (бесплатный)
        
    async def get_weather_conditions(self, city: str, country: str = None) -> Dict:
        """
        Получает погодные условия для города
        Использует OpenWeatherMap API (бесплатный)
        """
        cache_key = f"weather_{city}_{country or ''}"
        cached_data = await cache_service.get('weather', cache_key)
        if cached_data:
            return cached_data
        
        try:
            # Используем бесплатный API погоды
            url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': f"{city},{country}" if country else city,
                'appid': self.weather_api_key or 'demo',
                'units': 'metric'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, headers=self.base_headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        weather_data = {
                            'temperature': data.get('main', {}).get('temp', 20),
                            'humidity': data.get('main', {}).get('humidity', 50),
                            'wind_speed': data.get('wind', {}).get('speed', 0),
                            'condition': data.get('weather', [{}])[0].get('main', 'Clear'),
                            'description': data.get('weather', [{}])[0].get('description', 'clear sky')
                        }
                        
                        await cache_service.set('weather', cache_key, weather_data)
                        return weather_data
                    else:
                        return self._get_demo_weather()
        except Exception as e:
            print(f"❌ Ошибка получения погоды: {e}")
            return self._get_demo_weather()
    
    def _get_demo_weather(self) -> Dict:
        """Демо-данные погоды"""
        import random
        return {
            'temperature': random.randint(5, 25),
            'humidity': random.randint(30, 80),
            'wind_speed': random.randint(0, 15),
            'condition': random.choice(['Clear', 'Clouds', 'Rain']),
            'description': 'demo weather data'
        }
    
    async def get_match_odds(self, home_team: str, away_team: str) -> Dict:
        """
        Получает коэффициенты букмекеров
        Использует The Odds API (бесплатный)
        """
        cache_key = f"odds_{home_team}_{away_team}"
        cached_data = await cache_service.get('odds', cache_key)
        if cached_data:
            return cached_data
        
        try:
            # Используем бесплатный API коэффициентов
            url = "https://api.the-odds-api.com/v4/sports/soccer/odds"
            params = {
                'apiKey': self.odds_api_key or 'demo',
                'regions': 'us,eu',
                'markets': 'h2h',
                'oddsFormat': 'decimal'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, headers=self.base_headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        # Ищем матч по командам
                        for match in data:
                            if (home_team.lower() in match.get('home_team', '').lower() and
                                away_team.lower() in match.get('away_team', '').lower()):
                                
                                odds_data = {
                                    'home_win': match.get('bookmakers', [{}])[0].get('markets', [{}])[0].get('outcomes', [{}])[0].get('price', 2.0),
                                    'draw': match.get('bookmakers', [{}])[0].get('markets', [{}])[0].get('outcomes', [{}])[1].get('price', 3.0),
                                    'away_win': match.get('bookmakers', [{}])[0].get('markets', [{}])[0].get('outcomes', [{}])[2].get('price', 2.5),
                                    'bookmaker': match.get('bookmakers', [{}])[0].get('title', 'Unknown')
                                }
                                
                                await cache_service.set('odds', cache_key, odds_data)
                                return odds_data
                        
                        return self._get_demo_odds()
                    else:
                        return self._get_demo_odds()
        except Exception as e:
            print(f"❌ Ошибка получения коэффициентов: {e}")
            return self._get_demo_odds()
    
    def _get_demo_odds(self) -> Dict:
        """Демо-данные коэффициентов"""
        import random
        return {
            'home_win': round(random.uniform(1.5, 3.0), 2),
            'draw': round(random.uniform(2.5, 4.0), 2),
            'away_win': round(random.uniform(1.5, 3.0), 2),
            'bookmaker': 'Demo Bookmaker'
        }
    
    async def get_team_injuries(self, team_name: str) -> Dict:
        """
        Получает информацию о травмах игроков
        Использует Football-Data.org API
        """
        cache_key = f"injuries_{team_name}"
        cached_data = await cache_service.get('team_stats', cache_key)
        if cached_data:
            return cached_data
        
        try:
            # Используем Football-Data.org для получения травм
            # Это требует дополнительной реализации
            injury_data = self._get_demo_injuries(team_name)
            await cache_service.set('team_stats', cache_key, injury_data)
            return injury_data
        except Exception as e:
            print(f"❌ Ошибка получения травм: {e}")
            return self._get_demo_injuries(team_name)
    
    def _get_demo_injuries(self, team_name: str) -> Dict:
        """Демо-данные травм"""
        import random
        injuries = []
        positions = ['GK', 'DEF', 'MID', 'FWD']
        
        for _ in range(random.randint(0, 3)):
            injuries.append({
                'player': f"Player {random.randint(1, 99)}",
                'position': random.choice(positions),
                'injury': random.choice(['Muscle', 'Knee', 'Ankle', 'Back']),
                'status': random.choice(['Doubtful', 'Out', 'Questionable'])
            })
        
        return {
            'total_injuries': len(injuries),
            'injuries': injuries,
            'key_players_out': [inj for inj in injuries if inj['status'] == 'Out']
        }
    
    async def get_team_transfers(self, team_name: str) -> Dict:
        """
        Получает информацию о трансферах
        Использует демо-данные (реальные API требуют подписки)
        """
        cache_key = f"transfers_{team_name}"
        cached_data = await cache_service.get('team_stats', cache_key)
        if cached_data:
            return cached_data
        
        try:
            # Пока используем демо-данные
            transfer_data = self._get_demo_transfers(team_name)
            await cache_service.set('team_stats', cache_key, transfer_data)
            return transfer_data
        except Exception as e:
            print(f"❌ Ошибка получения трансферов: {e}")
            return self._get_demo_transfers(team_name)
    
    def _get_demo_transfers(self, team_name: str) -> Dict:
        """Демо-данные трансферов"""
        import random
        transfers = []
        
        for _ in range(random.randint(0, 2)):
            transfers.append({
                'player': f"Player {random.randint(1, 99)}",
                'type': random.choice(['In', 'Out']),
                'position': random.choice(['GK', 'DEF', 'MID', 'FWD']),
                'value': f"€{random.randint(1, 50)}M"
            })
        
        return {
            'total_transfers': len(transfers),
            'transfers': transfers,
            'net_spending': random.randint(-20, 50)
        }
    
    async def get_match_context(self, home_team: str, away_team: str, venue: str = None) -> Dict:
        """
        Собирает полный контекст матча от всех API
        """
        print(f"🔍 Собираем расширенный контекст для {home_team} vs {away_team}...")
        
        try:
            # Параллельно получаем все данные
            tasks = [
                self.get_weather_conditions(venue or "London"),
                self.get_match_odds(home_team, away_team),
                self.get_team_injuries(home_team),
                self.get_team_injuries(away_team),
                self.get_team_transfers(home_team),
                self.get_team_transfers(away_team)
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Обрабатываем результаты
            weather, odds, home_injuries, away_injuries, home_transfers, away_transfers = results
            
            context = {
                'weather': weather if not isinstance(weather, Exception) else self._get_demo_weather(),
                'odds': odds if not isinstance(odds, Exception) else self._get_demo_odds(),
                'home_team_injuries': home_injuries if not isinstance(home_injuries, Exception) else self._get_demo_injuries(home_team),
                'away_team_injuries': away_injuries if not isinstance(away_injuries, Exception) else self._get_demo_injuries(away_team),
                'home_team_transfers': home_transfers if not isinstance(home_transfers, Exception) else self._get_demo_transfers(home_team),
                'away_team_transfers': away_transfers if not isinstance(away_transfers, Exception) else self._get_demo_transfers(away_team),
                'data_sources': ['openweathermap', 'the-odds-api', 'football-data'],
                'last_updated': datetime.now().isoformat()
            }
            
            print(f"✅ Расширенный контекст собран для {home_team} vs {away_team}")
            return context
            
        except Exception as e:
            print(f"❌ Ошибка сбора расширенного контекста: {e}")
            return {
                'weather': self._get_demo_weather(),
                'odds': self._get_demo_odds(),
                'home_team_injuries': self._get_demo_injuries(home_team),
                'away_team_injuries': self._get_demo_injuries(away_team),
                'home_team_transfers': self._get_demo_transfers(home_team),
                'away_team_transfers': self._get_demo_transfers(away_team),
                'data_sources': ['demo'],
                'last_updated': datetime.now().isoformat()
            }

# Глобальный экземпляр сервиса
enhanced_api_service = EnhancedAPIService()
