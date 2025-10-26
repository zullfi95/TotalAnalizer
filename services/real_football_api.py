#!/usr/bin/env python3
"""
Сервис для работы с реальными футбольными API (без демо-данных)
"""

import aiohttp
import asyncio
from typing import List, Dict, Optional
from datetime import datetime, timedelta, timezone
import logging
from config import settings
from services.cache_service import cache_service
from models import Team # Импортируем модель Team
from sqlalchemy.orm import Session # Импортируем Session

logger = logging.getLogger(__name__)

class RealFootballAPIService:
    def __init__(self):
        self.football_data_key = settings.FOOTBALL_DATA_API_KEY
        self.api_sports_key = settings.API_SPORTS_KEY
        self.base_headers = {
            'User-Agent': 'Football-Prediction-System/1.0',
            'x-apisports-key': self.api_sports_key
        }
        self.LEAGUE_IDS = [2, 3, 39, 135, 140, 78, 61, 71, 128, 288] # CL, EL, PL, Serie A, La Liga, Bundesliga, Ligue 1, Brazil, Argentina, South Africa
        self.SEASON = 2025
        
    async def get_upcoming_matches(self, days_ahead: int = 7) -> List[Dict]:
        """Получить предстоящие матчи"""
        # Проверяем наличие API ключей
        if not self.api_sports_key or self.api_sports_key == "your_api_key_here":
            logger.error("API ключ не настроен! Настройте API_SPORTS_KEY в .env файле")
            raise Exception("API ключ не настроен")
        
        logger.info("Используем реальные API для получения матчей")
        
        # Получаем матчи из реальных API
        all_matches = []
        
        # Пробуем API-Sports
        try:
            api_sports_matches = await self._get_matches_from_api_sports(days_ahead)
            if api_sports_matches:
                all_matches.extend(api_sports_matches)
                logger.info(f"Получено {len(api_sports_matches)} матчей от API-Sports")
        except Exception as e:
            logger.error(f"Ошибка получения матчей от API-Sports: {e}")
        
        # Пробуем Football-Data.org
        try:
            football_data_matches = await self._get_matches_from_football_data(days_ahead)
            if football_data_matches:
                all_matches.extend(football_data_matches)
                logger.info(f"Получено {len(football_data_matches)} матчей от Football-Data.org")
        except Exception as e:
            logger.error(f"Ошибка получения матчей от Football-Data.org: {e}")
        
        if not all_matches:
            logger.error("Не удалось получить матчи ни от одного API")
            raise Exception("Не удалось получить матчи от внешних API")
        
        return all_matches

    async def _get_matches_from_api_sports(self, days_ahead: int) -> List[Dict]:
        """Получить матчи от API-Sports"""
        try:
            url = "https://v3.football.api-sports.io/fixtures"
            # Получаем матчи за последние 3 дня (включая сегодня) и на неделю вперед
            today = datetime.now(timezone.utc).strftime('%Y-%m-%d')
            params = {
                'date': today,
                'timezone': 'UTC'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.base_headers, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._process_api_sports_matches(data)
                    else:
                        logger.warning(f"API-Sports вернул статус {response.status}")
                        return []
        except Exception as e:
            logger.error(f"Ошибка запроса к API-Sports: {e}")
            return []

    async def _get_matches_from_football_data(self, days_ahead: int) -> List[Dict]:
        """Получить матчи от Football-Data.org"""
        try:
            url = "https://api.football-data.org/v4/matches"
            headers = {
                'X-Auth-Token': self.football_data_key,
                'User-Agent': 'Football-Prediction-System/1.0'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._process_football_data_matches(data)
                    else:
                        logger.warning(f"Football-Data.org вернул статус {response.status}")
                        return []
        except Exception as e:
            logger.error(f"Ошибка запроса к Football-Data.org: {e}")
            return []

    def _process_api_sports_matches(self, data: Dict) -> List[Dict]:
        """Обработать матчи от API-Sports"""
        matches = []
        
        for fixture in data.get('response', []):
            try:
                match_date = datetime.fromisoformat(fixture['fixture']['date'].replace('Z', '+00:00'))
                
                # Получаем счет, если матч закончен
                home_score = None
                away_score = None
                if fixture['fixture']['status']['short'] == 'FT':  # Full Time
                    home_score = fixture['goals']['home']
                    away_score = fixture['goals']['away']
                
                matches.append({
                    'api_match_id': str(fixture['fixture']['id']),
                    'home_team_name': fixture['teams']['home']['name'],
                    'away_team_name': fixture['teams']['away']['name'],
                    'league': fixture['league']['name'],
                    'match_date': match_date,
                    'venue': fixture['fixture']['venue']['name'] if fixture['fixture']['venue'] else 'Unknown',
                    'status': fixture['fixture']['status']['short'],
                    'home_score': home_score,  # Добавляем счет
                    'away_score': away_score   # Добавляем счет
                })
            except Exception as e:
                logger.error(f"Ошибка обработки матча API-Sports: {e}")
                continue
        
        return matches
    
    def _process_football_data_matches(self, data: Dict) -> List[Dict]:
        """Обработать матчи от Football-Data.org"""
        matches = []
        
        for match in data.get('matches', []):
            try:
                match_date = datetime.fromisoformat(match['utcDate'].replace('Z', '+00:00'))
                
                matches.append({
                    'api_match_id': str(match['id']),
                    'home_team_name': match['homeTeam']['name'],
                    'away_team_name': match['awayTeam']['name'],
                    'league': match['competition']['name'],
                    'match_date': match_date,
                    'venue': match.get('venue', 'Unknown'),
                    'status': match['status']
                })
            except Exception as e:
                logger.error(f"Ошибка обработки матча Football-Data.org: {e}")
                continue
        
        return matches
    
    async def get_team_by_name(self, team_name: str, db: Session) -> Optional[Team]:
        """
        Находит команду в БД по имени. Если не находит, ищет через API и сохраняет в БД.
        """
        # 1. Ищем в нашей базе данных
        team = db.query(Team).filter(Team.name.ilike(f"%{team_name}%")).first()
        if team and team.api_id:
            return team

        # 2. Если не нашли, ищем в API
        team_api_data = await self._get_team_data_from_api(team_name)
        if not team_api_data:
            return None
        
        # 3. Обновляем или создаем запись в нашей БД
        if team: # Если команда есть, но без api_id
            team.api_id = team_api_data['id']
            team.country = team_api_data['country']
        else: # Если команды нет совсем
            team = Team(
                name=team_api_data['name'],
                api_id=team_api_data['id'],
                country=team_api_data['country'],
                league="Unknown" # Лига будет обновлена при синхронизации матчей
            )
            db.add(team)
        
        db.commit()
        return team

    async def _get_team_data_from_api(self, team_name: str) -> Optional[Dict]:
        """Внутренний метод для получения данных о команде от API-Sports"""
        try:
            url = "https://v3.football.api-sports.io/teams"
            params = {'search': team_name}
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.base_headers, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        teams = data.get('response', [])
                        if teams:
                            team_data = teams[0]['team']
                            return {
                                "id": str(team_data['id']),
                                "name": team_data['name'],
                                "country": team_data['country']
                            }
            return None
        except Exception as e:
            logger.error(f"Ошибка получения данных команды {team_name} от API: {e}")
            return None

    async def _get_team_id(self, team_name: str) -> int:
        """Получить ID команды по названию"""
        try:
            url = "https://v3.football.api-sports.io/teams"
            params = {'search': team_name}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.base_headers, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        teams = data.get('response', [])
                        if teams:
                            return teams[0]['team']['id']
            return None
        except Exception as e:
            logger.error(f"Ошибка получения ID команды {team_name}: {e}")
        return None
    
    async def _get_h2h_from_api_sports(self, home_team: str, away_team: str) -> List[Dict]:
        """Получить H2H данные от API-Sports"""
        try:
            # Получаем ID команд
            home_team_id = await self._get_team_id(home_team)
            away_team_id = await self._get_team_id(away_team)
            
            if not home_team_id or not away_team_id:
                logger.warning(f"Не удалось получить ID команд: {home_team}, {away_team}")
                return []
            
            url = "https://v3.football.api-sports.io/fixtures/headtohead"
            params = {
                'h2h': f"{home_team_id}-{away_team_id}"
            }
            
            headers = {
                **self.base_headers,
                'x-apisports-key': self.api_sports_key
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        logger.info(f"API-Sports H2H ответ: {data}")
                        return self._process_head_to_head(data)
                    else:
                        logger.warning(f"API-Sports H2H вернул статус {response.status}")
                        return []
        except Exception as e:
            logger.error(f"Ошибка запроса H2H от API-Sports: {e}")
            return []
    
    async def get_head_to_head(self, home_team: str, away_team: str) -> List[Dict]:
        """Получить историю встреч между командами"""
        try:
            # Пробуем получить данные от API-Sports
            if self.api_sports_key:
                logger.info(f"Пробуем получить H2H данные от API-Sports для {home_team} vs {away_team}")
                h2h_data = await self._get_h2h_from_api_sports(home_team, away_team)
                if h2h_data:
                    logger.info(f"Получено {len(h2h_data)} встреч от API-Sports")
                    return h2h_data
                else:
                    logger.warning("API-Sports не вернул данные")
            
            # Если API-Sports не сработал, возвращаем пустой список
            logger.warning(f"H2H данные для {home_team} vs {away_team} не найдены")
            return []
            
        except Exception as e:
            logger.error(f"Ошибка получения H2H данных: {e}")
        return []
    
    def _process_head_to_head(self, data: Dict) -> List[Dict]:
        """Обработать данные H2H"""
        matches = []
        
        for match in data.get('response', []):
            try:
                match_date = datetime.fromisoformat(match['fixture']['date'].replace('Z', '+00:00'))
                
                # Определяем результат для домашней команды
                home_score = match['goals']['home']
                away_score = match['goals']['away']
                
                if home_score > away_score:
                    result = True  # Победа домашней команды
                elif home_score < away_score:
                    result = False  # Поражение домашней команды
                else:
                    result = 'draw'  # Ничья
                
                matches.append({
                    'date': match_date,
                    'home_team': match['teams']['home']['name'],
                    'away_team': match['teams']['away']['name'],
                    'home_score': home_score,
                    'away_score': away_score,
                    'result': result,
                    'league': match['league']['name']
                })
            except Exception as e:
                logger.error(f"Ошибка обработки H2H матча: {e}")
                continue
        
        return matches
    
    async def get_weather_data(self, city: str) -> Optional[Dict]:
        """Получить данные о погоде для города"""
        # Проверяем кэш
        cached_data = cache_service.get('weather', {'city': city})
        if cached_data is not None:
            return cached_data
        
        try:
            weather_key = settings.WEATHER_API_KEY
            if not weather_key or weather_key == "your_weather_key_here":
                logger.warning("OpenWeatherMap API ключ не настроен")
                return None
            
            url = "http://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': city,
                'appid': weather_key,
                'units': 'metric',
                'lang': 'ru'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        weather_data = {
                            'city': data.get('name', city),
                            'country': data.get('sys', {}).get('country', ''),
                            'temperature': data.get('main', {}).get('temp', 0),
                            'feels_like': data.get('main', {}).get('feels_like', 0),
                            'humidity': data.get('main', {}).get('humidity', 0),
                            'pressure': data.get('main', {}).get('pressure', 0),
                            'wind_speed': data.get('wind', {}).get('speed', 0),
                            'wind_direction': data.get('wind', {}).get('deg', 0),
                            'condition': data.get('weather', [{}])[0].get('main', 'Clear'),
                            'description': data.get('weather', [{}])[0].get('description', 'clear sky'),
                            'visibility': data.get('visibility', 0),
                            'clouds': data.get('clouds', {}).get('all', 0)
                        }
                        logger.info(f"Получена погода для {city}: {weather_data['condition']} {weather_data['temperature']}°C")
                        # Сохраняем в кэш
                        cache_service.set('weather', {'city': city}, weather_data)
                        return weather_data
                    else:
                        logger.warning(f"OpenWeatherMap API вернул статус {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Ошибка получения погоды для {city}: {e}")
            return None
    
    async def get_team_statistics(self, team_id: int, league_id: int, season: int = 2024) -> Optional[Dict]:
        """Получить статистику команды от API-Sports"""
        # Проверяем кэш
        cached_data = cache_service.get('team_stats', {'team_id': team_id, 'league_id': league_id, 'season': season})
        if cached_data is not None:
            return cached_data
        
        try:
            if not self.api_sports_key:
                logger.warning("API-Sports ключ не настроен")
                return None
            
            url = "https://v3.football.api-sports.io/teams/statistics"
            headers = {
                'x-rapidapi-key': self.api_sports_key,
                'x-rapidapi-host': 'v3.football.api-sports.io'
            }
            params = {
                'team': team_id,
                'season': season,
                'league': league_id
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data.get('response'):
                            stats = data['response']
                            
                            # Извлекаем ключевую статистику
                            team_stats = {
                                'form': stats.get('form', ''),
                                'goals_for_total': stats.get('goals', {}).get('for', {}).get('total', {}).get('total', 0),
                                'goals_for_average': stats.get('goals', {}).get('for', {}).get('average', {}).get('total', 0),
                                'goals_against_total': stats.get('goals', {}).get('against', {}).get('total', {}).get('total', 0),
                                'goals_against_average': stats.get('goals', {}).get('against', {}).get('average', {}).get('total', 0),
                                'wins_home': stats.get('fixtures', {}).get('wins', {}).get('home', 0),
                                'wins_away': stats.get('fixtures', {}).get('wins', {}).get('away', 0),
                                'draws_home': stats.get('fixtures', {}).get('draws', {}).get('home', 0),
                                'draws_away': stats.get('fixtures', {}).get('draws', {}).get('away', 0),
                                'losses_home': stats.get('fixtures', {}).get('loses', {}).get('home', 0),
                                'losses_away': stats.get('fixtures', {}).get('loses', {}).get('away', 0),
                                'clean_sheet_home': stats.get('clean_sheet', {}).get('home', 0),
                                'clean_sheet_away': stats.get('clean_sheet', {}).get('away', 0),
                                'failed_to_score_home': stats.get('failed_to_score', {}).get('home', 0),
                                'failed_to_score_away': stats.get('failed_to_score', {}).get('away', 0)
                            }
                            
                            logger.info(f"Получена статистика команды {team_id}")
                            # Сохраняем в кэш
                            cache_service.set('team_stats', {'team_id': team_id, 'league_id': league_id, 'season': season}, team_stats)
                            return team_stats
                    else:
                        logger.warning(f"API-Sports вернул статус {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Ошибка получения статистики команды {team_id}: {e}")
            return None
    
    async def get_team_injuries(self, team_id: int) -> Optional[List[Dict]]:
        """Получить список травм команды от API-Sports"""
        try:
            if not self.api_sports_key:
                logger.warning("API-Sports ключ не настроен")
                return None
            
            url = "https://v3.football.api-sports.io/injuries"
            headers = {
                'x-rapidapi-key': self.api_sports_key,
                'x-rapidapi-host': 'v3.football.api-sports.io'
            }
            params = {'team': team_id}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data.get('response'):
                            injuries = []
                            for injury in data['response']:
                                injuries.append({
                                    'player_name': injury.get('player', {}).get('name', 'Unknown'),
                                    'player_id': injury.get('player', {}).get('id'),
                                    'type': injury.get('player', {}).get('type', 'Unknown'),
                                    'reason': injury.get('player', {}).get('reason', 'Unknown')
                                })
                            
                            logger.info(f"Получено {len(injuries)} травм для команды {team_id}")
                            return injuries
                    else:
                        logger.warning(f"API-Sports вернул статус {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Ошибка получения травм команды {team_id}: {e}")
            return None
    
    async def get_league_standings(self, league_id: int, season: int = 2024) -> Optional[List[Dict]]:
        """Получить турнирную таблицу от API-Sports"""
        try:
            if not self.api_sports_key:
                logger.warning("API-Sports ключ не настроен")
                return None
            
            url = "https://v3.football.api-sports.io/standings"
            headers = {
                'x-rapidapi-key': self.api_sports_key,
                'x-rapidapi-host': 'v3.football.api-sports.io'
            }
            params = {
                'league': league_id,
                'season': season
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data.get('response') and len(data['response']) > 0:
                            standings = []
                            for standing in data['response'][0].get('league', {}).get('standings', [[]])[0]:
                                standings.append({
                                    'rank': standing.get('rank'),
                                    'team_id': standing.get('team', {}).get('id'),
                                    'team_name': standing.get('team', {}).get('name'),
                                    'points': standing.get('points'),
                                    'played': standing.get('all', {}).get('played'),
                                    'win': standing.get('all', {}).get('win'),
                                    'draw': standing.get('all', {}).get('draw'),
                                    'lose': standing.get('all', {}).get('lose'),
                                    'goals_for': standing.get('all', {}).get('goals', {}).get('for'),
                                    'goals_against': standing.get('all', {}).get('goals', {}).get('against'),
                                    'goal_diff': standing.get('goalsDiff'),
                                    'form': standing.get('form')
                                })
                            
                            logger.info(f"Получена турнирная таблица для лиги {league_id}")
                            return standings
                    else:
                        logger.warning(f"API-Sports вернул статус {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Ошибка получения турнирной таблицы {league_id}: {e}")
            return None
