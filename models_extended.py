"""
Расширенные модели для дополнительных данных
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from database import Base

class TeamStatistics(Base):
    """Статистика команд"""
    __tablename__ = "team_statistics"
    
    id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    league_id = Column(Integer, nullable=False)
    season = Column(Integer, nullable=False)
    
    # Основная статистика
    form = Column(String(10))  # WWLWD
    goals_for_total = Column(Integer, default=0)
    goals_for_average = Column(Float, default=0.0)
    goals_against_total = Column(Integer, default=0)
    goals_against_average = Column(Float, default=0.0)
    
    # Домашние результаты
    wins_home = Column(Integer, default=0)
    draws_home = Column(Integer, default=0)
    losses_home = Column(Integer, default=0)
    clean_sheet_home = Column(Integer, default=0)
    failed_to_score_home = Column(Integer, default=0)
    
    # Гостевые результаты
    wins_away = Column(Integer, default=0)
    draws_away = Column(Integer, default=0)
    losses_away = Column(Integer, default=0)
    clean_sheet_away = Column(Integer, default=0)
    failed_to_score_away = Column(Integer, default=0)
    
    # Метаданные
    last_updated = Column(DateTime, nullable=False)
    data_source = Column(String(50), default="api-sports.io")
    
    # Связи
    team = relationship("Team", back_populates="statistics")

class PlayerInjury(Base):
    """Травмы игроков"""
    __tablename__ = "player_injuries"
    
    id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    player_id = Column(Integer, nullable=False)
    player_name = Column(String(100), nullable=False)
    injury_type = Column(String(50))
    injury_reason = Column(String(100))
    expected_return = Column(DateTime)
    
    # Метаданные
    last_updated = Column(DateTime, nullable=False)
    data_source = Column(String(50), default="api-sports.io")
    
    # Связи
    team = relationship("Team", back_populates="injuries")

class LeagueStanding(Base):
    """Позиции в турнирной таблице"""
    __tablename__ = "league_standings"
    
    id = Column(Integer, primary_key=True, index=True)
    league_id = Column(Integer, nullable=False)
    season = Column(Integer, nullable=False)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    
    # Позиция и очки
    rank = Column(Integer, nullable=False)
    points = Column(Integer, default=0)
    played = Column(Integer, default=0)
    
    # Результаты
    wins = Column(Integer, default=0)
    draws = Column(Integer, default=0)
    losses = Column(Integer, default=0)
    
    # Голы
    goals_for = Column(Integer, default=0)
    goals_against = Column(Integer, default=0)
    goal_difference = Column(Integer, default=0)
    
    # Форма
    form = Column(String(10))  # WWLWD
    
    # Метаданные
    last_updated = Column(DateTime, nullable=False)
    data_source = Column(String(50), default="api-sports.io")
    
    # Связи
    team = relationship("Team", back_populates="standings")

class WeatherData(Base):
    """Погодные данные для матчей"""
    __tablename__ = "weather_data"
    
    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    city = Column(String(100), nullable=False)
    country = Column(String(50))
    
    # Погодные условия
    temperature = Column(Float)
    feels_like = Column(Float)
    humidity = Column(Integer)
    pressure = Column(Integer)
    wind_speed = Column(Float)
    wind_direction = Column(Integer)
    condition = Column(String(50))
    description = Column(String(100))
    visibility = Column(Integer)
    clouds = Column(Integer)
    
    # Метаданные
    last_updated = Column(DateTime, nullable=False)
    data_source = Column(String(50), default="openweathermap.org")
    
    # Связи
    match = relationship("Match", back_populates="weather")

class HeadToHeadData(Base):
    """H2H данные между командами"""
    __tablename__ = "head_to_head_data"
    
    id = Column(Integer, primary_key=True, index=True)
    home_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    away_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    
    # Статистика H2H
    total_matches = Column(Integer, default=0)
    home_wins = Column(Integer, default=0)
    away_wins = Column(Integer, default=0)
    draws = Column(Integer, default=0)
    
    # Последние матчи (JSON)
    recent_matches = Column(JSON)
    
    # Метаданные
    last_updated = Column(DateTime, nullable=False)
    data_source = Column(String(50), default="api-sports.io")
    
    # Связи
    home_team = relationship("Team", foreign_keys=[home_team_id])
    away_team = relationship("Team", foreign_keys=[away_team_id])

