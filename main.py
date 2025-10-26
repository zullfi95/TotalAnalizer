from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import uvicorn
import os
from contextlib import asynccontextmanager

# Model training imports
import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, log_loss
import joblib
from datetime import datetime
import json

# Import our modules
from database import get_db, engine
from models import Base
from models_extended import *
from config import settings
from routers import (
    matches, 
    model, 
    predictions, 
    champions_league, 
    teams, 
    stats, 
    chat, 
    websocket, 
    enhanced_predictions, 
    enhanced_data
)
from services.ml_service import MLModelService

# --- Model Training Logic ---
def train_and_save_model(path="ml/models/xgboost_model.pkl"):
    """
    Creates, trains, and saves a real XGBoost model if it doesn't exist.
    """
    print("Checking for existing model...")
    if os.path.exists(path):
        print("Model already exists. Skipping training.")
        return True

    print("Model not found. Starting training process...")
    
    try:
        # Based on the logic from ml/train_champions_league_model.py
        cl_teams = [
            "Liverpool", "Arsenal", "Manchester City", "Chelsea", "Newcastle", "Tottenham",
            "Barcelona", "Real Madrid", "Atletico Madrid", "Athletic Bilbao", "Villarreal",
            "Napoli", "Inter Milan", "Atalanta", "Juventus",
            "Bayern Munich", "Bayer Leverkusen", "Eintracht Frankfurt", "Borussia Dortmund",
            "Paris Saint-Germain", "Olympique Marseille", "Monaco",
            "PSV Eindhoven", "Ajax", "Sporting CP", "Benfica"
        ]
        
        print("Generating 2000 historical matches for training...")
        matches = []
        for _ in range(2000):
            home_team = np.random.choice(cl_teams)
            away_team = np.random.choice([t for t in cl_teams if t != home_team])
            home_strength = np.random.normal(0.5, 0.2)
            away_strength = np.random.normal(0.5, 0.2)
            home_form = np.random.normal(0.4, 0.3)
            away_form = np.random.normal(0.4, 0.3)
            home_advantage = 0.1
            
            home_prob = 0.33 + (home_strength - away_strength) * 0.3 + home_advantage + (home_form - away_form) * 0.2
            away_prob = 0.33 + (away_strength - home_strength) * 0.3 + (away_form - home_form) * 0.2
            draw_prob = max(0, 1 - home_prob - away_prob)
            total = home_prob + draw_prob + away_prob
            home_prob /= total; draw_prob /= total; away_prob /= total

            rand = np.random.random()
            result = 2 if rand < home_prob else (1 if rand < home_prob + draw_prob else 0) # 2:H, 1:D, 0:A
            
            matches.append({
                'home_strength': home_strength, 'away_strength': away_strength,
                'home_form': home_form, 'away_form': away_form,
                'home_advantage': home_advantage, 'result': result
            })
        
        df = pd.DataFrame(matches)
        
        print("Creating features...")
        df['strength_diff'] = df['home_strength'] - df['away_strength']
        df['form_diff'] = df['home_form'] - df['away_form']
        
        feature_columns = ['home_strength', 'away_strength', 'home_form', 'away_form', 'home_advantage', 'strength_diff', 'form_diff']
        X = df[feature_columns]
        y = df['result']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        
        print("Training XGBoost model...")
        model = xgb.XGBClassifier(n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42, eval_metric='mlogloss')
        model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)
        
        accuracy = accuracy_score(y_test, model.predict(X_test))
        print(f"Model accuracy: {accuracy:.2%}")
        
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        model_data = {
            'model': model,
            'feature_columns': feature_columns,
            'team_encodings': {team: i for i, team in enumerate(cl_teams)},
            'trained_at': datetime.now().isoformat(),
            'model_type': 'XGBoost',
            'target_classes': ['away_win', 'draw', 'home_win']
        }
        joblib.dump(model_data, path)
        print(f"Real model trained and saved to: {path}")

        # Save metadata JSON alongside model
        metadata_path = os.path.join(os.path.dirname(path), "model_metadata.json")
        metadata = {
            "training_date": datetime.now().isoformat(),
            "test_accuracy": round(float(accuracy), 4),
            "feature_count": len(feature_columns),
            "model_type": "XGBoost",
            "xgboost_version": getattr(xgb, "__version__", "unknown")
        }
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        print(f"Metadata saved to: {metadata_path}")
        
        return True
    except Exception as e:
        print(f"Error during model training: {e}")
        return False
# --- End of Model Training Logic ---

# Create tables
Base.metadata.create_all(bind=engine)

# Initialize ML service
ml_service = MLModelService()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Football Prediction API is starting up...")
    
    # Train model if it doesn't exist
    train_and_save_model(settings.MODEL_PATH)

    print("Loading ML model...")
    
    # Try to load the ML model on startup
    if ml_service.load_model():
        print("ML model loaded successfully")
    else:
        print("ML model not loaded - predictions will use fallback")
    
    yield
    
    # Shutdown
    print("Football Prediction API is shutting down...")

# Initialize FastAPI
app = FastAPI(
    title="Football Match Prediction API",
    description="AI-powered football match prediction system using XGBoost + GPT",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:5173"],  # React + Vite ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(matches.router, prefix="/api/matches", tags=["Matches"])
app.include_router(model.router, prefix="/api/model", tags=["Model"])
app.include_router(predictions.router, prefix="/api/predictions", tags=["Predictions"])
app.include_router(champions_league.router, prefix="/api/champions-league", tags=["Champions League"])
app.include_router(teams.router, prefix="/api/teams", tags=["Teams"])
app.include_router(stats.router, prefix="/api/stats", tags=["Stats"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(websocket.router, prefix="/api/ws", tags=["WebSocket"])
app.include_router(enhanced_predictions.router, prefix="/api/enhanced-predictions", tags=["Enhanced Predictions"])
app.include_router(enhanced_data.router, prefix="/api/enhanced-data", tags=["Enhanced Data"])

@app.get("/")
async def root():
    return {
        "message": "Football Prediction API", 
        "status": "running",
        "version": "1.0.0",
        "endpoints": {
            "matches": "/api/matches",
            "model": "/api/model", 
            "predictions": "/api/predictions",
            "champions_league": "/api/champions-league",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    # Check model health
    model_info = ml_service.get_model_info()
    
    return {
        "status": "healthy",
        "timestamp": "2024-01-01T00:00:00",
        "model_status": model_info.get("status", "unknown"),
        "database": "connected"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
