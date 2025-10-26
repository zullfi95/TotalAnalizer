"""
Model API Router
Эндпоинты для работы с ML моделью
"""

from fastapi import APIRouter, HTTPException
from typing import Dict

from services.ml_service import MLModelService

router = APIRouter(prefix="/api/model", tags=["model"])

# Сервис модели
ml_service = MLModelService()

@router.get("/info")
async def get_model_info():
    """
    Получает информацию о загруженной ML модели
    """
    return ml_service.get_model_info()

@router.post("/load")
async def load_model():
    """
    Загружает ML модель (если еще не загружена)
    """
    try:
        success = ml_service.load_model()
        if success:
            return {
                "success": True,
                "message": "Model loaded successfully",
                "model_info": ml_service.get_model_info()
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to load model")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading model: {str(e)}")

@router.post("/predict")
async def predict_custom_match(home_team: str, away_team: str):
    """
    Делает предсказание для произвольного матча (по названиям команд)
    """
    try:
        prediction = ml_service.predict_match_outcome(home_team, away_team)
        
        return {
            "success": True,
            "home_team": home_team,
            "away_team": away_team,
            "prediction": prediction
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

@router.get("/health")
async def model_health_check():
    """
    Проверяет состояние ML модели
    """
    info = ml_service.get_model_info()
    
    if info.get("status") == "loaded":
        return {
            "status": "healthy",
            "model_loaded": True,
            "details": info
        }
    else:
        return {
            "status": "unhealthy",
            "model_loaded": False,
            "message": "Model not loaded"
        }
