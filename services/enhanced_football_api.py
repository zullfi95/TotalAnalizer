#!/usr/bin/env python3
"""
Расширенный сервис для получения дополнительных футбольных данных
"""

import aiohttp
import asyncio
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import logging
from config import settings

logger = logging.getLogger(__name__)

class EnhancedFootballAPIService:
    def __init__(self):
        self.football_data_key = settings.FOOTBALL_DATA_API_KEY
        self.api_sports_key = settings.API_SPORTS_KEY
        
        # Football-Data.org headers
        self.football_data_headers = {
            'X-Auth-Token': self.football_data_key,
            'User-Agent': 'Football-Prediction-System/1.0'
        }
        
        # API-Sports headers
        self.api_sports_headers = {
            'x-apisports-key': self.api_sports_key,
            'User-Agent': 'Football-Prediction-System/1.0'
        }
        
        # Основные лиги
        self.LEAGUE_IDS = {
            'PL': 39,      # Premier League
            'PD': 140,     # La Liga  
            'SA': 135,     # Serie A
            'BL1': 78,     # Bundesliga
            'FL1': 61      # Ligue 1
        }

    async def get_team_statistics(self, team_name: str, season: int = 2024) -> Optional[Dict]:
        """Получить статистику команды"""
        try:
            # Сначала получаем ID команды
            team_id = await self._get_team_id_by_name(team_name)
            if not team_id:
                logger.warning(f"Не удалось найти ID команды: {team_name}")
                return None
            
            # Получаем статистику команды от API-Sports
            url = "https://v3.football.api-sports.io/teams/statistics"
            params = {
                'team': team_id,
                'season': season,
                'league': 39  # Premier League по умолчанию
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.api_sports_headers, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._process_team_statistics(data)
                    else:
                        logger.warning(f"API-Sports статистика команды вернула статус {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Ошибка получения статистики команды {team_name}: {e}")
            return None

    async def get_league_standings(self, league_code: str = 'PL') -> Optional[Dict]:
        """Получить таблицу лиги"""
        try:
            # Football-Data.org для таблиц лиг
            url = f"https://api.football-data.org/v4/competitions/{league_code}/standings"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.football_data_headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._process_league_standings(data)
                    else:
                        logger.warning(f"Football-Data.org таблица лиги вернула статус {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Ошибка получения таблицы лиги {league_code}: {e}")
            return None

    async def get_league_scorers(self, league_code: str = 'PL') -> Optional[List[Dict]]:
        """Получить лучших бомбардиров лиги"""
        try:
            url = f"https://api.football-data.org/v4/competitions/{league_code}/scorers"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.football_data_headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._process_scorers(data)
                    else:
                        logger.warning(f"Football-Data.org бомбардиры вернули статус {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Ошибка получения бомбардиров лиги {league_code}: {e}")
            return None

    async def get_team_injuries(self, team_name: str) -> Optional[List[Dict]]:
        """Получить информацию о травмах игроков команды"""
        try:
            # Получаем ID команды
            team_id = await self._get_team_id_by_name(team_name)
            if not team_id:
                logger.warning(f"Не удалось найти ID команды для травм: {team_name}")
                return None
            
            # API-Sports для травм
            url = "https://v3.football.api-sports.io/injuries"
            params = {
                'team': team_id,
                'season': 2024
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.api_sports_headers, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._process_injuries(data)
                    else:
                        logger.warning(f"API-Sports травмы вернули статус {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Ошибка получения травм команды {team_name}: {e}")
            return None

    async def get_team_form(self, team_name: str, last_matches: int = 5) -> Optional[Dict]:
        """Получить форму команды (последние матчи)"""
        try:
            team_id = await self._get_team_id_by_name(team_name)
            if not team_id:
                return None
            
            # Получаем последние матчи команды
            url = "https://v3.football.api-sports.io/fixtures"
            params = {
                'team': team_id,
                'last': last_matches,
                'status': 'FT'  # Завершенные матчи
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.api_sports_headers, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._process_team_form(data, team_name)
                    else:
                        logger.warning(f"API-Sports форма команды вернула статус {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Ошибка получения формы команды {team_name}: {e}")
            return None

    async def _get_team_id_by_name(self, team_name: str) -> Optional[int]:
        """Получить ID команды по названию"""
        try:
            url = "https://v3.football.api-sports.io/teams"
            params = {'search': team_name}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.api_sports_headers, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        teams = data.get('response', [])
                        if teams:
                            return teams[0]['team']['id']
            return None
        except Exception as e:
            logger.error(f"Ошибка получения ID команды {team_name}: {e}")
            return None

    def _process_team_statistics(self, data: Dict) -> Dict:
        """Обработать статистику команды"""
        try:
            response = data.get('response', {})
            if not response:
                return {}
            
            stats = response.get('league', {}).get('statistics', [])
            if not stats:
                return {}
            
            team_stats = stats[0] if stats else {}
            
            return {
                'team_name': team_stats.get('team', {}).get('name', 'Unknown'),
                'matches_played': team_stats.get('fixtures', {}).get('played', {}).get('total', 0),
                'wins': team_stats.get('fixtures', {}).get('wins', {}).get('total', 0),
                'draws': team_stats.get('fixtures', {}).get('draws', {}).get('total', 0),
                'losses': team_stats.get('fixtures', {}).get('loses', {}).get('total', 0),
                'goals_for': team_stats.get('goals', {}).get('for', {}).get('total', {}).get('total', 0),
                'goals_against': team_stats.get('goals', {}).get('against', {}).get('total', {}).get('total', 0),
                'clean_sheets': team_stats.get('goals', {}).get('against', {}).get('total', {}).get('conceded', 0),
                'failed_to_score': team_stats.get('goals', {}).get('for', {}).get('total', {}).get('conceded', 0)
            }
        except Exception as e:
            logger.error(f"Ошибка обработки статистики команды: {e}")
            return {}

    def _process_league_standings(self, data: Dict) -> Dict:
        """Обработать таблицу лиги"""
        try:
            standings = data.get('standings', [])
            if not standings:
                return {}
            
            # Берем первую группу (обычно это общая таблица)
            table = standings[0].get('table', [])
            
            processed_table = []
            for team in table:
                processed_table.append({
                    'position': team.get('position', 0),
                    'team_name': team.get('team', {}).get('name', 'Unknown'),
                    'team_crest': team.get('team', {}).get('crest', ''),
                    'played_games': team.get('playedGames', 0),
                    'won': team.get('won', 0),
                    'draw': team.get('draw', 0),
                    'lost': team.get('lost', 0),
                    'points': team.get('points', 0),
                    'goals_for': team.get('goalsFor', 0),
                    'goals_against': team.get('goalsAgainst', 0),
                    'goal_difference': team.get('goalDifference', 0)
                })
            
            return {
                'league_name': data.get('competition', {}).get('name', 'Unknown League'),
                'season': data.get('season', {}).get('startDate', '')[:4],
                'table': processed_table
            }
        except Exception as e:
            logger.error(f"Ошибка обработки таблицы лиги: {e}")
            return {}

    def _process_scorers(self, data: Dict) -> List[Dict]:
        """Обработать список бомбардиров"""
        try:
            scorers = data.get('scorers', [])
            processed_scorers = []
            
            for scorer in scorers:
                processed_scorers.append({
                    'player_name': scorer.get('player', {}).get('name', 'Unknown'),
                    'team_name': scorer.get('team', {}).get('name', 'Unknown'),
                    'team_crest': scorer.get('team', {}).get('crest', ''),
                    'goals': scorer.get('goals', 0),
                    'assists': scorer.get('assists', 0),
                    'penalties': scorer.get('penalties', 0)
                })
            
            return processed_scorers
        except Exception as e:
            logger.error(f"Ошибка обработки бомбардиров: {e}")
            return []

    def _process_injuries(self, data: Dict) -> List[Dict]:
        """Обработать информацию о травмах"""
        try:
            injuries = data.get('response', [])
            processed_injuries = []
            
            for injury in injuries:
                processed_injuries.append({
                    'player_name': injury.get('player', {}).get('name', 'Unknown'),
                    'team_name': injury.get('team', {}).get('name', 'Unknown'),
                    'injury_type': injury.get('type', 'Unknown'),
                    'reason': injury.get('reason', 'Unknown'),
                    'date': injury.get('date', 'Unknown')
                })
            
            return processed_injuries
        except Exception as e:
            logger.error(f"Ошибка обработки травм: {e}")
            return []

    def _process_team_form(self, data: Dict, team_name: str) -> Dict:
        """Обработать форму команды"""
        try:
            fixtures = data.get('response', [])
            if not fixtures:
                return {}
            
            form_data = {
                'team_name': team_name,
                'last_matches': [],
                'form_summary': {
                    'wins': 0,
                    'draws': 0,
                    'losses': 0,
                    'goals_for': 0,
                    'goals_against': 0
                }
            }
            
            for fixture in fixtures:
                home_team = fixture.get('teams', {}).get('home', {}).get('name', '')
                away_team = fixture.get('teams', {}).get('away', {}).get('name', '')
                home_score = fixture.get('goals', {}).get('home', 0)
                away_score = fixture.get('goals', {}).get('away', 0)
                
                # Определяем результат для нашей команды
                if home_team == team_name:
                    result = 'win' if home_score > away_score else ('draw' if home_score == away_score else 'loss')
                    goals_for = home_score
                    goals_against = away_score
                else:
                    result = 'win' if away_score > home_score else ('draw' if home_score == away_score else 'loss')
                    goals_for = away_score
                    goals_against = home_score
                
                form_data['last_matches'].append({
                    'date': fixture.get('fixture', {}).get('date', ''),
                    'home_team': home_team,
                    'away_team': away_team,
                    'home_score': home_score,
                    'away_score': away_score,
                    'result': result
                })
                
                # Обновляем сводку
                if result == 'win':
                    form_data['form_summary']['wins'] += 1
                elif result == 'draw':
                    form_data['form_summary']['draws'] += 1
                else:
                    form_data['form_summary']['losses'] += 1
                
                form_data['form_summary']['goals_for'] += goals_for
                form_data['form_summary']['goals_against'] += goals_against
            
            return form_data
        except Exception as e:
            logger.error(f"Ошибка обработки формы команды: {e}")
            return {}
