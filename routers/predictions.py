"""
Predictions API Router
Эндпоинты для полного цикла предсказаний (XGBoost + GPT)
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Dict, Optional
from datetime import datetime

from database import get_db
from services.ml_service import MLModelService
from services.gpt_service import GPTAnalysisService
from services.football_api import FootballAPIService
from models import Match, XGBoostPrediction, GptAnalysis, Team, League
from services.real_football_api import RealFootballAPIService

router = APIRouter(tags=["predictions"])

# Pydantic model for the request body
class PredictSingleRequest(BaseModel):
    api_match_id: str
    home_team_name: str
    away_team_name: str
    league: Optional[str] = "Unknown"

# Сервисы
ml_service = MLModelService()
gpt_service = GPTAnalysisService()
football_api = FootballAPIService()

@router.post("/{match_id}/full")
async def create_full_prediction(match_id: str, db: Session = Depends(get_db)):
    """
    Создает полное предсказание: XGBoost + GPT анализ
    """
    try:
        # Парсим match_id для получения информации о матче
        if match_id.startswith("fd_") or match_id.startswith("as_"):
            # Это внешний ID, нужно получить данные из API
            # В реальной реализации здесь будет вызов API
            home_team = "Manchester United"  # Заглушка
            away_team = "Liverpool"          # Заглушка
            league = "PL"
        else:
            # Ищем в базе данных
            match = db.query(Match).filter(Match.api_match_id == match_id).first()
            if not match:
                raise HTTPException(status_code=404, detail="Match not found")
            
            home_team = match.home_team.name if match.home_team else "Unknown"
            away_team = match.away_team.name if match.away_team else "Unknown"
            league = match.league

        # Шаг 1: Получаем предсказание от XGBoost
        print(f"Getting XGBoost prediction for {home_team} vs {away_team}...")
        xgboost_prediction = ml_service.predict_match_outcome(home_team, away_team)
        
        # Шаг 2: Собираем дополнительный контекст для GPT
        print(f"Gathering match context...")
        match_context = await gpt_service.gather_comprehensive_match_context(home_team, away_team, league)
        
        # Шаг 3: Получаем анализ от GPT
        print(f"🧠 Getting GPT analysis...")
        gpt_analysis = gpt_service.analyze_match(
            home_team=home_team,
            away_team=away_team,
            xgboost_prediction=xgboost_prediction,
            match_context=match_context
        )
        
        # Шаг 4: Сохраняем результаты в базу данных (если матч найден)
        # TODO: Implement database saving logic
        
        # Возвращаем полный результат
        return {
            "success": True,
            "match_id": match_id,
            "home_team": home_team,
            "away_team": away_team,
            "league": league,
            "analysis": {
                "xgboost_prediction": xgboost_prediction,
                "gpt_analysis": gpt_analysis,
                "match_context": match_context
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Full prediction error: {str(e)}")

@router.get("/{match_id}/status")
async def get_prediction_status(match_id: str, db: Session = Depends(get_db)):
    """
    Получает статус предсказаний для матча
    """
    # Проверяем наличие предсказаний в базе
    match = db.query(Match).filter(Match.api_match_id == match_id).first()
    
    if not match:
        return {
            "match_id": match_id,
            "exists_in_db": False,
            "xgboost_prediction_exists": False,
            "gpt_prediction_exists": False,
            "last_updated": None
        }
    
    # Проверяем наличие предсказаний
    xgboost_pred = db.query(XGBoostPrediction).filter(
        XGBoostPrediction.match_id == match.id
    ).first()
    
    gpt_pred = db.query(GptAnalysis).filter(
        GptAnalysis.match_id == match.id
    ).first()
    
    return {
        "match_id": match_id,
        "exists_in_db": True,
        "home_team": match.home_team.name if match.home_team else "Unknown",
        "away_team": match.away_team.name if match.away_team else "Unknown",
        "xgboost_prediction_exists": bool(xgboost_pred),
        "gpt_prediction_exists": bool(gpt_pred),
        "last_updated": max(
            xgboost_pred.created_at if xgboost_pred else datetime.min,
            gpt_pred.created_at if gpt_pred else datetime.min
        ) if (xgboost_pred or gpt_pred) else None
    }

@router.post("/demo")
async def create_demo_prediction(home_team: str, away_team: str):
    """
    Создает демонстрационное предсказание для любых команд
    """
    try:
        print(f"Creating demo prediction for {home_team} vs {away_team}")
        
        # XGBoost предсказание
        xgboost_prediction = ml_service.predict_match_outcome(home_team, away_team)
        
        # Собираем реальный контекст от API
        print(f"🔍 Собираем данные для {home_team} vs {away_team}...")
        match_context = await gpt_service.gather_comprehensive_match_context(home_team, away_team)
        
        # GPT анализ
        gpt_analysis = gpt_service.analyze_match(
            home_team=home_team,
            away_team=away_team,
            xgboost_prediction=xgboost_prediction,
            match_context=match_context
        )
        
        return {
            "success": True,
            "demo": True,
            "home_team": home_team,
            "away_team": away_team,
            "analysis": {
                "xgboost_prediction": xgboost_prediction,
                "gpt_analysis": gpt_analysis,
                "demo_context": match_context
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Demo prediction error: {str(e)}")

async def _gather_match_context(home_team: str, away_team: str, league: str) -> Dict:
    """
    Собирает дополнительный контекст о матче для GPT анализа
    """
    try:
        # В реальной реализации здесь будут вызовы к football_api
        # Пока возвращаем заглушку
        
        context = {
            "home_team_form": await football_api.get_team_recent_form(home_team, league, 5),
            "away_team_form": await football_api.get_team_recent_form(away_team, league, 5),
            "head_to_head": await football_api.get_head_to_head(home_team, away_team, 10),
            "league": league,
            "context_source": "api" if football_api else "mock"
        }
        
        return context
        
    except Exception as e:
        print(f"Error gathering match context: {e}")
        return {
            "error": str(e),
            "context_source": "error"
        }

@router.get("/match/{match_id}/verify")
async def verify_match_data(match_id: int, db: Session = Depends(get_db)):
    """
    Проверить консистентность данных матча в базе
    """
    try:
        # Используем GPT сервис для проверки
        verification = gpt_service.verify_database_consistency(match_id, db)
        
        return verification
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Verification error: {str(e)}")

@router.get("/match/{match_id}/context")
async def get_match_context(match_id: int, db: Session = Depends(get_db)):
    """
    Получить полный контекст матча из базы данных
    """
    try:
        # Используем GPT сервис для получения контекста
        context = gpt_service.get_database_context(match_id, db)
        
        return context
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Context error: {str(e)}")

@router.post("/predict-single", summary="Создать GPT-анализ для одного матча")
async def create_single_prediction(request: PredictSingleRequest, db: Session = Depends(get_db)):
    """
    Создает и сохраняет GPT-анализ для одного матча.
    """
    try:
        home_team_name = request.home_team_name
        away_team_name = request.away_team_name
        league_name = request.league
        
        # Проверяем, есть ли уже анализ для этого матча
        match = db.query(Match).filter(Match.api_match_id == request.api_match_id).first()
        if match:
            existing_analysis = db.query(GptAnalysis).filter(GptAnalysis.match_id == match.id).first()
            if existing_analysis:
                return {"message": "Analysis already exists for this match.", "analysis": existing_analysis.to_dict()}

        # Получаем ID команд и лиги для сбора полного контекста
        api_service = RealFootballAPIService()
        home_team_obj = await api_service.get_team_by_name(home_team_name, db)
        away_team_obj = await api_service.get_team_by_name(away_team_name, db)
        league_obj = db.query(League).filter(League.name.ilike(f"%{league_name}%")).first()

        home_team_api_id = home_team_obj.api_id if home_team_obj else None
        away_team_api_id = away_team_obj.api_id if away_team_obj else None
        league_api_id = league_obj.api_id if league_obj else None

        # Шаг 1: Получаем предсказание от XGBoost (необходимо для контекста GPT)
        xgboost_prediction = ml_service.predict_match_outcome(home_team_name, away_team_name)
        
        # Шаг 2: Собираем дополнительный контекст для GPT, используя ID
        match_context = await gpt_service.gather_comprehensive_match_context(
            home_team=home_team_name,
            away_team=away_team_name,
            league=league_name,
            home_team_id=home_team_api_id,
            away_team_id=away_team_api_id,
            league_id=league_api_id
        )
        
        # Шаг 3: Получаем анализ от GPT
        gpt_analysis_dict = gpt_service.analyze_match(
            home_team=home_team_name,
            away_team=away_team_name,
            xgboost_prediction=xgboost_prediction,
            match_context=match_context
        )
        
        # Шаг 4: Сохраняем результат в базу данных
        if not match:
            # Определяем страну по лиге
            league_obj = db.query(League).filter(League.name.ilike(f"%{league_name}%")).first()
            team_country = league_obj.country if league_obj else "Unknown"

            # Если матча нет в базе, найдем или создадим команды
            home_team_obj = db.query(Team).filter(Team.name == home_team_name).first()
            if not home_team_obj:
                home_team_obj = Team(name=home_team_name, league=league_name, country=team_country)
                db.add(home_team_obj)
                db.flush()

            away_team_obj = db.query(Team).filter(Team.name == away_team_name).first()
            if not away_team_obj:
                away_team_obj = Team(name=away_team_name, league=league_name, country=team_country)
                db.add(away_team_obj)
                db.flush()

            # Создаем матч с ID команд
            match = Match(
                api_match_id=request.api_match_id,
                home_team_id=home_team_obj.id,
                away_team_id=away_team_obj.id,
                league=league_name,
                match_date=datetime.now() # Placeholder
            )
            db.add(match)
            db.flush() # Получаем ID матча

        new_analysis = GptAnalysis(
            match_id=match.id,
            summary=gpt_analysis_dict.get('summary', 'No summary available'), # Исправлено
            predicted_outcome=gpt_analysis_dict.get('predicted_outcome'),
            confidence_score=gpt_analysis_dict.get('confidence_score'),
            suggested_score=gpt_analysis_dict.get('suggested_score'),
            key_factors=gpt_analysis_dict.get('key_factors'),
            model_agreement=gpt_analysis_dict.get('model_agreement'),
            reasoning=gpt_analysis_dict.get('reasoning'),
            full_response=gpt_analysis_dict # Сохраняем весь ответ
        )
        db.add(new_analysis)
        db.commit()
        
        return {"success": True, "message": "GPT analysis created and saved.", "analysis": new_analysis.to_dict()}
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Single prediction error: {str(e)}")
