"""
Сервис очереди для обработки множественных запросов
Обеспечивает приоритизацию и управление нагрузкой
"""

import asyncio
import time
from typing import Dict, Any, Callable, Optional
from dataclasses import dataclass, field
from enum import Enum
import json
from datetime import datetime

class Priority(Enum):
    """Приоритеты задач"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4

@dataclass
class QueueTask:
    """Задача в очереди"""
    id: str
    task_type: str
    priority: Priority
    data: Dict[str, Any]
    callback: Optional[Callable] = None
    created_at: float = field(default_factory=time.time)
    attempts: int = 0
    max_attempts: int = 3
    delay_seconds: int = 0

class QueueService:
    def __init__(self, max_concurrent: int = 5):
        self.max_concurrent = max_concurrent
        self.queue = asyncio.PriorityQueue()
        self.running_tasks = set()
        self.completed_tasks = {}
        self.failed_tasks = {}
        self.is_running = False
        self.stats = {
            'processed': 0,
            'failed': 0,
            'queued': 0
        }
    
    async def start(self):
        """Запускает обработчик очереди"""
        if self.is_running:
            return
        
        self.is_running = True
        print("🚀 Очередь обработки запущена")
        
        # Запускаем обработчик
        asyncio.create_task(self._process_queue())
    
    async def stop(self):
        """Останавливает обработчик очереди"""
        self.is_running = False
        print("⏹️ Очередь обработки остановлена")
    
    async def add_task(self, task: QueueTask) -> str:
        """Добавляет задачу в очередь"""
        # Вычисляем приоритет (меньше число = выше приоритет)
        priority_value = (Priority.URGENT.value - task.priority.value) * 1000 + task.created_at
        
        await self.queue.put((priority_value, task))
        self.stats['queued'] += 1
        
        print(f"📝 Задача добавлена: {task.task_type} (приоритет: {task.priority.name})")
        return task.id
    
    async def _process_queue(self):
        """Обрабатывает очередь задач"""
        while self.is_running:
            try:
                # Ждем задачу с таймаутом
                try:
                    priority, task = await asyncio.wait_for(self.queue.get(), timeout=1.0)
                except asyncio.TimeoutError:
                    continue
                
                # Проверяем лимит одновременных задач
                if len(self.running_tasks) >= self.max_concurrent:
                    # Возвращаем задачу в очередь
                    await self.queue.put((priority, task))
                    await asyncio.sleep(0.1)
                    continue
                
                # Обрабатываем задачу
                asyncio.create_task(self._execute_task(task))
                
            except Exception as e:
                print(f"❌ Ошибка обработки очереди: {e}")
                await asyncio.sleep(1)
    
    async def _execute_task(self, task: QueueTask):
        """Выполняет задачу"""
        task_id = f"{task.task_type}_{task.id}"
        self.running_tasks.add(task_id)
        
        try:
            print(f"⚡ Выполняется: {task.task_type} (ID: {task.id})")
            
            # Применяем задержку если нужно
            if task.delay_seconds > 0:
                await asyncio.sleep(task.delay_seconds)
            
            # Выполняем задачу в зависимости от типа
            result = await self._execute_task_by_type(task)
            
            # Сохраняем результат
            self.completed_tasks[task.id] = {
                'result': result,
                'completed_at': time.time(),
                'task_type': task.task_type
            }
            
            self.stats['processed'] += 1
            print(f"✅ Задача выполнена: {task.task_type} (ID: {task.id})")
            
            # Вызываем callback если есть
            if task.callback:
                try:
                    await task.callback(result)
                except Exception as e:
                    print(f"❌ Ошибка callback: {e}")
            
        except Exception as e:
            print(f"❌ Ошибка выполнения задачи {task.task_type}: {e}")
            
            # Увеличиваем счетчик попыток
            task.attempts += 1
            
            if task.attempts < task.max_attempts:
                # Повторяем задачу
                task.delay_seconds = min(task.delay_seconds * 2, 60)  # Экспоненциальная задержка
                await self.add_task(task)
                print(f"🔄 Повтор задачи: {task.task_type} (попытка {task.attempts + 1})")
            else:
                # Задача провалена
                self.failed_tasks[task.id] = {
                    'error': str(e),
                    'attempts': task.attempts,
                    'failed_at': time.time(),
                    'task_type': task.task_type
                }
                self.stats['failed'] += 1
                print(f"💥 Задача провалена: {task.task_type} (ID: {task.id})")
        
        finally:
            self.running_tasks.discard(task_id)
    
    async def _execute_task_by_type(self, task: QueueTask) -> Any:
        """Выполняет задачу по типу"""
        task_type = task.task_type
        data = task.data
        
        if task_type == "prediction":
            # Обработка прогноза
            from services.ml_service import MLModelService
            from services.gpt_service import GPTAnalysisService
            
            ml_service = MLModelService()
            gpt_service = GPTAnalysisService()
            
            home_team = data.get('home_team')
            away_team = data.get('away_team')
            
            # XGBoost прогноз
            xgboost_result = ml_service.predict_match_outcome(home_team, away_team)
            
            # GPT анализ
            gpt_analysis = gpt_service.analyze_match(home_team, away_team, xgboost_result)
            
            return {
                'xgboost': xgboost_result,
                'gpt': gpt_analysis,
                'processed_at': datetime.now().isoformat()
            }
        
        elif task_type == "data_collection":
            # Сбор данных от API
            from services.enhanced_api_service import enhanced_api_service
            
            home_team = data.get('home_team')
            away_team = data.get('away_team')
            venue = data.get('venue')
            
            context = await enhanced_api_service.get_match_context(home_team, away_team, venue)
            return context
        
        elif task_type == "cache_warmup":
            # Прогрев кэша
            from services.cache_service import cache_service
            
            teams = data.get('teams', [])
            await cache_service.warmup_cache(teams)
            return {'warmed_up_teams': len(teams)}
        
        else:
            raise ValueError(f"Неизвестный тип задачи: {task_type}")
    
    def get_stats(self) -> Dict:
        """Получает статистику очереди"""
        return {
            'queue_size': self.queue.qsize(),
            'running_tasks': len(self.running_tasks),
            'completed_tasks': len(self.completed_tasks),
            'failed_tasks': len(self.failed_tasks),
            'stats': self.stats,
            'is_running': self.is_running
        }
    
    def get_task_result(self, task_id: str) -> Optional[Dict]:
        """Получает результат задачи"""
        if task_id in self.completed_tasks:
            return self.completed_tasks[task_id]
        elif task_id in self.failed_tasks:
            return self.failed_tasks[task_id]
        return None
    
    async def clear_completed_tasks(self):
        """Очищает завершенные задачи"""
        self.completed_tasks.clear()
        self.failed_tasks.clear()
        print("🧹 Завершенные задачи очищены")
    
    async def retry_failed_task(self, task_id: str) -> bool:
        """Повторяет проваленную задачу"""
        if task_id not in self.failed_tasks:
            return False
        
        failed_task = self.failed_tasks[task_id]
        
        # Создаем новую задачу на основе проваленной
        new_task = QueueTask(
            id=task_id,
            task_type=failed_task['task_type'],
            priority=Priority.NORMAL,
            data={},  # Нужно восстановить данные
            max_attempts=3
        )
        
        await self.add_task(new_task)
        del self.failed_tasks[task_id]
        return True

# Глобальный экземпляр очереди
queue_service = QueueService()
