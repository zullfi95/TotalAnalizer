import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./football_prediction.db")
    
    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    FOOTBALL_DATA_API_KEY = os.getenv("FOOTBALL_DATA_API_KEY")
    API_SPORTS_KEY = os.getenv("API_SPORTS_KEY")
    WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")  # OpenWeatherMap API
    
    # Application
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    SECRET_KEY = os.getenv("SECRET_KEY", "development-key")
    
    # Server
    HOST = os.getenv("HOST", "127.0.0.1")
    PORT = int(os.getenv("PORT", "8000"))
    
    # ML Model
    MODEL_PATH = "ml/models/xgboost_model.pkl"
    
    # Football Data - Только лиги с командами Лиги Чемпионов
    MAJOR_LEAGUES = [
        {"id": "PL", "name": "Premier League"},      # MU, Arsenal, City, Newcastle
        {"id": "PD", "name": "La Liga"},              # Real, Barca, Atletico, Sociedad, Sevilla
        {"id": "SA", "name": "Serie A"},              # Napoli, Inter, Lazio, Milan
        {"id": "BL1", "name": "Bundesliga"},          # Bayern, Union, Dortmund, Leipzig
        {"id": "FL1", "name": "Ligue 1"}             # Lens, PSG
    ]
    
    # Команды Лиги Чемпионов 2024/25 (актуальный список)
    CHAMPIONS_LEAGUE_TEAMS = [
        # Англия (6 команд)
        "Liverpool", "Arsenal", "Manchester City", "Chelsea", "Newcastle", "Tottenham",
        
        # Испания (5 команд)  
        "Barcelona", "Real Madrid", "Atletico Madrid", "Athletic Bilbao", "Villarreal",
        
        # Италия (4 команды)
        "Napoli", "Inter Milan", "Atalanta", "Juventus",
        
        # Германия (4 команды)
        "Bayern Munich", "Bayer Leverkusen", "Eintracht Frankfurt", "Borussia Dortmund",
        
        # Франция (3 команды)
        "Paris Saint-Germain", "Olympique Marseille", "Monaco",
        
        # Нидерланды (2 команды)
        "PSV Eindhoven", "Ajax",
        
        # Португалия (2 команды)
        "Sporting CP", "Benfica",
        
        # Бельгия (2 команды)
        "Union Saint-Gilloise", "Club Brugge",
        
        # Турция (1 команда)
        "Galatasaray",
        
        # Чехия (1 команда)
        "Slavia Prague",
        
        # Греция (1 команда)
        "Olympiacos",
        
        # Норвегия (1 команда)
        "Bodo/Glimt",
        
        # Дания (1 команда)
        "Copenhagen",
        
        # Казахстан (1 команда)
        "Kairat",
        
        # Кипр (1 команда)
        "Pafos",
        
        # Азербайджан (1 команда)
        "Qarabag"
    ]

settings = Settings()
