"""
WebSocket Router для real-time чата
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import Optional
import json
import logging

from database import get_db_session
from services.gpt_service import GPTAnalysisService

router = APIRouter(prefix="", tags=["websocket"])
logger = logging.getLogger(__name__)

# GPT сервис
gpt_service = GPTAnalysisService()

class ConnectionManager:
    """Управляет WebSocket соединениями"""
    
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        """Подключить клиента"""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Новое WebSocket соединение. Всего соединений: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Отключить клиента"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"WebSocket соединение закрыто. Осталось соединений: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """Отправить сообщение конкретному клиенту"""
        await websocket.send_text(message)

manager = ConnectionManager()

@router.websocket("/ws/chat")
async def websocket_chat_endpoint(websocket: WebSocket, match_id: Optional[int] = None):
    """
    WebSocket endpoint для real-time чата с GPT
    
    Получает сообщения от клиента и отправляет ответы от GPT по мере генерации
    """
    await manager.connect(websocket)
    
    try:
        # Отправляем приветствие
        await manager.send_personal_message(
            json.dumps({
                "type": "system",
                "content": "Подключен к AI аналитику. Можете задать вопрос.",
                "match_id": match_id
            }),
            websocket
        )
        
        # Получаем базу данных
        db = next(get_db_session())
        
        while True:
            # Получаем сообщение от клиента
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            user_message = message_data.get("message", "")
            match_id = message_data.get("match_id") or match_id
            
            logger.info(f"Получено сообщение: {user_message[:50]}... (match_id: {match_id})")
            
            # Отправляем подтверждение получения
            await manager.send_personal_message(
                json.dumps({
                    "type": "status",
                    "content": "thinking",
                    "message": "AI аналитик обдумывает ответ..."
                }),
                websocket
            )
            
            # Формируем контекст
            context_info = ""
            if match_id:
                try:
                    db_context = gpt_service.get_database_context(match_id, db)
                    if "error" not in db_context:
                        context_info = f"\nКонтекст матча из базы данных:\n"
                        context_info += f"- Матч: {db_context.get('home_team')} vs {db_context.get('away_team')}\n"
                        context_info += f"- Лига: {db_context.get('league')}\n"
                        context_info += f"- Дата: {db_context.get('match_date')}\n"
                        if db_context.get('xgboost_prediction'):
                            pred = db_context['xgboost_prediction']
                            context_info += f"- Прогноз XGBoost: Дома {pred.get('home_win_prob', 0)*100:.1f}%, Ничья {pred.get('draw_prob', 0)*100:.1f}%, Гости {pred.get('away_win_prob', 0)*100:.1f}%\n"
                except Exception as e:
                    logger.error(f"Ошибка получения контекста: {e}")
            
            # Создаем промпт для GPT
            full_prompt = f"""Ты - ассистент для системы прогнозирования футбольных матчей.

{context_info if context_info else ""}

Пользователь спрашивает: {user_message}

Пожалуйста, ответь на вопрос пользователя, используя доступный контекст о матче.
Будь полезным и профессиональным."""

            # Если GPT доступен, отправляем ответ с потоком
            if gpt_service.client:
                try:
                    # Отправляем сообщение о начале генерации
                    await manager.send_personal_message(
                        json.dumps({
                            "type": "start",
                            "content": ""
                        }),
                        websocket
                    )
                    
                    # Получаем ответ от GPT с потоком
                    stream = gpt_service.client.chat.completions.create(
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
                        max_tokens=1000,
                        temperature=0.7,
                        stream=True  # Включаем стриминг
                    )
                    
                    # Отправляем ответ по частям
                    full_response = ""
                    for chunk in stream:
                        if chunk.choices[0].delta.content:
                            content = chunk.choices[0].delta.content
                            full_response += content
                            
                            # Отправляем каждую часть ответа
                            await manager.send_personal_message(
                                json.dumps({
                                    "type": "chunk",
                                    "content": content
                                }),
                                websocket
                            )
                    
                    # Отправляем сигнал о завершении
                    await manager.send_personal_message(
                        json.dumps({
                            "type": "done",
                            "content": "",
                            "full_response": full_response
                        }),
                        websocket
                    )
                    
                except Exception as e:
                    logger.error(f"Ошибка при обращении к GPT: {e}")
                    await manager.send_personal_message(
                        json.dumps({
                            "type": "error",
                            "content": f"Извините, возникла ошибка при обращении к GPT: {str(e)}"
                        }),
                        websocket
                    )
            else:
                # Fallback ответ
                await manager.send_personal_message(
                    json.dumps({
                        "type": "error",
                        "content": "GPT API не настроен. Используйте настройки для подключения OpenAI API."
                    }),
                    websocket
                )
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("Клиент отключился от WebSocket")
    
    except Exception as e:
        logger.error(f"Ошибка в WebSocket: {e}")
        manager.disconnect(websocket)
        await manager.send_personal_message(
            json.dumps({
                "type": "error",
                "content": f"Произошла ошибка: {str(e)}"
            }),
            websocket
        )
