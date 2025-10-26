"""
Football API Service
Интеграция с внешними футбольными API для получения данных о матчах
"""

import requests
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import asyncio
import aiohttp
from .champions_league_filter import ChampionsLeagueFilter

class FootballAPIService:
    def __init__(self):
        self.football_data_api_key = os.getenv("FOOTBALL_DATA_API_KEY")
        self.api_sports_key = os.getenv("API_SPORTS_KEY") 
        
        # Football-Data.org API
        self.football_data_base_url = "https://api.football-data.org/v4"
        self.football_data_headers = {
            "X-Auth-Token": self.football_data_api_key
        } if self.football_data_api_key else {}
        
        # API-Sports.io (more comprehensive data)
        self.api_sports_base_url = "https://v3.football.api-sports.io"
        self.api_sports_headers = {
            "X-RapidAPI-Key": self.api_sports_key,
            "X-RapidAPI-Host": "v3.football.api-sports.io"
        } if self.api_sports_key else {}
        
        # Champions League filter
        self.cl_filter = ChampionsLeagueFilter()
        
        # Major league mappings
        self.league_mappings = {
            "football_data": {
                "PL": "Premier League",
                "BL1": "Bundesliga", 
                "SA": "Serie A",
                "PD": "La Liga",
                "FL1": "Ligue 1"
            },
            "api_sports": {
                "39": "Premier League",    # English Premier League
                "78": "Bundesliga",       # German Bundesliga
                "135": "Serie A",         # Italian Serie A  
                "140": "La Liga",         # Spanish La Liga
                "61": "Ligue 1"          # French Ligue 1
            }
        }
    
    async def get_upcoming_matches(self, days_ahead: int = 7) -> List[Dict]:
        """
        Получает предстоящие матчи на следующие N дней
        ТОЛЬКО с участием команд Лиги Чемпионов
        """
        matches = []
        
        # Пробуем Football-Data API первым
        if self.football_data_api_key:
            matches.extend(await self._get_upcoming_matches_football_data(days_ahead))
        
        # Если данных мало, пробуем API-Sports
        if len(matches) < 5 and self.api_sports_key:
            matches.extend(await self._get_upcoming_matches_api_sports(days_ahead))
        
        # Фильтруем только матчи с командами Лиги Чемпионов
        cl_matches = self.cl_filter.filter_champions_league_matches(matches)
        
        print(f"Found {len(cl_matches)} Champions League matches out of {len(matches)} total")
        return cl_matches
    
    async def _get_upcoming_matches_football_data(self, days_ahead: int) -> List[Dict]:
        """
        Получает матчи через Football-Data API
        """
        matches = []
        
        today = datetime.now()
        end_date = today + timedelta(days=days_ahead)
        
        for league_code in self.league_mappings["football_data"].keys():
            try:
                url = f"{self.football_data_base_url}/competitions/{league_code}/matches"
                params = {
                    "dateFrom": today.strftime("%Y-%m-%d"),
                    "dateTo": end_date.strftime("%Y-%m-%d"),
                    "status": "SCHEDULED"
                }
                
                async with aiohttp.ClientSession() as session:
                    async with session.get(url, headers=self.football_data_headers, params=params) as response:
                        if response.status == 200:
                            data = await response.json()
                            for match in data.get("matches", []):
                                matches.append({
                                    "match_id": f"fd_{match['id']}",
                                    "home_team": match["homeTeam"]["name"],
                                    "away_team": match["awayTeam"]["name"],
                                    "match_date": match["utcDate"],
                                    "league": league_code,
                                    "league_name": self.league_mappings["football_data"][league_code],
                                    "api_source": "football_data"
                                })
            except Exception as e:
                print(f"Error fetching {league_code} from Football-Data: {e}")
        
        return matches
    
    async def _get_upcoming_matches_api_sports(self, days_ahead: int) -> List[Dict]:
        """
        Получает матчи через API-Sports
        """
        matches = []
        
        today = datetime.now()
        
        for league_id, league_name in self.league_mappings["api_sports"].items():
            try:
                url = f"{self.api_sports_base_url}/fixtures"
                params = {
                    "league": league_id,
                    "season": today.year,
                    "from": today.strftime("%Y-%m-%d"),
                    "to": (today + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
                }
                
                async with aiohttp.ClientSession() as session:
                    async with session.get(url, headers=self.api_sports_headers, params=params) as response:
                        if response.status == 200:
                            data = await response.json()
                            for match in data.get("response", []):
                                if match["fixture"]["status"]["short"] == "NS":  # Not Started
                                    matches.append({
                                        "match_id": f"as_{match['fixture']['id']}",
                                        "home_team": match["teams"]["home"]["name"],
                                        "away_team": match["teams"]["away"]["name"],
                                        "match_date": match["fixture"]["date"],
                                        "league": league_id,
                                        "league_name": league_name,
                                        "api_source": "api_sports"
                                    })
            except Exception as e:
                print(f"Error fetching league {league_id} from API-Sports: {e}")
        
        return matches
    
    async def get_team_recent_form(self, team_name: str, league: str, matches_count: int = 5) -> Dict:
        """
        Получает последние результаты команды
        """
        # Здесь может быть логика для получения последних матчей команды
        # Для простоты возвращаем заглушку
        return {
            "team": team_name,
            "league": league,
            "recent_matches": [],
            "wins": 0,
            "draws": 0,
            "losses": 0,
            "goals_for": 0,
            "goals_against": 0
        }
    
    async def get_head_to_head(self, home_team: str, away_team: str, matches_count: int = 10) -> Dict:
        """
        Получает статистику личных встреч между командами
        """
        # Заглушка для H2H статистики
        return {
            "home_team": home_team,
            "away_team": away_team,
            "total_matches": 0,
            "home_wins": 0,
            "away_wins": 0,
            "draws": 0,
            "recent_matches": []
        }
