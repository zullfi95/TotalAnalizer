"""
GPT Service
Интеграция с OpenAI API для экспертного анализа футбольных матчей
"""

import openai
import os
import json
import requests
import asyncio
import aiohttp
import logging
from typing import Dict, Optional, List
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from models import Match, Team, XGBoostPrediction, PredictionAccuracy
from config import settings
from services.real_football_api import RealFootballAPIService

logger = logging.getLogger(__name__)

class GPTAnalysisService:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.client = None
        
        if self.api_key:
            openai.api_key = self.api_key
            self.client = openai.OpenAI(api_key=self.api_key)
        
        self.model = "gpt-4"  # or "gpt-3.5-turbo" for cheaper alternative
        self.max_tokens = 1000
        self.temperature = 0.3  # Lower temperature for more consistent analysis
        
        # Оптимизированные настройки для разных типов матчей
        self.optimized_settings = {
            "important_match": {
                "model": "gpt-4",
                "max_tokens": 1000,
                "temperature": 0.2
            },
            "regular_match": {
                "model": "gpt-3.5-turbo",
                "max_tokens": 500,
                "temperature": 0.3
            },
            "quick_analysis": {
                "model": "gpt-3.5-turbo",
                "max_tokens": 300,
                "temperature": 0.4
            }
        }
    
    def create_match_analysis_prompt(
        self, 
        home_team: str, 
        away_team: str, 
        xgboost_prediction: Dict,
        match_context: Optional[Dict] = None
    ) -> str:
        """
        Создает структурированный промпт для анализа матча с данными от API
        """
        
        # Базовая информация о матче
        prompt = f"""Ты — профессиональный футбольный аналитик с многолетним опытом. Твоя задача — сделать экспертный прогноз на матч между \"{home_team}\" и \"{away_team}\".

Вот все доступные данные для анализа:

1. **Результат математической модели (XGBoost):**
   - Вероятность победы "{home_team}": {xgboost_prediction.get('home_win_prob', 0)*100:.1f}%
   - Вероятность ничьи: {xgboost_prediction.get('draw_prob', 0)*100:.1f}%
   - Вероятность победы "{away_team}": {xgboost_prediction.get('away_win_prob', 0)*100:.1f}%
   - Уверенность модели: {xgboost_prediction.get('confidence', 0)*100:.1f}%

"""

        # Добавляем контекст, если есть
        if match_context:
            section_num = 2
            
            # Форма команд
            if match_context.get('home_team_form'):
                prompt += f"{section_num}. **Форма команды \"{home_team}\" (последние 5 матчей):**\n"
                home_form = match_context['home_team_form']
                prompt += f"   - Результат: {home_form.get('wins', 0)}П {home_form.get('draws', 0)}Н {home_form.get('losses', 0)}ПР\n"
                prompt += f"   - Голы: {home_form.get('goals_for', 0)} забито, {home_form.get('goals_against', 0)} пропущено\n"
                prompt += f"   - Средние голы за матч: {home_form.get('avg_goals_for', 0):.2f}\n"
                prompt += f"   - Средние пропущенные: {home_form.get('avg_goals_against', 0):.2f}\n\n"
                section_num += 1
            
            if match_context.get('away_team_form'):
                prompt += f"{section_num}. **Форма команды \"{away_team}\" (последние 5 матчей):**\n"
                away_form = match_context['away_team_form']
                prompt += f"   - Результат: {away_form.get('wins', 0)}П {away_form.get('draws', 0)}Н {away_form.get('losses', 0)}ПР\n"
                prompt += f"   - Голы: {away_form.get('goals_for', 0)} забито, {away_form.get('goals_against', 0)} пропущено\n"
                prompt += f"   - Средние голы за матч: {away_form.get('avg_goals_for', 0):.2f}\n"
                prompt += f"   - Средние пропущенные: {away_form.get('avg_goals_against', 0):.2f}\n\n"
                section_num += 1
            
            # История личных встреч
            if match_context.get('head_to_head'):
                h2h = match_context['head_to_head']
                prompt += f"{section_num}. **История личных встреч:**\n"
                prompt += f"   - Всего матчей: {h2h.get('total_matches', 0)}\n"
                prompt += f"   - Победы \"{home_team}\": {h2h.get('home_wins', 0)}\n"
                prompt += f"   - Ничьи: {h2h.get('draws', 0)}\n"
                prompt += f"   - Победы \"{away_team}\": {h2h.get('away_wins', 0)}\n"
                if h2h.get('last_meeting'):
                    prompt += f"   - Последняя встреча: {h2h.get('last_meeting')}\n"
                prompt += "\n"
                section_num += 1
            
            # Дополнительная статистика
            if match_context.get('team_stats'):
                stats = match_context['team_stats']
                prompt += f"{section_num}. **Дополнительная статистика:**\n"
                if stats.get('home_team_league_position'):
                    prompt += f"   - Позиция \"{home_team}\" в лиге: {stats.get('home_team_league_position')}\n"
                if stats.get('away_team_league_position'):
                    prompt += f"   - Позиция \"{away_team}\" в лиге: {stats.get('away_team_league_position')}\n"
                if stats.get('home_team_goals_scored'):
                    prompt += f"   - Голы \"{home_team}\" в сезоне: {stats.get('home_team_goals_scored')}\n"
                if stats.get('away_team_goals_scored'):
                    prompt += f"   - Голы \"{away_team}\" в сезоне: {stats.get('away_team_goals_scored')}\n"
                prompt += "\n"
                section_num += 1
            
            # Детальная статистика команд
            if match_context.get('detailed_stats'):
                detailed = match_context['detailed_stats']
                if detailed.get('home_team') or detailed.get('away_team'):
                    prompt += f"{section_num}. **Детальная статистика:**\n"
                    
                    if detailed.get('home_team'):
                        home_det = detailed['home_team']
                        prompt += f"   **{home_team}:**\n"
                        prompt += f"   - Форма: {home_det.get('form', 'N/A')}\n"
                        prompt += f"   - Голы за/против: {home_det.get('goals_for_average', 0):.2f} / {home_det.get('goals_against_average', 0):.2f} за матч\n"
                        prompt += f"   - Дома: {home_det.get('wins_home', 0)}П {home_det.get('draws_home', 0)}Н {home_det.get('losses_home', 0)}ПР\n"
                        prompt += f"   - Сухие матчи дома: {home_det.get('clean_sheet_home', 0)}\n"
                    
                    if detailed.get('away_team'):
                        away_det = detailed['away_team']
                        prompt += f"   **{away_team}:**\n"
                        prompt += f"   - Форма: {away_det.get('form', 'N/A')}\n"
                        prompt += f"   - Голы за/против: {away_det.get('goals_for_average', 0):.2f} / {away_det.get('goals_against_average', 0):.2f} за матч\n"
                        prompt += f"   - В гостях: {away_det.get('wins_away', 0)}П {away_det.get('draws_away', 0)}Н {away_det.get('losses_away', 0)}ПР\n"
                        prompt += f"   - Сухие матчи в гостях: {away_det.get('clean_sheet_away', 0)}\n"
                    
                    prompt += "\n"
                    section_num += 1
            
            # Травмы и дисквалификации
            if match_context.get('injuries'):
                injuries = match_context['injuries']
                if injuries.get('home_team') or injuries.get('away_team'):
                    prompt += f"{section_num}. **Травмы и дисквалификации:**\n"
                    
                    if injuries.get('home_team') and len(injuries['home_team']) > 0:
                        prompt += f"   **{home_team}:** {len(injuries['home_team'])} игроков недоступны\n"
                        for injury in injuries['home_team'][:3]:  # Показываем первых 3
                            prompt += f"   - {injury.get('player_name', 'Unknown')}: {injury.get('reason', 'Unknown')}\n"
                    else:
                        prompt += f"   **{home_team}:** Нет травмированных игроков\n"
                    
                    if injuries.get('away_team') and len(injuries['away_team']) > 0:
                        prompt += f"   **{away_team}:** {len(injuries['away_team'])} игроков недоступны\n"
                        for injury in injuries['away_team'][:3]:  # Показываем первых 3
                            prompt += f"   - {injury.get('player_name', 'Unknown')}: {injury.get('reason', 'Unknown')}\n"
                    else:
                        prompt += f"   **{away_team}:** Нет травмированных игроков\n"
                    
                    prompt += "\n"
                    section_num += 1
            
            # Погодные условия
            if match_context.get('weather'):
                weather = match_context['weather']
                prompt += f"{section_num}. **Погодные условия:**\n"
                prompt += f"   - Город: {weather.get('city', 'Unknown')}\n"
                prompt += f"   - Температура: {weather.get('temperature', 0)}°C (ощущается как {weather.get('feels_like', 0)}°C)\n"
                prompt += f"   - Условия: {weather.get('description', 'Unknown')}\n"
                prompt += f"   - Влажность: {weather.get('humidity', 0)}%\n"
                prompt += f"   - Ветер: {weather.get('wind_speed', 0)} м/с\n"
                prompt += f"   - Облачность: {weather.get('clouds', 0)}%\n"
                
                # Анализ влияния погоды
                if weather.get('temperature', 0) < 5:
                    prompt += f"   ⚠️ Холодная погода может влиять на игру\n"
                if weather.get('wind_speed', 0) > 10:
                    prompt += f"   ⚠️ Сильный ветер может влиять на передачи\n"
                if weather.get('humidity', 0) > 80:
                    prompt += f"   ⚠️ Высокая влажность может влиять на выносливость\n"
                if 'rain' in weather.get('description', '').lower() or 'дождь' in weather.get('description', '').lower():
                    prompt += f"   ⚠️ Дождь может влиять на скорость игры\n"
                
                prompt += "\n"
                section_num += 1
        
        # Добавляем инструкции для анализа
        prompt += f"""**Задание:**
Проанализируй все эти данные как опытный футбольный эксперт. Обрати особое внимание на:
- Соответствует ли прогноз математической модели реальной ситуации?
- Какие факторы могут повлиять на результат, которые модель могла не учесть?
- Психологические аспекты (мотивация, давление, важность матча)
- Тактические особенности команд

**Предоставь свой ответ СТРОГО в формате JSON:**
{{
  "predicted_outcome": "Победа {home_team}" | "Ничья" | "Победа {away_team}",
  "confidence_score": число от 1 до 100,
  "suggested_score": "например, 2-1",
  "summary": "Краткое резюме твоего анализа (2-3 предложения)",
  "key_factors": [
    "Ключевой фактор 1",
    "Ключевой фактор 2",
    "Ключевой фактор 3"
  ],
  "model_agreement": "agree" | "partial" | "disagree",
  "reasoning": "Объяснение твоего решения относительно прогноза модели"
}}

Важно: Отвечай ТОЛЬКО в формате JSON, без дополнительного текста."""

        return prompt
    
    def analyze_match(
        self, 
        home_team: str, 
        away_team: str, 
        xgboost_prediction: Dict,
        match_context: Optional[Dict] = None
    ) -> Dict:
        """
        Анализирует матч с помощью GPT
        """
        if not self.client:
            return {
                "error": "OpenAI API key not configured",
                "predicted_outcome": "Не удалось проанализировать",
                "confidence_score": 0,
                "summary": "GPT анализ недоступен - не настроен API ключ OpenAI",
                "key_factors": ["Отсутствует конфигурация OpenAI API"],
                "fallback": True
            }
        
        try:
            # Создаем промпт
            prompt = self.create_match_analysis_prompt(
                home_team, away_team, xgboost_prediction, match_context
            )
            
            # Отправляем запрос в OpenAI
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "Ты профессиональный футбольный аналитик. Отвечай всегда в формате JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            # Парсим ответ
            gpt_response = response.choices[0].message.content.strip()
            
            # Пытаемся парсить JSON
            try:
                analysis = json.loads(gpt_response)
                
                # Валидируем и очищаем данные
                analysis = self._validate_analysis(analysis, home_team, away_team)
                
                # Добавляем метаданные
                analysis.update({
                    "gpt_model": self.model,
                    "prompt_version": "1.0",
                    "analysis_timestamp": datetime.now(timezone.utc).isoformat(),
                    "tokens_used": response.usage.total_tokens if response.usage else 0
                })
                
                return analysis
                
            except json.JSONDecodeError:
                print(f"GPT returned invalid JSON: {gpt_response}")
                return self._create_fallback_analysis(home_team, away_team, "Invalid JSON response")
        
        except Exception as e:
            print(f"GPT analysis error: {e}")
            return self._create_fallback_analysis(home_team, away_team, str(e))
    
    def _validate_analysis(self, analysis: Dict, home_team: str, away_team: str) -> Dict:
        """
        Валидирует и очищает данные от GPT
        """
        # Проверяем обязательные поля
        required_fields = ["predicted_outcome", "confidence_score", "summary", "key_factors"]
        
        for field in required_fields:
            if field not in analysis:
                analysis[field] = "Не указано"
        
        # Нормализуем confidence_score
        if isinstance(analysis.get("confidence_score"), (int, float)):
            analysis["confidence_score"] = max(1, min(100, int(analysis["confidence_score"])))
        else:
            analysis["confidence_score"] = 50
        
        # Убеждаемся, что key_factors это список
        if not isinstance(analysis.get("key_factors"), list):
            analysis["key_factors"] = ["Анализ не детализирован"]
        
        # Ограничиваем количество ключевых факторов
        if len(analysis["key_factors"]) > 5:
            analysis["key_factors"] = analysis["key_factors"][:5]
        
        return analysis
    
    def _create_fallback_analysis(self, home_team: str, away_team: str, error_msg: str) -> Dict:
        """
        Создает заглушечный анализ в случае ошибки GPT
        """
        return {
            "predicted_outcome": f"Анализ недоступен",
            "confidence_score": 0,
            "suggested_score": "0-0",
            "summary": f"Не удалось получить экспертный анализ матча {home_team} vs {away_team}",
            "key_factors": [
                "GPT анализ недоступен",
                f"Ошибка: {error_msg}"
            ],
            "model_agreement": "unknown",
            "reasoning": "Анализ не выполнен из-за технической ошибки",
            "error": error_msg,
            "fallback": True
        }
    
    def get_service_status(self) -> Dict:
        """
        Возвращает статус GPT сервиса
        """
        return {
            "api_key_configured": bool(self.api_key),
            "model": self.model,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "status": "ready" if self.client else "not_configured"
        }
    
    def get_database_context(self, match_id: int, db: Session) -> Dict:
        """
        Получить контекст из базы данных для проверки данных
        """
        try:
            # Получаем матч
            match = db.query(Match).filter(Match.id == match_id).first()
            if not match:
                return {"error": "Match not found"}
            
            # Получаем команды
            home_team = db.query(Team).filter(Team.id == match.home_team_id).first()
            away_team = db.query(Team).filter(Team.id == match.away_team_id).first()
            
            # Получаем прогнозы
            xgboost_prediction = db.query(XGBoostPrediction).filter(
                XGBoostPrediction.match_id == match_id
            ).first()
            
            # Получаем историю точности
            accuracy_records = db.query(PredictionAccuracy).filter(
                PredictionAccuracy.match_id == match_id
            ).all()
            
            context = {
                "match_id": match.id,
                "home_team": home_team.name if home_team else "Unknown",
                "away_team": away_team.name if away_team else "Unknown",
                "league": match.league,
                "match_date": match.match_date.isoformat() if match.match_date else None,
                "venue": match.venue,
                "status": match.status,
                "home_score": match.home_score,
                "away_score": match.away_score,
                "xgboost_prediction": {
                    "home_win_prob": float(xgboost_prediction.home_win_prob) if xgboost_prediction else None,
                    "draw_prob": float(xgboost_prediction.draw_prob) if xgboost_prediction else None,
                    "away_win_prob": float(xgboost_prediction.away_win_prob) if xgboost_prediction else None,
                    "confidence": float(xgboost_prediction.confidence_score) if xgboost_prediction else None,
                } if xgboost_prediction else None,
                "accuracy_records": [
                    {
                        "xgboost_correct": record.xgboost_correct,
                        "gpt_correct": record.gpt_correct,
                        "created_at": record.created_at.isoformat() if record.created_at else None
                    }
                    for record in accuracy_records
                ]
            }
            
            return context
            
        except Exception as e:
            return {"error": str(e)}
    
    def verify_database_consistency(self, match_id: int, db: Session) -> Dict:
        """
        Проверить консистентность данных в базе для матча
        """
        try:
            context = self.get_database_context(match_id, db)
            
            if "error" in context:
                return context
            
            issues = []
            
            # Проверяем наличие команд
            if not context.get("home_team") or context["home_team"] == "Unknown":
                issues.append("Отсутствует домашняя команда")
            if not context.get("away_team") or context["away_team"] == "Unknown":
                issues.append("Отсутствует гостевая команда")
            
            # Проверяем наличие прогноза
            if not context.get("xgboost_prediction"):
                issues.append("Отсутствует прогноз XGBoost")
            
            # Проверяем дату матча
            if not context.get("match_date"):
                issues.append("Отсутствует дата матча")
            
            # Проверяем статус
            if not context.get("status"):
                issues.append("Отсутствует статус матча")
            
            result = {
                "match_id": match_id,
                "has_issues": len(issues) > 0,
                "issues": issues,
                "status": "OK" if len(issues) == 0 else "HAS_ISSUES",
                "context": context
            }
            
            return result
            
        except Exception as e:
            return {"error": str(e)}
    
    async def get_team_form_from_api(self, team_name: str, days_back: int = 30) -> Dict:
        """
        Получить форму команды от внешних API
        """
        try:
            # Используем Football-Data.org API
            if settings.FOOTBALL_DATA_API_KEY:
                return await self._get_team_form_football_data(team_name, days_back)
            
            # Fallback к демо-данным
            logger.error(f"Не удалось получить форму команды {team_name}")
            return None
            
        except Exception as e:
            print(f"Ошибка получения формы команды {team_name}: {e}")
            logger.error(f"Не удалось получить форму команды {team_name}")
            return None
    
    async def _get_team_form_football_data(self, team_name: str, days_back: int) -> Dict:
        """
        Получить форму команды от Football-Data.org
        """
        try:
            # Ищем команду в основных лигах
            for league in settings.MAJOR_LEAGUES:
                url = f"https://api.football-data.org/v4/competitions/{league['id']}/teams"
                headers = {
                    'X-Auth-Token': settings.FOOTBALL_DATA_API_KEY,
                    'User-Agent': 'Football-Prediction-System/1.0'
                }
                
                async with aiohttp.ClientSession() as session:
                    async with session.get(url, headers=headers) as response:
                        if response.status == 200:
                            data = await response.json()
                            teams = data.get('teams', [])
                            
                            # Ищем команду по имени
                            team = None
                            for t in teams:
                                if team_name.lower() in t.get('name', '').lower():
                                    team = t
                                    break
                            
                            if team:
                                # Получаем матчи команды
                                team_id = team['id']
                                matches_url = f"https://api.football-data.org/v4/teams/{team_id}/matches"
                                
                                async with session.get(matches_url, headers=headers) as matches_response:
                                    if matches_response.status == 200:
                                        matches_data = await matches_response.json()
                                        matches = matches_data.get('matches', [])
                                        
                                        # Фильтруем последние матчи
                                        recent_matches = []
                                        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days_back)
                                        
                                        for match in matches:
                                            match_date = datetime.fromisoformat(match['utcDate'].replace('Z', '+00:00'))
                                            if match_date >= cutoff_date and match['status'] == 'FINISHED':
                                                recent_matches.append(match)
                                        
                                        # Анализируем форму
                                        return self._analyze_team_form(team_name, recent_matches, team_id)
            
            # Если не найдено, возвращаем демо-данные
            logger.error(f"Не удалось получить форму команды {team_name}")
            return None
            
        except Exception as e:
            print(f"Ошибка API Football-Data: {e}")
            logger.error(f"Не удалось получить форму команды {team_name}")
            return None
    
    def _analyze_team_form(self, team_name: str, matches: List[Dict], team_id: int) -> Dict:
        """
        Анализирует форму команды на основе матчей
        """
        wins = 0
        draws = 0
        losses = 0
        goals_for = 0
        goals_against = 0
        
        for match in matches:
            home_team = match.get('homeTeam', {})
            away_team = match.get('awayTeam', {})
            score = match.get('score', {})
            
            if home_team.get('id') == team_id:
                # Команда играла дома
                home_score = score.get('fullTime', {}).get('home', 0)
                away_score = score.get('fullTime', {}).get('away', 0)
                goals_for += home_score
                goals_against += away_score
                
                if home_score > away_score:
                    wins += 1
                elif home_score == away_score:
                    draws += 1
                else:
                    losses += 1
            else:
                # Команда играла в гостях
                home_score = score.get('fullTime', {}).get('home', 0)
                away_score = score.get('fullTime', {}).get('away', 0)
                goals_for += away_score
                goals_against += home_score
                
                if away_score > home_score:
                    wins += 1
                elif away_score == home_score:
                    draws += 1
                else:
                    losses += 1
        
        total_matches = wins + draws + losses
        avg_goals_for = goals_for / total_matches if total_matches > 0 else 0
        avg_goals_against = goals_against / total_matches if total_matches > 0 else 0
        
        return {
            'wins': wins,
            'draws': draws,
            'losses': losses,
            'goals_for': goals_for,
            'goals_against': goals_against,
            'avg_goals_for': avg_goals_for,
            'avg_goals_against': avg_goals_against,
            'total_matches': total_matches,
            'win_rate': wins / total_matches if total_matches > 0 else 0
        }
    
    
    async def get_head_to_head_from_api(self, home_team: str, away_team: str) -> Dict:
        """
        Получить историю личных встреч от API
        """
        try:
            # Пока используем демо-данные
            # В реальной реализации здесь будет запрос к API
            logger.error(f"Не удалось получить H2H данные для {home_team} vs {away_team}")
            return None
            
        except Exception as e:
            print(f"Ошибка получения H2H данных: {e}")
            logger.error(f"Не удалось получить H2H данные для {home_team} vs {away_team}")
            return None
    
    
    async def get_team_stats_from_api(self, team_name: str) -> Dict:
        """
        Получить статистику команды от API
        """
        try:
            # Пока используем демо-данные
            logger.error(f"Не удалось получить статистику команды {team_name}")
            return None
            
        except Exception as e:
            print(f"Ошибка получения статистики команды: {e}")
            logger.error(f"Не удалось получить статистику команды {team_name}")
            return None
    
    
    async def gather_comprehensive_match_context(
        self, 
        home_team: str, 
        away_team: str, 
        league: str = None,
        home_team_id: int = None,
        away_team_id: int = None,
        league_id: int = None,
        venue: str = None
    ) -> Dict:
        """
        Собирает полный контекст матча от различных API с расширенными данными
        """
        print(f"🔍 Собираем расширенные данные для {home_team} vs {away_team}...")
        
        try:
            football_api = RealFootballAPIService()
            
            # Получаем данные параллельно
            tasks = []
            
            # Данные, не требующие ID
            tasks.append(self.get_team_form_from_api(home_team))  # 0
            tasks.append(self.get_team_form_from_api(away_team))  # 1

            # H2H, статистика и травмы
            if home_team_id and away_team_id:
                # H2H использует имена, а не ID, согласно реализации в real_football_api
                tasks.append(football_api.get_head_to_head(home_team, away_team))  # 2
            else:
                tasks.append(asyncio.sleep(0, result=None)) # 2

            if home_team_id and league_id:
                tasks.append(football_api.get_team_statistics(home_team_id, league_id))  # 3
            else:
                tasks.append(asyncio.sleep(0, result=None)) # 3

            if away_team_id and league_id:
                tasks.append(football_api.get_team_statistics(away_team_id, league_id))  # 4
            else:
                tasks.append(asyncio.sleep(0, result=None)) # 4

            if home_team_id:
                tasks.append(football_api.get_team_injuries(home_team_id))  # 5
            else:
                tasks.append(asyncio.sleep(0, result=None)) # 5

            if away_team_id:
                tasks.append(football_api.get_team_injuries(away_team_id))  # 6
            else:
                tasks.append(asyncio.sleep(0, result=None)) # 6
            
            # Погодные данные
            if venue or home_team:
                from services.venue_to_city_mapper import get_match_city
                city = get_match_city(venue, home_team, away_team)
                if city:
                    tasks.append(football_api.get_weather_data(city))  # 7
                else:
                    tasks.append(asyncio.sleep(0, result=None))  # 7
            else:
                tasks.append(asyncio.sleep(0, result=None))  # 7
            
            # Ждем все результаты
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Распаковываем результаты
            home_form = results[0] if not isinstance(results[0], Exception) else None
            away_form = results[1] if not isinstance(results[1], Exception) else None
            h2h = results[2] if not isinstance(results[2], Exception) else None
            home_detailed_stats = results[3] if not isinstance(results[3], Exception) else None
            away_detailed_stats = results[4] if not isinstance(results[4], Exception) else None
            home_injuries = results[5] if not isinstance(results[5], Exception) else None
            away_injuries = results[6] if not isinstance(results[6], Exception) else None
            weather_data = results[7] if len(results) > 7 and not isinstance(results[7], Exception) else None
            
            # Находим позиции команд в таблице
            home_position = None
            away_position = None
            if league_id:
                league_standings = await football_api.get_league_standings(league_id)
                if league_standings:
                    for standing in league_standings:
                        if standing.get('team_name') == home_team:
                            home_position = standing.get('rank')
                        if standing.get('team_name') == away_team:
                            away_position = standing.get('rank')
            
            context = {
                'home_team_form': home_form,
                'away_team_form': away_form,
                'head_to_head': h2h,
                'team_stats': {
                    'home_team_league_position': home_position or (home_detailed_stats.get('league_position') if home_detailed_stats else None),
                    'away_team_league_position': away_position or (away_detailed_stats.get('league_position') if away_detailed_stats else None),
                    'home_team_goals_scored': home_detailed_stats.get('goals_scored') if home_detailed_stats else None,
                    'away_team_goals_scored': away_detailed_stats.get('goals_scored') if away_detailed_stats else None,
                    'home_team_goals_conceded': home_detailed_stats.get('goals_conceded') if home_detailed_stats else None,
                    'away_team_goals_conceded': away_detailed_stats.get('goals_conceded') if away_detailed_stats else None
                },
                'detailed_stats': {
                    'home_team': home_detailed_stats,
                    'away_team': away_detailed_stats
                },
                'injuries': {
                    'home_team': home_injuries,
                    'away_team': away_injuries
                },
                'league_standings': league_standings,
                'weather': weather_data,
                'venue': venue,
                'league': league,
                'data_sources': ['football-data.org', 'api-sports.io', 'openweathermap.org'],
                'last_updated': datetime.now(timezone.utc).isoformat()
            }
            
            # Подсчитываем количество полученных данных
            data_count = sum([
                1 if home_form else 0,
                1 if away_form else 0,
                1 if h2h else 0,
                1 if home_detailed_stats else 0,
                1 if away_detailed_stats else 0,
                1 if home_injuries else 0,
                1 if away_injuries else 0,
                1 if league_standings else 0,
                1 if weather_data else 0
            ])
            
            print(f"✅ Данные собраны для {home_team} vs {away_team} ({data_count}/9 источников)")
            return context
            
        except Exception as e:
            print(f"❌ Ошибка сбора контекста: {e}")
            # Возвращаем пустой контекст вместо демо-данных
            return {
                'home_team_form': None,
                'away_team_form': None,
                'head_to_head': None,
                'team_stats': None,
                'detailed_stats': None,
                'injuries': None,
                'league_standings': None,
                'league': league,
                'data_sources': [],
                'last_updated': datetime.now(timezone.utc).isoformat(),
                'error': str(e)
            }
    
    def _determine_match_importance(self, home_team: str, away_team: str, league: str = None) -> str:
        """
        Определяет важность матча для выбора оптимальных настроек GPT
        """
        # Критерии важности матча
        important_teams = [
            "Real Madrid", "Barcelona", "Manchester United", "Manchester City", 
            "Liverpool", "Arsenal", "Chelsea", "Bayern Munich", "PSG"
        ]
        
        # Дерби и важные матчи
        derby_matches = [
            ("Real Madrid", "Barcelona"), ("Manchester United", "Manchester City"),
            ("Arsenal", "Chelsea"), ("Liverpool", "Manchester United")
        ]
        
        # Проверяем на дерби
        for team1, team2 in derby_matches:
            if (home_team.lower() in team1.lower() and away_team.lower() in team2.lower()) or \
               (home_team.lower() in team2.lower() and away_team.lower() in team1.lower()):
                return "important_match"
        
        # Проверяем на важные команды
        if any(team.lower() in home_team.lower() or team.lower() in away_team.lower() 
               for team in important_teams):
            return "regular_match"
        
        return "quick_analysis"
    
    async def _get_cached_gpt_response(self, prompt_hash: str) -> Optional[Dict]:
        """
        Получает кэшированный ответ GPT
        """
        from services.cache_service import cache_service
        return await cache_service.get('gpt_response', prompt_hash)
    
    async def _cache_gpt_response(self, prompt_hash: str, response: Dict) -> None:
        """
        Кэширует ответ GPT
        """
        from services.cache_service import cache_service
        await cache_service.set('gpt_response', prompt_hash, response)
    
    def _create_prompt_hash(self, home_team: str, away_team: str, xgboost_prediction: Dict) -> str:
        """
        Создает хэш промпта для кэширования
        """
        import hashlib
        prompt_data = f"{home_team}_{away_team}_{xgboost_prediction.get('home_win_prob', 0):.3f}_{xgboost_prediction.get('draw_prob', 0):.3f}_{xgboost_prediction.get('away_win_prob', 0):.3f}"
        return hashlib.md5(prompt_data.encode()).hexdigest()
    
    async def analyze_match_optimized(
        self, 
        home_team: str, 
        away_team: str, 
        xgboost_prediction: Dict,
        match_context: Optional[Dict] = None,
        force_analysis: bool = False
    ) -> Dict:
        """
        Оптимизированный анализ матча с кэшированием и выбором модели
        """
        if not self.client:
            return self._create_fallback_analysis(home_team, away_team, "GPT service not available")
        
        # Определяем важность матча
        importance = self._determine_match_importance(home_team, away_team, match_context.get('league') if match_context else None)
        settings = self.optimized_settings[importance]
        
        # Проверяем кэш (только для не-важных матчей)
        if not force_analysis and importance != "important_match":
            prompt_hash = self._create_prompt_hash(home_team, away_team, xgboost_prediction)
            cached_response = await self._get_cached_gpt_response(prompt_hash)
            if cached_response:
                print(f"📦 Используем кэшированный GPT ответ для {home_team} vs {away_team}")
                return cached_response
        
        try:
            # Создаем оптимизированный промпт
            prompt = self.create_match_analysis_prompt(home_team, away_team, xgboost_prediction, match_context)
            
            # Обрезаем промпт для быстрых анализов
            if importance == "quick_analysis" and len(prompt) > 2000:
                prompt = prompt[:2000] + "\n\n[Промпт обрезан для быстрого анализа]"
            
            print(f"🤖 GPT анализ ({settings['model']}): {home_team} vs {away_team}")
            
            # Отправляем запрос с оптимизированными настройками
            response = self.client.chat.completions.create(
                model=settings['model'],
                messages=[
                    {
                        "role": "system", 
                        "content": "Ты профессиональный футбольный аналитик. Отвечай всегда в формате JSON."
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=settings['max_tokens'],
                temperature=settings['temperature']
            )
            
            # Парсим ответ
            gpt_response = response.choices[0].message.content.strip()
            
            try:
                analysis = json.loads(gpt_response)
                analysis = self._validate_analysis(analysis, home_team, away_team)
                
                # Добавляем метаданные
                analysis.update({
                    "gpt_model": settings['model'],
                    "importance": importance,
                    "tokens_used": response.usage.total_tokens if response.usage else 0,
                    "analysis_timestamp": datetime.now(timezone.utc).isoformat()
                })
                
                # Кэшируем ответ
                if importance != "important_match":
                    prompt_hash = self._create_prompt_hash(home_team, away_team, xgboost_prediction)
                    await self._cache_gpt_response(prompt_hash, analysis)
                
                return analysis
                
            except json.JSONDecodeError:
                print(f"GPT returned invalid JSON: {gpt_response}")
                return self._create_fallback_analysis(home_team, away_team, "Invalid JSON response")
        
        except Exception as e:
            print(f"GPT analysis error: {e}")
            return self._create_fallback_analysis(home_team, away_team, str(e))
