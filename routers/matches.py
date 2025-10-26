"""
Роутер для работы с матчами и статистикой
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional, Dict
from datetime import datetime, timedelta, timezone
import asyncio
import time

from database import get_db
from services.real_football_api import RealFootballAPIService
from services.ml_service import MLModelService
from models import Match, Team, XGBoostPrediction, GptAnalysis, League
from pydantic import BaseModel
from sqlalchemy import asc

# Кэш для API запросов
api_cache = {}
CACHE_DURATION = 300  # 5 минут

router = APIRouter()

# ML Service
ml_service = MLModelService()

def get_cached_data(cache_key: str):
    """Получить данные из кэша если они еще актуальны"""
    if cache_key in api_cache:
        data, timestamp = api_cache[cache_key]
        if time.time() - timestamp < CACHE_DURATION:
            print(f"📦 Используем кэш для {cache_key}")
            return data
        else:
            print(f"⏰ Кэш устарел для {cache_key}")
            del api_cache[cache_key]
    return None

def set_cached_data(cache_key: str, data):
    """Сохранить данные в кэш"""
    api_cache[cache_key] = (data, time.time())
    print(f"💾 Сохранили в кэш {cache_key}")

def validate_match_data(match_data: Dict) -> bool:
    """
    Валидация данных матча перед сохранением
    """
    required_fields = ['api_match_id', 'home_team_name', 'away_team_name', 'match_date', 'league']
    
    # Проверяем наличие обязательных полей
    for field in required_fields:
        if not match_data.get(field):
            print(f"❌ Отсутствует обязательное поле: {field}")
            return False
    
    # Проверяем, что команды разные
    if match_data['home_team_name'] == match_data['away_team_name']:
        print(f"❌ Команды не могут быть одинаковыми: {match_data['home_team_name']}")
        return False
    
    # Проверяем, что дата в будущем
    match_date = match_data.get('match_date')
    if isinstance(match_date, str):
        try:
            match_date = datetime.fromisoformat(match_date.replace('Z', '+00:00'))
        except:
            print(f"❌ Неверный формат даты: {match_date}")
            return False
    
    if match_date:
        # Приводим к UTC для сравнения
        if match_date.tzinfo is None:
            match_date = match_date.replace(tzinfo=timezone.utc)
        current_time = datetime.now(timezone.utc)
        if match_date <= current_time:
            print(f"❌ Дата матча в прошлом: {match_date}")
            return False
    
    # Проверяем корректность лиги
    valid_leagues = ['Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1', 'Champions League']
    league = match_data.get('league', '')
    if league not in valid_leagues:
        print(f"❌ Неизвестная лига: {league}")
        return False
    
    # Проверяем длину названий команд
    if len(match_data['home_team_name']) < 2 or len(match_data['away_team_name']) < 2:
        print(f"❌ Слишком короткие названия команд")
        return False
    
    return True

def save_matches_to_db(matches: List[Dict], db: Session):
    """
    Сохраняет матчи в базу данных с валидацией, создавая команды, если они не существуют.
    Это гарантирует целостность данных.
    """
    synced_count = 0
    skipped_count = 0
    
    for match_data in matches:
        try:
            # Валидация данных
            if not validate_match_data(match_data):
                skipped_count += 1
                continue
            
            # 1. Находим или создаем команду-хозяина
            home_team_name = match_data.get('home_team_name')
            home_team = db.query(Team).filter(Team.name == home_team_name).first()
            if not home_team:
                home_team = Team(name=home_team_name, league=match_data.get('league', 'Unknown'))
                db.add(home_team)
                db.flush() # Получаем ID до коммита

            # 2. Находим или создаем команду-гостя
            away_team_name = match_data.get('away_team_name')
            away_team = db.query(Team).filter(Team.name == away_team_name).first()
            if not away_team:
                away_team = Team(name=away_team_name, league=match_data.get('league', 'Unknown'))
                db.add(away_team)
                db.flush() # Получаем ID до коммита

            # 3. Проверяем, существует ли матч с таким api_match_id или без api_match_id (дубли)
            api_match_id = match_data.get('api_match_id')
            
            # Ищем существующий матч по api_match_id
            existing_match = None
            if api_match_id:
                existing_match = db.query(Match).filter(Match.api_match_id == api_match_id).first()
            
            # Если не нашли по api_match_id, ищем по командам и дате (для матчей без api_match_id)
            if not existing_match:
                # Ищем матч между этими командами на эту дату
                existing_match = db.query(Match).filter(
                    Match.home_team_id == home_team.id,
                    Match.away_team_id == away_team.id,
                    Match.match_date == match_data.get('match_date')
                ).first()
            
            if existing_match:
                # Обновляем существующий матч
                if api_match_id and not existing_match.api_match_id:
                    existing_match.api_match_id = api_match_id
                
                if match_data.get('status'):
                    existing_match.status = match_data.get('status')
                
                # Обновляем счет только если он не None
                if match_data.get('home_score') is not None:
                    existing_match.home_score = match_data.get('home_score')
                if match_data.get('away_score') is not None:
                    existing_match.away_score = match_data.get('away_score')
                
                if match_data.get('venue'):
                    existing_match.venue = match_data.get('venue')
                
                synced_count += 1
                print(f"🔄 Обновлен матч: {home_team_name} vs {away_team_name} ({match_data.get('league')})")
            else:
                # Создаем новый матч только если его еще нет
                new_match = Match(
                    api_match_id=api_match_id,
                    home_team_id=home_team.id,
                    away_team_id=away_team.id,
                    match_date=match_data.get('match_date'),
                    league=match_data.get('league'),
                    venue=match_data.get('venue'),
                    status=match_data.get('status', 'SCHEDULED'),
                    home_score=match_data.get('home_score'),
                    away_score=match_data.get('away_score')
                )
                db.add(new_match)
                synced_count += 1
                print(f"✅ Создан матч: {home_team_name} vs {away_team_name} ({match_data.get('league')})")

        except Exception as e:
            print(f"❌ Ошибка при сохранении матча {match_data.get('home_team_name')} vs {match_data.get('away_team_name')}: {e}")
            db.rollback()
            skipped_count += 1
            continue

    db.commit()
    print(f"📊 Транзакция завершена. Синхронизировано: {synced_count}, Пропущено: {skipped_count}")

# Pydantic модели для ответов
class MatchResponse(BaseModel):
    id: int
    api_match_id: Optional[str]
    home_team_name: str
    away_team_name: str
    league: Optional[str]
    match_date: datetime
    venue: Optional[str]
    status: str
    home_score: Optional[int]
    away_score: Optional[int]
    prediction: Optional[dict] = None
    gpt_analysis: Optional[dict] = None
    
    class Config:
        from_attributes = True

@router.get("/upcoming", response_model=List[MatchResponse])
async def get_upcoming_matches(
    days_ahead: int = Query(7, ge=1, le=30, description="Количество дней вперед"),
    league: Optional[str] = Query(None, description="Фильтр по лиге"),
    db: Session = Depends(get_db)
):
    """
    Получает список ближайших матчей, отдавая приоритет данным из БД,
    затем кэшу, и только потом внешнему API.
    Показывает только будущие матчи.
    """
    try:
        # 1. Сначала пытаемся получить из нашей БД
        current_time = datetime.utcnow()
        upcoming_matches_db = db.query(Match).options(
            joinedload(Match.home_team),
            joinedload(Match.away_team),
            joinedload(Match.predictions)
        ).filter(Match.match_date >= current_time).order_by(asc(Match.match_date)).limit(50).all()
        
        if upcoming_matches_db:
            print(f"✅ Найдено {len(upcoming_matches_db)} будущих матчей в БД.")
            
            # Фильтруем матчи, у которых есть обе команды
            valid_matches = [m for m in upcoming_matches_db if m.home_team and m.away_team]
            print(f"✅ Из них {len(valid_matches)} валидных (с командами).")
            
            return [match.to_dict() for match in valid_matches]

        # 2. Если в БД нет, проверяем кэш
        cached_matches = api_cache.get("upcoming_matches")
        
        if cached_matches is None:
            print(f"🌐 Загружаем данные из API для {days_ahead} дней")
            api_service = RealFootballAPIService()
            api_matches = await api_service.get_upcoming_matches(days_ahead)
            set_cached_data("upcoming_matches", api_matches)
        else:
            print(f"📦 Используем кэшированные данные")
            api_matches = cached_matches
        
        # Если есть API матчи, используем их (только если нет матчей в базе)
        if api_matches:
            result = []
            for match_data in api_matches:
                # Ищем существующий матч в базе
                existing_match = None
                if match_data.get('api_match_id'):
                    existing_match = db.query(Match).filter(
                        Match.api_match_id == match_data['api_match_id']
                    ).first()
                
                # Если матча нет в базе, создаем его
                if not existing_match:
                    # Создаем или находим команды
                    home_team = db.query(Team).filter(
                        Team.name.ilike(f"%{match_data['home_team_name']}%")
                    ).first()
                    if not home_team:
                        home_team = Team(
                            name=match_data['home_team_name'],
                            league=match_data['league']
                        )
                        db.add(home_team)
                        db.flush()
                    
                    away_team = db.query(Team).filter(
                        Team.name.ilike(f"%{match_data['away_team_name']}%")
                    ).first()
                    if not away_team:
                        away_team = Team(
                            name=match_data['away_team_name'],
                            league=match_data['league']
                        )
                        db.add(away_team)
                        db.flush()
                    
                    # Создаем матч
                    new_match = Match(
                        api_match_id=match_data['api_match_id'],
                        home_team_id=home_team.id,
                        away_team_id=away_team.id,
                        league=match_data['league'],
                        match_date=match_data['match_date'],
                        venue=match_data.get('venue'),
                        status=match_data['status'],
                        home_score=match_data.get('home_score'),
                        away_score=match_data.get('away_score')
                    )
                    db.add(new_match)
                    db.commit()
                    existing_match = new_match
                
                # Формируем ответ
                match_dict = {
                    'id': existing_match.id,
                    'api_match_id': existing_match.api_match_id,
                    'home_team_name': existing_match.home_team.name if existing_match.home_team else match_data['home_team_name'],
                    'away_team_name': existing_match.away_team.name if existing_match.away_team else match_data['away_team_name'],
                    'league': existing_match.league,
                    'match_date': existing_match.match_date,
                    'venue': existing_match.venue or match_data.get('venue'),
                    'status': existing_match.status,
                    'home_score': existing_match.home_score,
                    'away_score': existing_match.away_score,
                    'home_odds': None,
                    'draw_odds': None,
                    'away_odds': None,
                    'prediction': None
                }
                
                # Получаем прогноз если есть
                prediction = db.query(XGBoostPrediction).filter(
                    XGBoostPrediction.match_id == existing_match.id
                ).first()
                
                print(f"DEBUG: Матч {existing_match.id} - прогноз найден: {prediction is not None}")
                if prediction:
                    print(f"DEBUG: Прогноз для матча {existing_match.id}: {prediction.home_win_prob}, {prediction.draw_prob}, {prediction.away_win_prob}")
                    max_prob = max(prediction.home_win_prob, prediction.draw_prob, prediction.away_win_prob)
                    if max_prob == prediction.home_win_prob:
                        predicted_outcome = "Home Win"
                    elif max_prob == prediction.draw_prob:
                        predicted_outcome = "Draw"
                    else:
                        predicted_outcome = "Away Win"
                    
                    match_dict['prediction'] = {
                        'home_win_prob': float(prediction.home_win_prob),
                        'draw_prob': float(prediction.draw_prob),
                        'away_win_prob': float(prediction.away_win_prob),
                        'predicted_outcome': predicted_outcome,
                        'confidence': float(prediction.confidence_score) if prediction.confidence_score else max_prob
                    }
                
                # Фильтруем по лиге если нужно
                if not league or match_dict['league'] == league:
                    result.append(match_dict)
            
            return result
        
        # Если нет API матчей, возвращаем пустой список
        return []
        
    except Exception as e:
        print(f"Error in get_upcoming_matches: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
        
@router.post("/update-results", summary="Обновить результаты прошедших матчей")
async def update_past_match_results(days_ago: int = 3, db: Session = Depends(get_db)):
    """
    Находит прошедшие матчи без результатов, запрашивает их у API и обновляет в БД.
    """
    try:
        print(f"🔄 Запуск обновления результатов за последние {days_ago} дней...")
        
        # Находим матчи в прошлом без счета
        start_date = datetime.utcnow() - timedelta(days=days_ago)
        end_date = datetime.utcnow()
        
        matches_to_update = db.query(Match).filter(
            Match.match_date >= start_date,
            Match.match_date < end_date,
            Match.status != 'FINISHED',
            Match.home_score == None
        ).all()
        
        if not matches_to_update:
            return {"message": "✅ Все результаты матчей актуальны."}
            
        print(f"🔍 Найдено {len(matches_to_update)} матчей для обновления результатов...")
        
        # Получаем результаты от API
        api_service = RealFootballAPIService()
        # Предполагаем, что у сервиса есть метод для получения результатов
        match_results = await api_service.get_finished_matches(days_ago=days_ago)
        
        if not match_results:
            return {"message": "Не удалось получить результаты от API."}
            
        # Создаем словарь для быстрого поиска результатов
        results_map = {res['api_match_id']: res for res in match_results}
        
        updated_count = 0
        for match in matches_to_update:
            if match.api_match_id in results_map:
                result = results_map[match.api_match_id]
                match.home_score = result.get('home_score')
                match.away_score = result.get('away_score')
                match.status = 'FINISHED'
                updated_count += 1
                
        db.commit()
        
        print(f"✅ Успешно обновлено {updated_count} результатов матчей.")
        return {"message": f"Успешно обновлено {updated_count} из {len(matches_to_update)} матчей."}
        
    except Exception as e:
        db.rollback()
        print(f"❌ Ошибка при обновлении результатов: {e}")
        raise HTTPException(status_code=500, detail="Ошибка при обновлении результатов.")


@router.get("/leagues", summary="Получить список поддерживаемых лиг")
async def get_leagues(db: Session = Depends(get_db)):
    """
    Возвращает список лиг из базы данных.
    """
    leagues = db.query(League).all()
    return {"leagues": leagues}

@router.post("/force-refresh", summary="Принудительное обновление кэша матчей")
async def force_refresh_matches(
    days_ahead: int = Body(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """Принудительно обновить данные из API (очистить кэш и сохранить в БД)"""
    cache_key = f"api_matches_{days_ahead}_all"
    if cache_key in api_cache:
        del api_cache[cache_key]
        print(f"🗑️ Очистили кэш для {cache_key}")
    
    # Загружаем свежие данные
    api_service = RealFootballAPIService()
    api_matches = await api_service.get_upcoming_matches(days_ahead)
    
    if api_matches:
        # Сохраняем в базу данных
        save_matches_to_db(api_matches, db)
        set_cached_data(cache_key, api_matches)
        
        return {
            "message": f"Синхронизировано {len(api_matches)} новых матчей",
            "total_found": len(api_matches),
            "synced": len(api_matches)
        }
    else:
        return {
            "message": "Не удалось загрузить данные из API",
            "total_found": 0,
            "synced": 0
        }

@router.post("/sync")
async def sync_matches(
    days_ahead: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db)
):
    """Синхронизировать матчи с внешними API"""
    try:
        api_service = RealFootballAPIService()
        matches = await api_service.get_upcoming_matches(days_ahead)
        
        synced_count = 0
        for match_data in matches:
            # Проверяем, есть ли уже такой матч
            existing_match = db.query(Match).filter(
                Match.api_match_id == match_data['api_match_id']
            ).first()
            
            if not existing_match:
                # Создаем или находим команды
                home_team = db.query(Team).filter(
                    Team.name.ilike(f"%{match_data['home_team_name']}%")
                ).first()
                if not home_team:
                    home_team = Team(
                        name=match_data['home_team_name'],
                        league=match_data['league']
                    )
                    db.add(home_team)
                    db.flush()
                
                away_team = db.query(Team).filter(
                    Team.name.ilike(f"%{match_data['away_team_name']}%")
                ).first()
                if not away_team:
                    away_team = Team(
                        name=match_data['away_team_name'],
                        league=match_data['league']
                    )
                    db.add(away_team)
                    db.flush()
                
                new_match = Match(
                    api_match_id=match_data['api_match_id'],
                    home_team_id=home_team.id,
                    away_team_id=away_team.id,
                    league=match_data['league'],
                    match_date=match_data['match_date'],
                    venue=match_data['venue'],
                    status=match_data['status'],
                    home_score=match_data.get('home_score'),
                    away_score=match_data.get('away_score')
                )
                db.add(new_match)
                synced_count += 1
        
        db.commit()
        
        return {
            "message": f"Синхронизировано {synced_count} новых матчей",
            "total_found": len(matches),
            "synced": synced_count
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка синхронизации: {str(e)}")

@router.post("/predict-single")
async def predict_single_match(
    match_id: int = Body(..., embed=True),
    db: Session = Depends(get_db)
):
    """Создать прогноз для одного матча"""
    try:
        # Находим матч
        match = db.query(Match).filter(Match.id == match_id).first()
        
        if not match:
            raise HTTPException(status_code=404, detail="Матч не найден")
        
        # Получаем названия команд
        home_team_name = match.home_team.name if match.home_team else "Unknown"
        away_team_name = match.away_team.name if match.away_team else "Unknown"
        
        # Проверяем, есть ли уже прогноз
        existing_prediction = db.query(XGBoostPrediction).filter(
            XGBoostPrediction.match_id == match.id
        ).first()
        
        if existing_prediction:
            return {
                "message": "Прогноз для этого матча уже существует",
                "match_id": match.id,
                "prediction_id": existing_prediction.id,
                "home_team": home_team_name,
                "away_team": away_team_name
            }
        
        # Получаем прогноз от ML модели
        prediction = ml_service.predict_match_outcome(home_team_name, away_team_name)
        
        # Сохраняем прогноз в базу данных
        new_prediction = XGBoostPrediction(
            match_id=match.id,
            home_win_prob=prediction.get('home_win_prob', 0.33),
            draw_prob=prediction.get('draw_prob', 0.33),
            away_win_prob=prediction.get('away_win_prob', 0.34),
            confidence_score=prediction.get('confidence', 0.0)
        )
        
        db.add(new_prediction)
        db.commit()
        db.refresh(new_prediction)
        
        print(f"DEBUG: Прогноз сохранен для матча {match.id}, ID прогноза: {new_prediction.id}")
        
        return {
            "message": "Прогноз успешно создан",
            "match_id": match.id,
            "prediction_id": new_prediction.id,
            "home_team": home_team_name,
            "away_team": away_team_name,
            "prediction": prediction
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка создания прогноза: {str(e)}")


@router.get("/head-to-head", summary="Получить статистику очных встреч между командами")
async def get_head_to_head(
    home_team: str = Query(..., description="Название домашней команды"),
    away_team: str = Query(..., description="Название гостевой команды"),
    db: Session = Depends(get_db)
):
    """
    Получить статистику очных встреч между двумя командами
    """
    try:
        api_service = RealFootballAPIService()
        h2h_data = await api_service.get_head_to_head(home_team, away_team)
        
        return {
            "home_team": home_team,
            "away_team": away_team,
            "head_to_head": h2h_data
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения H2H данных: {str(e)}")