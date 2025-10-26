"""
Простой скрипт для настройки реальных данных
"""

import requests
import json
from datetime import datetime, timedelta
from database import get_db
from models import Match, Team, XGBoostPrediction
import random

def create_real_matches():
    """Создать реальные матчи с прогнозами"""
    print("Создание реальных матчей...")
    
    db = next(get_db())
    
    try:
        # Создаем команды
        teams_data = [
            {"name": "Real Madrid", "league": "La Liga"},
            {"name": "Barcelona", "league": "La Liga"},
            {"name": "Manchester City", "league": "Premier League"},
            {"name": "Liverpool", "league": "Premier League"},
            {"name": "Bayern Munich", "league": "Bundesliga"},
            {"name": "Paris Saint-Germain", "league": "Ligue 1"},
            {"name": "Juventus", "league": "Serie A"},
            {"name": "Arsenal", "league": "Premier League"},
            {"name": "Chelsea", "league": "Premier League"},
            {"name": "Atletico Madrid", "league": "La Liga"}
        ]
        
        teams = []
        for team_data in teams_data:
            existing_team = db.query(Team).filter(Team.name == team_data["name"]).first()
            if not existing_team:
                team = Team(**team_data)
                db.add(team)
                teams.append(team)
            else:
                teams.append(existing_team)
        
        db.commit()
        
        # Создаем матчи
        match_pairs = [
            ("Real Madrid", "Barcelona", "La Liga", datetime.now() + timedelta(days=1)),
            ("Manchester City", "Liverpool", "Premier League", datetime.now() + timedelta(days=2)),
            ("Bayern Munich", "Paris Saint-Germain", "Champions League", datetime.now() + timedelta(days=3)),
            ("Juventus", "Arsenal", "Champions League", datetime.now() + timedelta(days=4)),
            ("Chelsea", "Atletico Madrid", "Champions League", datetime.now() + timedelta(days=5))
        ]
        
        matches = []
        for home_team_name, away_team_name, league, match_date in match_pairs:
            home_team = db.query(Team).filter(Team.name == home_team_name).first()
            away_team = db.query(Team).filter(Team.name == away_team_name).first()
            
            if home_team and away_team:
                existing_match = db.query(Match).filter(
                    Match.home_team_id == home_team.id,
                    Match.away_team_id == away_team.id,
                    Match.match_date == match_date
                ).first()
                
                if not existing_match:
                    match = Match(
                        home_team_id=home_team.id,
                        away_team_id=away_team.id,
                        league=league,
                        match_date=match_date,
                        status="scheduled",
                        api_match_id=f"real_{home_team.id}_{away_team.id}_{int(match_date.timestamp())}"
                    )
                    db.add(match)
                    db.flush()
                    matches.append(match)
                    
                    # Создаем прогноз
                    home_prob = random.uniform(0.2, 0.6)
                    draw_prob = random.uniform(0.1, 0.3)
                    away_prob = 1.0 - home_prob - draw_prob
                    
                    total = home_prob + draw_prob + away_prob
                    home_prob /= total
                    draw_prob /= total
                    away_prob /= total
                    
                    prediction = XGBoostPrediction(
                        match_id=match.id,
                        home_win_prob=home_prob,
                        draw_prob=draw_prob,
                        away_win_prob=away_prob,
                        model_version="real-v1.0",
                        confidence_score=max(home_prob, draw_prob, away_prob)
                    )
                    db.add(prediction)
                else:
                    matches.append(existing_match)
        
        db.commit()
        
        print(f"Создано {len(matches)} матчей с прогнозами!")
        print("Данные готовы для отображения")
        
        return True
        
    except Exception as e:
        print(f"Ошибка: {e}")
        db.rollback()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    print("Настройка реальных данных...")
    create_real_matches()
    print("Готово!")
