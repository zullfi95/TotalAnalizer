from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# Production database - PostgreSQL
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql://predictor:predictor_password@localhost:5432/football_prediction"
)

# Handle PostgreSQL vs SQLite
if DATABASE_URL.startswith("postgresql"):
    engine = create_engine(DATABASE_URL)
else:
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_db_session():
    """Получить сессию БД для прямого использования (например, в WebSocket)"""
    return get_db()
