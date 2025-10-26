"""
Stats Service
Сервис для работы со статистикой команд и матчей
"""

from sqlalchemy.orm import Session
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from models import Team, Match, XGBoostPrediction, PredictionAccuracy


class StatsService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_overall_stats(self) -> Dict:
        """Получить общую статистику системы"""
        total_matches = self.db.query(Match).count()
        upcoming_matches = self.db.query(Match).filter(
            Match.status == 'scheduled'
        ).count()
        completed_matches = self.db.query(Match).filter(
            Match.status == 'finished'
        ).count()
        
        predictions_count = self.db.query(XGBoostPrediction).count()
        
        # Точность прогнозов
        accuracy_records_count = self.db.query(PredictionAccuracy).count()
        correct_predictions = self.db.query(PredictionAccuracy).filter(
            PredictionAccuracy.xgboost_correct == True
        ).count()
        accuracy = (correct_predictions / accuracy_records_count * 100) if accuracy_records_count > 0 else 0
        
        # Статистика за последние 7 дней
        last_7_days = datetime.now() - timedelta(days=7)
        recent_accuracy_records_count = self.db.query(PredictionAccuracy).filter(
            PredictionAccuracy.created_at >= last_7_days
        ).count()
        recent_correct = self.db.query(PredictionAccuracy).filter(
            PredictionAccuracy.created_at >= last_7_days,
            PredictionAccuracy.xgboost_correct == True
        ).count()
        recent_accuracy = (recent_correct / recent_accuracy_records_count * 100) if recent_accuracy_records_count > 0 else 0
        
        return {
            "overall_stats": {
                "total_matches": total_matches,
                "upcoming_matches": upcoming_matches,
                "live_matches": 0,  # Нет live матчей
                "completed_matches": completed_matches,
                "predictions_made": predictions_count
            },
            "predictions_stats": {
                "total_predictions": accuracy_records_count,
                "correct_predictions": correct_predictions,
                "accuracy_percentage": round(accuracy, 2)
            },
            "recent_performance": {
                "last_7_days_predictions": recent_accuracy_records_count,
                "last_7_days_accuracy": round(recent_accuracy, 2)
            }
        }
    
    def get_team_details(self, team_id: int) -> Dict:
        """Получить детальную информацию о команде"""
        team = self.db.query(Team).filter(Team.id == team_id).first()
        
        if not team:
            raise ValueError(f"Team {team_id} not found")
        
        # Получаем все матчи команды
        home_matches = self.db.query(Match).filter(
            Match.home_team_id == team_id,
            Match.status == 'finished'
        ).all()
        
        away_matches = self.db.query(Match).filter(
            Match.away_team_id == team_id,
            Match.status == 'finished'
        ).all()
        
        all_matches = home_matches + away_matches
        
        # Подсчитываем статистику
        wins = 0
        draws = 0
        losses = 0
        goals_for = 0
        goals_against = 0
        
        for match in all_matches:
            is_home = match.home_team_id == team_id
            
            if is_home:
                team_score = match.home_score or 0
                opponent_score = match.away_score or 0
            else:
                team_score = match.away_score or 0
                opponent_score = match.home_score or 0
            
            goals_for += team_score
            goals_against += opponent_score
            
            if team_score > opponent_score:
                wins += 1
            elif team_score == opponent_score:
                draws += 1
            else:
                losses += 1
        
        # Форма последних 5 матчей
        recent_matches = sorted(
            [m for m in all_matches if m.home_score is not None and m.away_score is not None],
            key=lambda x: x.match_date,
            reverse=True
        )[:5]
        
        form = []
        for match in reversed(recent_matches):
            is_home = match.home_team_id == team_id
            team_score = match.home_score if is_home else match.away_score
            opponent_score = match.away_score if is_home else match.home_score
            
            if team_score > opponent_score:
                form.append('W')
            elif team_score == opponent_score:
                form.append('D')
            else:
                form.append('L')
        
        # Домашние результаты
        home_wins = sum(1 for m in home_matches 
                       if m.home_score and m.away_score and m.home_score > m.away_score)
        home_draws = sum(1 for m in home_matches 
                        if m.home_score and m.away_score and m.home_score == m.away_score)
        home_losses = sum(1 for m in home_matches 
                         if m.home_score and m.away_score and m.home_score < m.away_score)
        
        # Гостевые результаты
        away_wins = sum(1 for m in away_matches 
                       if m.home_score and m.away_score and m.away_score > m.home_score)
        away_draws = sum(1 for m in away_matches 
                        if m.home_score and m.away_score and m.away_score == m.home_score)
        away_losses = sum(1 for m in away_matches 
                         if m.home_score and m.away_score and m.away_score < m.home_score)
        
        # Ближайшие матчи
        upcoming_home = self.db.query(Match).filter(
            Match.home_team_id == team_id,
            Match.status == 'scheduled',
            Match.match_date >= datetime.now()
        ).order_by(Match.match_date).limit(5).all()
        
        upcoming_away = self.db.query(Match).filter(
            Match.away_team_id == team_id,
            Match.status == 'scheduled',
            Match.match_date >= datetime.now()
        ).order_by(Match.match_date).limit(5).all()
        
        upcoming_matches = sorted(upcoming_home + upcoming_away, key=lambda x: x.match_date)[:5]
        
        return {
            "team_id": team.id,
            "name": team.name,
            "league": team.league,
            "stats": {
                "matches_played": len(all_matches),
                "wins": wins,
                "draws": draws,
                "losses": losses,
                "goals_for": goals_for,
                "goals_against": goals_against,
                "points": wins * 3 + draws,
                "goal_difference": goals_for - goals_against
            },
            "form": {
                "last_5_matches": ''.join(form),
                "home_record": f"{home_wins}-{home_draws}-{home_losses}",
                "away_record": f"{away_wins}-{away_draws}-{away_losses}"
            },
            "upcoming_matches": [
                {
                    "id": m.id,
                    "opponent": m.home_team.name if m.away_team_id == team_id else m.away_team.name,
                    "is_home": m.home_team_id == team_id,
                    "match_date": m.match_date.isoformat(),
                    "league": m.league
                }
                for m in upcoming_matches
            ]
        }
    
    def get_team_stats_summary(self, team_id: int) -> Dict:
        """Получить краткую статистику команды"""
        details = self.get_team_details(team_id)
        return {
            "team_id": details["team_id"],
            "name": details["name"],
            "league": details["league"],
            "matches_played": details["stats"]["matches_played"],
            "points": details["stats"]["points"],
            "form": details["form"]["last_5_matches"],
            "goal_difference": details["stats"]["goal_difference"]
        }
