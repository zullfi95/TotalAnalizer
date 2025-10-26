"""
Chat API Router
Эндпоинты для чата с GPT
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

from database import get_db
from services.gpt_service import GPTAnalysisService

router = APIRouter(prefix="/api/chat", tags=["chat"])

# GPT сервис
gpt_service = GPTAnalysisService()

class ChatMessage(BaseModel):
    message: str
    match_id: Optional[int] = None

class ChatResponse(BaseModel):
    response: str
    context_used: Optional[dict] = None
    timestamp: str

@router.post("/ask", response_model=ChatResponse)
async def ask_question(
    chat_message: ChatMessage,
    db: Session = Depends(get_db)
):
    """
    Задать вопрос GPT с учетом контекста из базы данных
    """
    try:
        user_message = chat_message.message
        match_id = chat_message.match_id
        
        # Формируем контекст
        context_info = ""
        if match_id:
            db_context = gpt_service.get_database_context(match_id, db)
            if "error" not in db_context:
                context_info = f"\nКонтекст матча из базы данных:\n"
                context_info += f"- Матч: {db_context.get('home_team')} vs {db_context.get('away_team')}\n"
                context_info += f"- Лига: {db_context.get('league')}\n"
                context_info += f"- Дата: {db_context.get('match_date')}\n"
                if db_context.get('xgboost_prediction'):
                    pred = db_context['xgboost_prediction']
                    context_info += f"- Прогноз XGBoost: Дома {pred.get('home_win_prob', 0)*100:.1f}%, Ничья {pred.get('draw_prob', 0)*100:.1f}%, Гости {pred.get('away_win_prob', 0)*100:.1f}%\n"
        
        # Создаем промпт для GPT
        full_prompt = f"""Ты - ассистент для системы прогнозирования футбольных матчей.

{context_info if context_info else ""}

Пользователь спрашивает: {user_message}

Пожалуйста, ответь на вопрос пользователя, используя доступный контекст о матче.
Будь полезным и профессиональным."""

        # Если GPT доступен
        if gpt_service.client:
            try:
                response = gpt_service.client.chat.completions.create(
                    model=gpt_service.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "Ты - профессиональный ассистент для футбольной аналитики. Отвечай кратко и по делу."
                        },
                        {
                            "role": "user",
                            "content": full_prompt
                        }
                    ],
                    max_tokens=500,
                    temperature=0.7
                )
                
                gpt_response = response.choices[0].message.content.strip()
                
                return ChatResponse(
                    response=gpt_response,
                    context_used={"match_id": match_id} if match_id else None,
                    timestamp=datetime.now().isoformat()
                )
            except Exception as e:
                return ChatResponse(
                    response=f"Извините, возникла ошибка при обращении к GPT: {str(e)}",
                    context_used={"match_id": match_id} if match_id else None,
                    timestamp=datetime.now().isoformat()
                )
        else:
            # Fallback ответ
            return ChatResponse(
                response="GPT API не настроен. Используйте настройки для подключения OpenAI API.",
                context_used={"match_id": match_id} if match_id else None,
                timestamp=datetime.now().isoformat()
            )
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")

@router.post("/analyze-match/{match_id}")
async def analyze_match_with_chat(
    match_id: int,
    question: str,
    db: Session = Depends(get_db)
):
    """
    Проанализировать конкретный матч с возможностью задать вопрос
    """
    try:
        # Получаем контекст матча
        db_context = gpt_service.get_database_context(match_id, db)
        
        if "error" in db_context:
            raise HTTPException(status_code=404, detail=db_context["error"])
        
        # Формируем вопрос с контекстом
        full_question = f"""Вот информация о матче:

Матч: {db_context.get('home_team')} vs {db_context.get('away_team')}
Лига: {db_context.get('league')}
Дата: {db_context.get('match_date')}
"""

        if db_context.get('xgboost_prediction'):
            pred = db_context['xgboost_prediction']
            full_question += f"""
Прогноз XGBoost:
- Победа {db_context.get('home_team')}: {pred.get('home_win_prob', 0)*100:.1f}%
- Ничья: {pred.get('draw_prob', 0)*100:.1f}%
- Победа {db_context.get('away_team')}: {pred.get('away_win_prob', 0)*100:.1f}%
"""

        full_question += f"\n\nВопрос пользователя: {question}\n\nПроанализируй и дай развернутый ответ."
        
        # Если GPT доступен
        if gpt_service.client:
            try:
                response = gpt_service.client.chat.completions.create(
                    model=gpt_service.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "Ты - профессиональный футбольный аналитик. Дай развернутый анализ матча."
                        },
                        {
                            "role": "user",
                            "content": full_question
                        }
                    ],
                    max_tokens=1000,
                    temperature=0.7
                )
                
                gpt_response = response.choices[0].message.content.strip()
                
                return {
                    "match_id": match_id,
                    "question": question,
                    "response": gpt_response,
                    "context": db_context,
                    "timestamp": datetime.now().isoformat()
                }
            except Exception as e:
                return {
                    "match_id": match_id,
                    "question": question,
                    "response": f"Ошибка при анализе: {str(e)}",
                    "context": db_context,
                    "timestamp": datetime.now().isoformat()
                }
        else:
            return {
                "match_id": match_id,
                "question": question,
                "response": "GPT API не настроен",
                "context": db_context,
                "timestamp": datetime.now().isoformat()
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")
