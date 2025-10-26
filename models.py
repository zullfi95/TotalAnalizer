from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
from datetime import datetime

class Team(Base):
    __tablename__ = "teams"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    country = Column(String, index=True, nullable=True) # Добавлено поле страны
    league = Column(String, index=True)
    api_id = Column(String, unique=True)  # External API ID
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    statistics = relationship("TeamStatistics", back_populates="team")
    injuries = relationship("PlayerInjury", back_populates="team")
    standings = relationship("LeagueStanding", back_populates="team")

class League(Base):
    __tablename__ = "leagues"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    country = Column(String)
    api_id = Column(Integer, unique=True)

class Match(Base):
    __tablename__ = "matches"
    
    id = Column(Integer, primary_key=True, index=True)
    home_team_id = Column(Integer, ForeignKey("teams.id"))
    away_team_id = Column(Integer, ForeignKey("teams.id"))
    match_date = Column(DateTime(timezone=True))
    league = Column(String, index=True)
    season = Column(String)
    
    # Match result (filled after match completion)
    home_score = Column(Integer, nullable=True)
    away_score = Column(Integer, nullable=True)
    result = Column(String, nullable=True)  # "H", "D", "A"
    
    # External API data
    api_match_id = Column(String, unique=True)
    status = Column(String, default="scheduled")  # scheduled, live, finished
    venue = Column(String, nullable=True)  # Stadium name
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    home_team = relationship("Team", foreign_keys=[home_team_id])
    away_team = relationship("Team", foreign_keys=[away_team_id])
    
    # Связь с прогнозами
    predictions = relationship("XGBoostPrediction", back_populates="match")
    
    # Связь с GPT анализом
    gpt_analysis = relationship("GptAnalysis", uselist=False, back_populates="match")
    
    # Связь с погодой
    weather = relationship("WeatherData", back_populates="match", uselist=False)

    def to_dict(self):
        """Преобразует объект Match в словарь, включая все связанные прогнозы."""
        latest_prediction = self.predictions[-1] if self.predictions else None
        
        return {
            "id": self.id,
            "api_match_id": self.api_match_id,
            "home_team_name": self.home_team.name if self.home_team else "N/A",
            "away_team_name": self.away_team.name if self.away_team else "N/A",
            "league": self.league,
            "match_date": self.match_date.isoformat() if self.match_date else None,
            "venue": self.venue,
            "status": self.status,
            "home_score": self.home_score,
            "away_score": self.away_score,
            "prediction": {
                "home_win_prob": latest_prediction.home_win_prob,
                "draw_prob": latest_prediction.draw_prob,
                "away_win_prob": latest_prediction.away_win_prob,
                "predicted_outcome": "Home Win" if latest_prediction.home_win_prob > latest_prediction.draw_prob and latest_prediction.home_win_prob > latest_prediction.away_win_prob else ("Draw" if latest_prediction.draw_prob > latest_prediction.away_win_prob else "Away Win"),
                "confidence": latest_prediction.confidence_score,
            } if latest_prediction else None,
            "gpt_analysis": {
                "predicted_outcome": self.gpt_analysis.predicted_outcome,
                "confidence_score": self.gpt_analysis.confidence_score,
                "summary": self.gpt_analysis.summary,
                "suggested_score": self.gpt_analysis.suggested_score,
            } if self.gpt_analysis else None,
        }

class XGBoostPrediction(Base):
    __tablename__ = "xgboost_predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"))
    
    # Prediction probabilities
    home_win_prob = Column(Float)
    draw_prob = Column(Float)
    away_win_prob = Column(Float)
    
    # Model metadata
    model_version = Column(String)
    confidence_score = Column(Float)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship
    match = relationship("Match", back_populates="predictions")

class GptAnalysis(Base):
    __tablename__ = 'gpt_analyses'

    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey('matches.id'), unique=True, nullable=False)
    
    predicted_outcome = Column(String)
    confidence_score = Column(Float)
    suggested_score = Column(String)
    summary = Column(Text)
    key_factors = Column(JSON) # Храним список ключевых факторов
    model_agreement = Column(String)
    reasoning = Column(Text)
    
    full_response = Column(JSON) # Для хранения всего ответа от GPT
    created_at = Column(DateTime, default=datetime.utcnow)

    # Связь с матчем
    match = relationship("Match", back_populates="gpt_analysis")

    def to_dict(self):
        return {
            "id": self.id,
            "match_id": self.match_id,
            "predicted_outcome": self.predicted_outcome,
            "confidence_score": self.confidence_score,
            "suggested_score": self.suggested_score,
            "summary": self.summary,
            "key_factors": self.key_factors,
            "model_agreement": self.model_agreement,
            "reasoning": self.reasoning,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class PredictionAccuracy(Base):
    __tablename__ = "prediction_accuracy"
    
    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"))
    
    # Actual vs Predicted
    actual_result = Column(String)  # "H", "D", "A"
    xgboost_predicted = Column(String)
    gpt_predicted = Column(String)
    
    # Accuracy flags
    xgboost_correct = Column(Boolean)
    gpt_correct = Column(Boolean)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship
    match = relationship("Match")
