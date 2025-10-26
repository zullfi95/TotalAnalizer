#!/usr/bin/env python3
"""
Эндпоинты для расширенных футбольных данных
"""

from fastapi import APIRouter, HTTPException, Query, Depends
from typing import Optional, List, Dict
import asyncio
from services.real_football_api import RealFootballAPIService
from database import get_db
from models import Team
from sqlalchemy.orm import Session

router = APIRouter()

# Создаем экземпляр сервиса
api_service = RealFootballAPIService()

@router.get("/team-statistics/{team_name}")
async def get_team_statistics(
    team_name: str,
    season: int = Query(2024, description="Сезон для статистики"),
    db: Session = Depends(get_db)
):
    """Получить статистику команды"""
    try:
        # Находим команду в БД
        team = db.query(Team).filter(Team.name.ilike(f"%{team_name}%")).first()
        if not team:
            raise HTTPException(status_code=404, detail=f"Команда {team_name} не найдена")
        
        # Получаем статистику от API
        statistics = await api_service.get_team_statistics(team.id, 39, season)  # 39 = Premier League
        
        if not statistics:
            return {
                "team_name": team_name,
                "season": season,
                "message": "Статистика недоступна",
                "statistics": None
            }
        
        return {
            "team_name": team_name,
            "season": season,
            "statistics": statistics
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения статистики команды: {str(e)}")

@router.get("/league-standings/{league_code}")
async def get_league_standings(league_code: str):
    """Получить таблицу лиги"""
    try:
        # Преобразуем league_code в league_id
        league_mapping = {
            'PL': 39,  # Premier League
            'PD': 140,  # La Liga
            'SA': 135,  # Serie A
            'BL1': 78,  # Bundesliga
            'FL1': 61   # Ligue 1
        }
        league_id = league_mapping.get(league_code, 39)
        
        standings = await api_service.get_league_standings(league_id, 2025)
        
        if not standings:
            raise HTTPException(status_code=404, detail=f"Таблица лиги {league_code} не найдена")
        
        return standings
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения таблицы лиги: {str(e)}")

@router.get("/league-scorers/{league_code}")
async def get_league_scorers(league_code: str):
    """Получить лучших бомбардиров лиги"""
    try:
        # Этот метод пока не реализован в api_service
        # Возвращаем заглушку
        return {
            "league_code": league_code,
            "message": "Список бомбардиров пока недоступен",
            "scorers": []
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения бомбардиров: {str(e)}")

@router.get("/team-injuries/{team_name}")
async def get_team_injuries(team_name: str, db: Session = Depends(get_db)):
    """Получить информацию о травмах игроков команды"""
    try:
        # Находим команду в БД
        team = db.query(Team).filter(Team.name.ilike(f"%{team_name}%")).first()
        if not team:
            raise HTTPException(status_code=404, detail=f"Команда {team_name} не найдена")
        
        # Получаем травмы от API
        injuries = await api_service.get_team_injuries(team.id)
        
        if injuries is None:
            return {
                "team_name": team_name,
                "message": "Информация о травмах недоступна",
                "injuries": [],
                "total_injuries": 0
            }
        
        return {
            "team_name": team_name,
            "injuries": injuries,
            "total_injuries": len(injuries)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения травм: {str(e)}")

@router.get("/team-form/{team_name}")
async def get_team_form(
    team_name: str,
    last_matches: int = Query(5, description="Количество последних матчей", ge=1, le=10)
):
    """Получить форму команды (последние матчи)"""
    try:
        # Этот метод пока не реализован в api_service
        # Возвращаем заглушку
        return {
            "team_name": team_name,
            "message": "Форма команды пока недоступна",
            "last_matches": last_matches,
            "form": []
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения формы команды: {str(e)}")

@router.get("/comprehensive-team-data/{team_name}")
async def get_comprehensive_team_data(
    team_name: str,
    season: int = Query(2024, description="Сезон для данных"),
    last_matches: int = Query(5, description="Количество последних матчей", ge=1, le=10),
    db: Session = Depends(get_db)
):
    """Получить комплексные данные о команде (статистика + форма + травмы)"""
    try:
        # Находим команду в БД
        team = db.query(Team).filter(Team.name.ilike(f"%{team_name}%")).first()
        if not team:
            raise HTTPException(status_code=404, detail=f"Команда {team_name} не найдена")
        
        # Получаем статистику и травмы параллельно
        statistics_task = api_service.get_team_statistics(team.id, 39, season)  # 39 = PL
        injuries_task = api_service.get_team_injuries(team.id)
        
        statistics, injuries = await asyncio.gather(
            statistics_task,
            injuries_task,
            return_exceptions=True
        )
        
        # Обрабатываем результаты
        result = {
            "team_name": team_name,
            "season": season,
            "statistics": statistics if not isinstance(statistics, Exception) else None,
            "injuries": injuries if not isinstance(injuries, Exception) else [],
            "total_injuries": len(injuries) if not isinstance(injuries, Exception) else 0
        }
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения данных команды: {str(e)}")

@router.get("/available-leagues")
async def get_available_leagues():
    """Получить список доступных лиг"""
    return {
        "leagues": [
            {"code": "PL", "name": "Premier League", "country": "England"},
            {"code": "PD", "name": "La Liga", "country": "Spain"},
            {"code": "SA", "name": "Serie A", "country": "Italy"},
            {"code": "BL1", "name": "Bundesliga", "country": "Germany"},
            {"code": "FL1", "name": "Ligue 1", "country": "France"}
        ]
    }
