"""
Stats API Router
Эндпоинты для работы со статистикой
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Dict
import asyncio
from datetime import datetime

from database import get_db
from models import Match, Team, League, GptAnalysis, XGBoostPrediction, PredictionAccuracy
from services.real_football_api import RealFootballAPIService

router = APIRouter(tags=["Statistics"])

@router.get("/overall", summary="Получить общую статистику")
async def get_overall_stats(db: Session = Depends(get_db)) -> Dict:
    """
    Возвращает общую статистику по системе в формате, совместимом с фронтендом.
    """
    try:
        total_matches = db.query(Match).count()
        upcoming_matches = db.query(Match).filter(Match.match_date > datetime.now()).count()
        xgboost_predictions = db.query(XGBoostPrediction).count()
        gpt_predictions = db.query(GptAnalysis).count()
        total_teams = db.query(Team).count()
        leagues_count = db.query(League).count()

        # Расчет точности (оставляем как есть, но будем использовать в predictions_stats)
        correct_xgboost = db.query(PredictionAccuracy).filter(PredictionAccuracy.xgboost_correct == True).count()
        total_accuracy_records = db.query(PredictionAccuracy).count()
        accuracy_percentage = (correct_xgboost / total_accuracy_records) * 100 if total_accuracy_records > 0 else 0

        # Формируем структуру, которую ожидает фронтенд
        return {
            "overall_stats": {
                "total_matches": total_matches,
                "upcoming_matches": upcoming_matches,
                "predictions_made": xgboost_predictions + gpt_predictions,
                "total_teams": total_teams,
                "leagues_count": leagues_count
            },
            "predictions_stats": {
                "accuracy_percentage": round(accuracy_percentage, 2),
                "correct_predictions": correct_xgboost,
                "total_predictions": total_accuracy_records,
                "accuracy_trend": 0, # Заглушка, т.к. нет данных для тренда
                "monthly_accuracy": [] # Заглушка, т.к. нет данных по месяцам
            }
        }
    except Exception as e:
        # В случае ошибки возвращаем структуру с нулевыми значениями, чтобы фронтенд не падал
        return {
            "overall_stats": {"total_matches": 0, "upcoming_matches": 0, "predictions_made": 0, "total_teams": 0, "leagues_count": 0},
            "predictions_stats": {"accuracy_percentage": 0, "correct_predictions": 0, "total_predictions": 0, "accuracy_trend": 0, "monthly_accuracy": []},
            "error": str(e)
        }

@router.get("/teams/{team_id}", summary="Получить полную информацию по команде")
async def get_team_stats(team_id: int, db: Session = Depends(get_db)):
    """
    Возвращает полную информацию по команде:
    - Статистика из API
    - Травмы из API
    - Последние матчи из БД с прогнозами
    """
    # 1. Получаем информацию о команде из нашей БД
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    # 2. Получаем последние 10 матчей команды из нашей БД
    matches = db.query(Match).filter(
        or_(Match.home_team_id == team_id, Match.away_team_id == team_id)
    ).order_by(Match.match_date.desc()).limit(10).all()

    matches_with_analysis = [m.to_dict() for m in matches]

    # 3. Параллельно запрашиваем данные из внешнего API
    api_service = RealFootballAPIService()
    stats = None
    injuries = None

    if team.api_id:
        try:
            team_api_id_int = int(team.api_id)
            
            # Находим ID лиги для запроса статистики
            league = db.query(League).filter(League.name == team.league).first()
            league_api_id = league.api_id if league else None

            stats_task = asyncio.sleep(0, result=None)
            if league_api_id:
                # Используем актуальный сезон
                stats_task = api_service.get_team_statistics(team_api_id_int, league_api_id, season=2025)

            injuries_task = api_service.get_team_injuries(team_api_id_int)
            
            results = await asyncio.gather(stats_task, injuries_task, return_exceptions=True)
            
            stats = results[0] if not isinstance(results[0], Exception) else {"error": str(results[0])}
            injuries = results[1] if not isinstance(results[1], Exception) else {"error": str(results[1])}

        except (ValueError, TypeError):
             error_msg = "Invalid team.api_id format"
             stats = {"error": error_msg}
             injuries = {"error": error_msg}
        except Exception as e:
            stats = {"error": str(e)}
            injuries = {"error": str(e)}

    # 4. Собираем все в один ответ
    return {
        "team_info": {
            "id": team.id,
            "name": team.name,
            "country": team.country,
            "league": team.league,
            "api_id": team.api_id
        },
        "api_stats": stats,
        "injuries": injuries,
        "recent_matches": matches_with_analysis
    }

@router.get("/teams/{team_id}/summary")
async def get_team_summary(team_id: int, db: Session = Depends(get_db)):
    """Получить краткую статистику команды"""
    try:
        stats_service = StatsService(db)
        return stats_service.get_team_stats_summary(team_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting team summary: {str(e)}")
