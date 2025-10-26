"""
Teams API Router
Эндпоинты для работы с командами
"""

from fastapi import APIRouter, HTTPException
from typing import List, Dict
from services.champions_league_filter import ChampionsLeagueFilter

router = APIRouter(tags=["Teams"])

# Сервисы
cl_filter = ChampionsLeagueFilter()

@router.get("/", response_model=List[Dict])
async def get_teams():
    """
    Получает список всех команд с их лигами и странами
    """
    try:
        teams = []
        
        # Команды Лиги Чемпионов с их лигами
        teams_by_league = cl_filter.get_champions_league_teams_by_league()
        
        team_id = 1
        for league, league_teams in teams_by_league.items():
            for team_name in league_teams:
                teams.append({
                    "id": team_id,
                    "name": team_name,
                    "league": league,
                    "country": _get_country_by_league(league)
                })
                team_id += 1
        
        # Добавляем дополнительные популярные команды
        additional_teams = [
            {"name": "Manchester United", "league": "Premier League", "country": "England"},
            {"name": "Tottenham", "league": "Premier League", "country": "England"},
            {"name": "Leicester City", "league": "Premier League", "country": "England"},
            {"name": "West Ham United", "league": "Premier League", "country": "England"},
            {"name": "AC Milan", "league": "Serie A", "country": "Italy"},
            {"name": "Roma", "league": "Serie A", "country": "Italy"},
            {"name": "Lazio", "league": "Serie A", "country": "Italy"},
            {"name": "Borussia Dortmund", "league": "Bundesliga", "country": "Germany"},
            {"name": "RB Leipzig", "league": "Bundesliga", "country": "Germany"},
            {"name": "Lyon", "league": "Ligue 1", "country": "France"},
            {"name": "Lille", "league": "Ligue 1", "country": "France"},
            {"name": "Sevilla", "league": "La Liga", "country": "Spain"},
            {"name": "Real Sociedad", "league": "La Liga", "country": "Spain"},
            {"name": "Valencia", "league": "La Liga", "country": "Spain"},
            {"name": "Porto", "league": "Primeira Liga", "country": "Portugal"},
            {"name": "Sporting CP", "league": "Primeira Liga", "country": "Portugal"},
            {"name": "Feyenoord", "league": "Eredivisie", "country": "Netherlands"},
            {"name": "AZ Alkmaar", "league": "Eredivisie", "country": "Netherlands"},
            {"name": "Celtic", "league": "Scottish Premiership", "country": "Scotland"},
            {"name": "Rangers", "league": "Scottish Premiership", "country": "Scotland"}
        ]
        
        for team_data in additional_teams:
            teams.append({
                "id": team_id,
                "name": team_data["name"],
                "league": team_data["league"],
                "country": team_data["country"]
            })
            team_id += 1
        
        return teams
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching teams: {str(e)}")

@router.get("/champions-league", response_model=List[Dict])
async def get_champions_league_teams():
    """
    Получает только команды Лиги Чемпионов
    """
    try:
        teams = []
        teams_by_league = cl_filter.get_champions_league_teams_by_league()
        
        team_id = 1
        for league, league_teams in teams_by_league.items():
            for team_name in league_teams:
                teams.append({
                    "id": team_id,
                    "name": team_name,
                    "league": league,
                    "country": _get_country_by_league(league)
                })
                team_id += 1
        
        return teams
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching Champions League teams: {str(e)}")

@router.get("/search/{query}")
async def search_teams(query: str):
    """
    Поиск команд по названию
    """
    try:
        all_teams = await get_teams()
        query_lower = query.lower()
        
        filtered_teams = [
            team for team in all_teams
            if (query_lower in team["name"].lower() or 
                query_lower in team["league"].lower() or 
                query_lower in team["country"].lower())
        ]
        
        return filtered_teams[:20]  # Ограничиваем до 20 результатов
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching teams: {str(e)}")

def _get_country_by_league(league: str) -> str:
    """
    Возвращает страну по лиге
    """
    league_country_map = {
        "Premier League": "England",
        "La Liga": "Spain", 
        "Serie A": "Italy",
        "Bundesliga": "Germany",
        "Ligue 1": "France",
        "Primeira Liga": "Portugal",
        "Eredivisie": "Netherlands",
        "Scottish Premiership": "Scotland",
        "Other": "Various"
    }
    
    return league_country_map.get(league, "Unknown")
