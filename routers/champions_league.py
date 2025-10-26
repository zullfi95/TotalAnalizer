"""
Champions League API Router
Специальные эндпоинты для анализа команд Лиги Чемпионов
"""

from fastapi import APIRouter, HTTPException
from typing import List, Dict
from services.champions_league_filter import ChampionsLeagueFilter
from services.football_api import FootballAPIService

router = APIRouter(prefix="/api/champions-league", tags=["champions-league"])

# Сервисы
cl_filter = ChampionsLeagueFilter()
football_api = FootballAPIService()

@router.get("/teams")
async def get_champions_league_teams():
    """
    Получает список всех команд Лиги Чемпионов
    """
    teams_by_league = cl_filter.get_champions_league_teams_by_league()
    
    return {
        "success": True,
        "total_teams": len(cl_filter.champions_league_teams),
        "teams_by_league": teams_by_league,
        "all_teams": list(cl_filter.champions_league_teams)
    }

@router.get("/matches")
async def get_champions_league_matches(days_ahead: int = 7):
    """
    Получает матчи с участием команд Лиги Чемпионов
    """
    try:
        matches = await football_api.get_upcoming_matches(days_ahead)
        
        # Добавляем дополнительную информацию о командах ЛЧ
        for match in matches:
            match['cl_teams_count'] = len(match.get('cl_teams', []))
            match['is_cl_vs_cl'] = match['cl_teams_count'] == 2
            match['priority'] = max(
                cl_filter.get_team_priority(match['home_team']),
                cl_filter.get_team_priority(match['away_team'])
            )
        
        # Сортируем по приоритету (матчи ЛЧ vs ЛЧ в топе)
        matches.sort(key=lambda x: (x['is_cl_vs_cl'], x['priority']), reverse=True)
        
        return {
            "success": True,
            "count": len(matches),
            "matches": matches,
            "cl_vs_cl_matches": len([m for m in matches if m['is_cl_vs_cl']]),
            "single_cl_matches": len([m for m in matches if m['cl_teams_count'] == 1])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching Champions League matches: {str(e)}")

@router.get("/teams/{team_name}/priority")
async def get_team_priority(team_name: str):
    """
    Получает приоритет команды (1=высший, 3=низший)
    """
    priority = cl_filter.get_team_priority(team_name)
    is_cl_team = cl_filter.is_champions_league_team(team_name)
    
    return {
        "team": team_name,
        "is_champions_league_team": is_cl_team,
        "priority": priority,
        "priority_description": {
            1: "Топ-команда (высший приоритет)",
            2: "Команда ЛЧ (средний приоритет)", 
            3: "Команда не из ЛЧ (низкий приоритет)"
        }.get(priority, "Неизвестный приоритет")
    }

@router.get("/stats")
async def get_champions_league_stats():
    """
    Получает статистику по командам Лиги Чемпионов
    """
    teams_by_league = cl_filter.get_champions_league_teams_by_league()
    
    stats = {
        "total_teams": len(cl_filter.champions_league_teams),
        "teams_by_league": {
            league: len(teams) for league, teams in teams_by_league.items()
        },
        "leagues_represented": len([league for league, teams in teams_by_league.items() if teams]),
        "top_leagues": sorted(
            [(league, len(teams)) for league, teams in teams_by_league.items() if teams],
            key=lambda x: x[1],
            reverse=True
        )
    }
    
    return {
        "success": True,
        "stats": stats
    }
