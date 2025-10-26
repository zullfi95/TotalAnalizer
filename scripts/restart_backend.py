#!/usr/bin/env python3
"""
Перезапуск backend сервера
"""

import subprocess
import time
import requests
import sys

def kill_python_processes():
    """Остановить все процессы Python"""
    try:
        # На Windows
        subprocess.run(["taskkill", "/F", "/IM", "python.exe"], 
                      capture_output=True, text=True)
        print("Остановлены процессы Python")
    except Exception as e:
        print(f"Ошибка остановки процессов: {e}")

def start_backend():
    """Запустить backend"""
    try:
        print("Запуск backend сервера...")
        process = subprocess.Popen([
            sys.executable, "main.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        # Ждем немного для запуска
        time.sleep(3)
        
        # Проверяем, что сервер запустился
        try:
            response = requests.get("http://127.0.0.1:8000/health", timeout=5)
            if response.status_code == 200:
                print("Backend успешно запущен!")
                return process
            else:
                print(f"Backend не отвечает: {response.status_code}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"Ошибка подключения к backend: {e}")
            return None
            
    except Exception as e:
        print(f"Ошибка запуска backend: {e}")
        return None

def test_demo_data():
    """Тестирование демо-данных после перезапуска"""
    try:
        print("\nТестирование демо-данных...")
        response = requests.post(
            "http://127.0.0.1:8000/matches/sync", 
            json={"days_ahead": 7},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"Синхронизация: {data}")
            return True
        else:
            print(f"Ошибка синхронизации: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"Ошибка тестирования: {e}")
        return False

def main():
    print("Перезапуск backend сервера...")
    
    # Останавливаем процессы
    kill_python_processes()
    time.sleep(2)
    
    # Запускаем backend
    process = start_backend()
    if not process:
        print("Не удалось запустить backend")
        return
    
    # Тестируем демо-данные
    if test_demo_data():
        print("\nBackend перезапущен и демо-данные работают!")
        print("Теперь обновите страницу в браузере")
    else:
        print("\nBackend запущен, но демо-данные не работают")

if __name__ == "__main__":
    main()
