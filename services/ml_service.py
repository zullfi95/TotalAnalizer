"""
Machine Learning Service
Загрузка и использование обученной XGBoost модели для предсказаний
"""

import pickle
import json
import os
import numpy as np
from typing import Dict, Optional
from datetime import datetime

class MLModelService:
    def __init__(self, model_path: str = "ml/models/xgboost_model.pkl", metadata_path: str = "ml/models/model_metadata.json"):
        self.model_path = model_path
        self.metadata_path = metadata_path
        self.model = None
        self.feature_columns = None
        self.metadata = None
        self.is_loaded = False
        
    def load_model(self) -> bool:
        """
        Загружает обученную модель и метаданные
        """
        try:
            # Загружаем модель
            if os.path.exists(self.model_path):
                with open(self.model_path, 'rb') as f:
                    model_data = pickle.load(f)
                    self.model = model_data['model']
                    self.feature_columns = model_data['feature_columns']
                print(f"Model loaded from {self.model_path}")
            else:
                print(f"Model file not found: {self.model_path}")
                return False
            
            # Загружаем метаданные
            if os.path.exists(self.metadata_path):
                with open(self.metadata_path, 'r') as f:
                    self.metadata = json.load(f)
                print(f"Metadata loaded from {self.metadata_path}")
            else:
                print(f"Metadata file not found: {self.metadata_path}")
                self.metadata = {"accuracy": "unknown"}
            
            self.is_loaded = True
            return True
            
        except Exception as e:
            print(f"Error loading model: {e}")
            return False
    
    def create_mock_features(self, home_team: str, away_team: str) -> Dict:
        """
        Создает заглушечные признаки для тестирования
        В реальной системе здесь будет вызов feature engineering модуля
        """
        if not self.feature_columns:
            return {}
        
        # Генерируем случайные признаки для демонстрации
        np.random.seed(hash(home_team + away_team) % 1000)  # Детерминированные "случайные" значения
        
        features = {}
        for col in self.feature_columns:
            if 'win_rate' in col or 'form_points' in col:
                features[col] = np.random.uniform(0, 1)
            elif 'goals' in col or 'avg' in col:
                features[col] = np.random.uniform(0, 3)
            elif 'diff' in col:
                features[col] = np.random.uniform(-2, 2)
            elif 'matches' in col or 'wins' in col or 'draws' in col or 'losses' in col:
                features[col] = np.random.randint(0, 10)
            elif 'encoded' in col or 'hash' in col:
                features[col] = np.random.randint(0, 100)
            else:
                features[col] = np.random.uniform(0, 1)
        
        return features
    
    def predict_match_outcome(self, home_team: str, away_team: str, features: Optional[Dict] = None) -> Dict:
        """
        Предсказывает исход матча с использованием XGBoost + GPT анализа
        """
        if not self.is_loaded:
            if not self.load_model():
                return {
                    "error": "Model not loaded",
                    "home_win_prob": 0.33,
                    "draw_prob": 0.33,
                    "away_win_prob": 0.34,
                    "predicted_outcome": "Unable to predict",
                    "confidence": 0.0,
                    "model_version": "unavailable"
                }
        
        try:
            # Если признаки не переданы, создаем заглушечные
            if features is None:
                features = self.create_mock_features(home_team, away_team)
            
            # Создаем массив признаков в правильном порядке
            feature_array = np.array([[features.get(col, 0) for col in self.feature_columns]])
            
            # Получаем вероятности от XGBoost модели
            probabilities = self.model.predict_proba(feature_array)[0]
            
            # Определяем наиболее вероятный исход
            outcomes = ["Home Win", "Draw", "Away Win"]
            predicted_outcome = outcomes[np.argmax(probabilities)]
            confidence = float(np.max(probabilities))
            
            # Создаем базовый результат XGBoost
            xgboost_result = {
                "home_win_prob": float(probabilities[0]),
                "draw_prob": float(probabilities[1]),
                "away_win_prob": float(probabilities[2]),
                "predicted_outcome": predicted_outcome,
                "confidence": confidence,
                "model_version": "xgboost"
            }
            
            # Добавляем GPT анализ (если доступен)
            try:
                from services.gpt_service import GPTAnalysisService
                gpt_service = GPTAnalysisService()
                
                if gpt_service.client:
                    print(f"🤖 Запускаем GPT анализ для {home_team} vs {away_team}")
                    gpt_analysis = gpt_service.analyze_match(
                        home_team, away_team, xgboost_result
                    )
                    
                    # Объединяем результаты
                    xgboost_result.update({
                        "gpt_analysis": gpt_analysis,
                        "expert_insights": gpt_analysis.get("summary", ""),
                        "key_factors": gpt_analysis.get("key_factors", []),
                        "final_recommendation": gpt_analysis.get("predicted_outcome", predicted_outcome),
                        "gpt_confidence": gpt_analysis.get("confidence_score", 0)
                    })
                    print(f"✅ GPT анализ завершен")
                else:
                    print(f"⚠️ GPT сервис недоступен, используем только XGBoost")
                    
            except Exception as e:
                print(f"❌ Ошибка GPT анализа: {e}")
                # Продолжаем без GPT
            
            return xgboost_result
            
        except Exception as e:
            print(f"Error during prediction: {e}")
            return {
                "error": str(e),
                "home_win_prob": 0.33,
                "draw_prob": 0.33,
                "away_win_prob": 0.34,
                "predicted_outcome": "Prediction failed",
                "confidence": 0.0,
                "model_version": "error"
            }
    
    def predict_match(self, home_team_id: int, away_team_id: int, db) -> Dict:
        """
        Предсказывает исход матча по ID команд
        """
        try:
            from models import Team, Match
            
            # Получаем команды из базы данных
            home_team = db.query(Team).filter(Team.id == home_team_id).first()
            away_team = db.query(Team).filter(Team.id == away_team_id).first()
            
            if not home_team or not away_team:
                return {
                    "error": "Team not found",
                    "home_win_prob": 0.33,
                    "draw_prob": 0.33,
                    "away_win_prob": 0.34,
                    "confidence": 0.0
                }
            
            # Используем существующий метод для предсказания
            result = self.predict_match_outcome(home_team.name, away_team.name)
            
            # Возвращаем результат в нужном формате
            return {
                "home_win_prob": result.get("home_win_prob", 0.33),
                "draw_prob": result.get("draw_prob", 0.33),
                "away_win_prob": result.get("away_win_prob", 0.34),
                "confidence": result.get("confidence", 0.5),
                "predicted_outcome": result.get("predicted_outcome", "Unknown"),
                "gpt_analysis": result.get("gpt_analysis"),
                "key_factors": result.get("key_factors", []),
                "expert_insights": result.get("expert_insights", ""),
                "model_version": result.get("model_version", "xgboost")
            }
            
        except Exception as e:
            print(f"Error in predict_match: {e}")
            return {
                "error": str(e),
                "home_win_prob": 0.33,
                "draw_prob": 0.33,
                "away_win_prob": 0.34,
                "confidence": 0.0
            }
    
    def create_prediction_for_match(self, match_id: int, db) -> Dict:
        """
        Создает прогноз для конкретного матча
        """
        try:
            from models import Match, XGBoostPrediction
            
            # Получаем матч
            match = db.query(Match).filter(Match.id == match_id).first()
            if not match:
                return {"error": "Match not found"}
            
            # Проверяем, есть ли уже прогноз
            existing_prediction = db.query(XGBoostPrediction).filter(
                XGBoostPrediction.match_id == match_id
            ).first()
            
            if existing_prediction:
                return {
                    "message": "Prediction already exists",
                    "prediction_id": existing_prediction.id,
                    "home_win_prob": float(existing_prediction.home_win_prob),
                    "draw_prob": float(existing_prediction.draw_prob),
                    "away_win_prob": float(existing_prediction.away_win_prob),
                    "confidence": float(existing_prediction.confidence_score)
                }
            
            # Создаем новый прогноз
            prediction_result = self.predict_match(match.home_team_id, match.away_team_id, db)
            
            if "error" in prediction_result:
                return prediction_result
            
            # Сохраняем прогноз в базу данных
            xgboost_prediction = XGBoostPrediction(
                match_id=match_id,
                home_win_prob=prediction_result["home_win_prob"],
                draw_prob=prediction_result["draw_prob"],
                away_win_prob=prediction_result["away_win_prob"],
                confidence_score=prediction_result["confidence"]
            )
            
            db.add(xgboost_prediction)
            db.commit()
            
            return {
                "message": "Prediction created successfully",
                "prediction_id": xgboost_prediction.id,
                "home_win_prob": prediction_result["home_win_prob"],
                "draw_prob": prediction_result["draw_prob"],
                "away_win_prob": prediction_result["away_win_prob"],
                "confidence": prediction_result["confidence"],
                "predicted_outcome": prediction_result.get("predicted_outcome"),
                "gpt_analysis": prediction_result.get("gpt_analysis"),
                "key_factors": prediction_result.get("key_factors", []),
                "expert_insights": prediction_result.get("expert_insights", "")
            }
            
        except Exception as e:
            print(f"Error creating prediction: {e}")
            db.rollback()
            return {"error": str(e)}
    
    def get_model_info(self) -> Dict:
        """
        Возвращает информацию о загруженной модели
        """
        if not self.is_loaded:
            return {"status": "not_loaded"}
        
        return {
            "status": "loaded",
            "model_path": self.model_path,
            "feature_count": len(self.feature_columns) if self.feature_columns else 0,
            "metadata": self.metadata or {},
            "loaded_at": datetime.now().isoformat()
        }
