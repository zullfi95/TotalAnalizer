"""
Улучшенный роутер прогнозов с оптимизацией и очередью
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, Body
from sqlalchemy.orm import Session
from typing import Dict, Optional, List
from datetime import datetime
import asyncio
from pydantic import BaseModel
from sqlalchemy import desc

from database import get_db
from services.ml_service import MLModelService
from services.gpt_service import GPTAnalysisService
from services.enhanced_api_service import enhanced_api_service
from services.cache_service import cache_service
from services.queue_service import queue_service, QueueTask, Priority
from models import Match, XGBoostPrediction, GptAnalysis, Team

router = APIRouter(prefix="/api/enhanced-predictions", tags=["enhanced-predictions"])

# Pydantic модели
class PredictionRequest(BaseModel):
    home_team: str
    away_team: str
    venue: Optional[str] = None
    include_weather: bool = True
    include_odds: bool = True
    include_injuries: bool = True

class OptimizedPredictionRequest(BaseModel):
    home_team: str
    away_team: str
    venue: Optional[str] = None
    priority: str = "normal"

# Сервисы
ml_service = MLModelService()
gpt_service = GPTAnalysisService()

@router.post("/create-optimized")
async def create_optimized_prediction(
    request: OptimizedPredictionRequest
):
    """
    Создает оптимизированный прогноз с использованием всех улучшений
    """
    try:
        # Извлекаем данные из запроса
        home_team = request.home_team
        away_team = request.away_team
        venue = request.venue
        priority = request.priority
        
        if not home_team or not away_team:
            raise HTTPException(status_code=400, detail="home_team и away_team обязательны")
        
        # Определяем приоритет
        priority_map = {
            "low": Priority.LOW,
            "normal": Priority.NORMAL,
            "high": Priority.HIGH,
            "urgent": Priority.URGENT
        }
        task_priority = priority_map.get(priority, Priority.NORMAL)
        
        # Создаем задачу для очереди
        task = QueueTask(
            id=f"{home_team}_{away_team}_{int(datetime.now().timestamp())}",
            task_type="prediction",
            priority=task_priority,
            data={
                "home_team": home_team,
                "away_team": away_team,
                "venue": venue
            }
        )
        
        # Добавляем в очередь
        task_id = await queue_service.add_task(task)
        
        # Если высокий приоритет, ждем результат
        if task_priority in [Priority.HIGH, Priority.URGENT]:
            # Ждем выполнения задачи
            for _ in range(30):  # Максимум 30 секунд
                result = queue_service.get_task_result(task_id)
                if result:
                    return {
                        "success": True,
                        "task_id": task_id,
                        "result": result,
                        "processed_immediately": True
                    }
                await asyncio.sleep(1)
            
            return {
                "success": True,
                "task_id": task_id,
                "message": "Задача добавлена в очередь с высоким приоритетом",
                "status": "processing"
            }
        else:
            # Для обычных задач возвращаем ID
            return {
                "success": True,
                "task_id": task_id,
                "message": "Задача добавлена в очередь",
                "status": "queued"
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка создания прогноза: {str(e)}")

@router.get("/task/{task_id}")
async def get_task_result(task_id: str):
    """
    Получает результат задачи по ID
    """
    result = queue_service.get_task_result(task_id)
    if not result:
        raise HTTPException(status_code=404, detail="Задача не найдена или еще не выполнена")
    
    return {
        "task_id": task_id,
        "result": result
    }

@router.post("/create-comprehensive")
async def create_comprehensive_prediction(
    request: PredictionRequest
):
    """
    Создает комплексный прогноз с максимальным количеством данных
    """
    try:
        # Извлекаем данные из запроса
        home_team = request.home_team
        away_team = request.away_team
        venue = request.venue
        include_weather = request.include_weather
        include_odds = request.include_odds
        include_injuries = request.include_injuries
        
        if not home_team or not away_team:
            raise HTTPException(status_code=400, detail="home_team и away_team обязательны")
        
        print(f"🔍 Создаем комплексный прогноз для {home_team} vs {away_team}")
        
        # 1. XGBoost прогноз
        print("🤖 Получаем XGBoost прогноз...")
        xgboost_prediction = ml_service.predict_match_outcome(home_team, away_team)
        
        # 2. Собираем расширенный контекст
        print("📊 Собираем расширенный контекст...")
        enhanced_context = await enhanced_api_service.get_match_context(home_team, away_team, venue)
        
        # 3. Собираем базовый контекст
        print("📈 Собираем базовый контекст...")
        basic_context = await gpt_service.gather_comprehensive_match_context(home_team, away_team)
        
        # 4. Объединяем контексты
        full_context = {
            **basic_context,
            **enhanced_context,
            'analysis_type': 'comprehensive',
            'data_collection_timestamp': datetime.now().isoformat()
        }
        
        # 5. GPT анализ с оптимизацией
        print("🧠 Выполняем GPT анализ...")
        gpt_analysis = await gpt_service.analyze_match_optimized(
            home_team, away_team, xgboost_prediction, full_context
        )
        
        # 6. Сохраняем GPT анализ в БД
        # Находим матч в БД, чтобы связать с ним анализ
        db = next(get_db())
        db_match = db.query(Match).filter(
            Match.home_team.has(Team.name == home_team),
            Match.away_team.has(Team.name == away_team)
        ).order_by(desc(Match.match_date)).first()

        if db_match:
            existing_analysis = db.query(GptAnalysis).filter(GptAnalysis.match_id == db_match.id).first()
            if not existing_analysis:
                new_analysis = GptAnalysis(
                    match_id=db_match.id,
                    predicted_outcome=gpt_analysis.get("predicted_outcome"),
                    confidence_score=gpt_analysis.get("confidence_score"),
                    suggested_score=gpt_analysis.get("suggested_score"),
                    summary=gpt_analysis.get("summary"),
                    key_factors=gpt_analysis.get("key_factors"),
                    model_agreement=gpt_analysis.get("model_agreement"),
                    reasoning=gpt_analysis.get("reasoning"),
                    full_response=gpt_analysis
                )
                db.add(new_analysis)
                db.commit()
                print(f"✅ GPT анализ для матча {db_match.id} сохранен в БД.")
        
        # 7. Создаем финальный результат
        result = {
            "success": True,
            "home_team": home_team,
            "away_team": away_team,
            "venue": venue,
            "analysis": {
                "xgboost_prediction": xgboost_prediction,
                "gpt_analysis": gpt_analysis,
                "enhanced_context": enhanced_context,
                "basic_context": basic_context
            },
            "metadata": {
                "analysis_type": "comprehensive",
                "data_sources": list(set(
                    basic_context.get('data_sources', []) + 
                    enhanced_context.get('data_sources', [])
                )),
                "processing_time": datetime.now().isoformat(),
                "cache_stats": cache_service.get_stats()
            }
        }
        
        print(f"✅ Комплексный прогноз создан для {home_team} vs {away_team}")
        return result
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Ошибка создания комплексного прогноза: {str(e)}")

@router.get("/queue/stats")
async def get_queue_stats():
    """
    Получает статистику очереди
    """
    return {
        "queue_stats": queue_service.get_stats(),
        "cache_stats": cache_service.get_stats()
    }

@router.post("/queue/start")
async def start_queue():
    """
    Запускает обработчик очереди
    """
    await queue_service.start()
    return {"message": "Очередь запущена"}

@router.post("/queue/stop")
async def stop_queue():
    """
    Останавливает обработчик очереди
    """
    await queue_service.stop()
    return {"message": "Очередь остановлена"}

@router.post("/cache/cleanup")
async def cleanup_cache():
    """
    Очищает истекшие кэши
    """
    await cache_service.cleanup_expired()
    return {"message": "Очистка кэша завершена"}

@router.post("/cache/invalidate")
async def invalidate_cache(data_type: str, identifier: str = None):
    """
    Инвалидирует кэш
    """
    await cache_service.invalidate(data_type, identifier)
    return {"message": f"Кэш {data_type} инвалидирован"}

@router.post("/warmup")
async def warmup_cache(teams: List[str]):
    """
    Прогревает кэш для популярных команд
    """
    await cache_service.warmup_cache(teams)
    return {"message": f"Кэш прогрет для {len(teams)} команд"}

@router.get("/health")
async def health_check():
    """
    Проверяет состояние всех сервисов
    """
    return {
        "status": "healthy",
        "services": {
            "ml_service": ml_service.get_model_info(),
            "gpt_service": gpt_service.get_service_status(),
            "cache_service": cache_service.get_stats(),
            "queue_service": queue_service.get_stats()
        },
        "timestamp": datetime.now().isoformat()
    }
