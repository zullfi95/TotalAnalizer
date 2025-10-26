import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from sqlalchemy.orm import Session
from database import get_db, engine
from models import Base, League
import models_extended # Импортируем, чтобы зарегистрировать модели

# Данные для заполнения
leagues_data = [
    {"name": "Champions League", "country": "Europe", "api_id": 2},
    {"name": "Europa League", "country": "Europe", "api_id": 3},
    {"name": "Premier League", "country": "England", "api_id": 39},
    {"name": "La Liga", "country": "Spain", "api_id": 140},
    {"name": "Serie A", "country": "Italy", "api_id": 135},
    {"name": "Bundesliga", "country": "Germany", "api_id": 78},
    {"name": "Ligue 1", "country": "France", "api_id": 61},
    {"name": "Brasileirão Série A", "country": "Brazil", "api_id": 71},
    {"name": "Argentine Primera División", "country": "Argentina", "api_id": 128},
    {"name": "South African Premier Division", "country": "South Africa", "api_id": 288}
]

def populate_leagues():
    """Заполняет таблицу лиг"""
    db: Session = next(get_db())
    
    try:
        print("Populating leagues table...")
        for league_data in leagues_data:
            # Проверяем, существует ли уже лига с таким api_id
            exists = db.query(League).filter(League.api_id == league_data["api_id"]).first()
            if not exists:
                league = League(**league_data)
                db.add(league)
                print(f"Added league: {league_data['name']}")
        
        db.commit()
        print("Leagues table populated successfully.")
        
    except Exception as e:
        print(f"Error populating leagues: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    # Создаем таблицы, если их нет
    Base.metadata.create_all(bind=engine)
    populate_leagues()
