#!/usr/bin/env python3
"""
Скрипт для запуска Football Prediction System
"""

import subprocess
import sys
import time
import os
import signal
from pathlib import Path

def check_dependencies():
    """Проверка зависимостей"""
    print("🔍 Проверка зависимостей...")
    
    # Проверяем Python
    if sys.version_info < (3, 8):
        print("❌ Требуется Python 3.8 или выше")
        return False
    
    # Проверяем pip
    try:
        subprocess.run([sys.executable, "-m", "pip", "--version"], check=True, capture_output=True)
    except subprocess.CalledProcessError:
        print("❌ pip не найден")
        return False
    
    # Проверяем Node.js
    try:
        subprocess.run(["node", "--version"], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Node.js не найден. Установите Node.js для работы frontend")
        return False
    
    # Проверяем npm
    try:
        subprocess.run(["npm", "--version"], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ npm не найден")
        return False
    
    print("✅ Все зависимости найдены")
    return True

def install_backend_dependencies():
    """Установка зависимостей backend"""
    print("\n📦 Установка backend зависимостей...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("✅ Backend зависимости установлены")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка установки backend зависимостей: {e}")
        return False

def install_frontend_dependencies():
    """Установка зависимостей frontend"""
    print("\n📦 Установка frontend зависимостей...")
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("❌ Папка frontend не найдена")
        return False
    
    try:
        subprocess.run(["npm", "install"], cwd=frontend_dir, check=True)
        print("✅ Frontend зависимости установлены")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка установки frontend зависимостей: {e}")
        return False

def start_backend():
    """Запуск backend"""
    print("\n🚀 Запуск backend сервера...")
    try:
        # Запускаем backend в фоновом режиме
        backend_process = subprocess.Popen([sys.executable, "main.py"])
        print("✅ Backend сервер запущен на http://127.0.0.1:8000")
        return backend_process
    except Exception as e:
        print(f"❌ Ошибка запуска backend: {e}")
        return None

def start_frontend():
    """Запуск frontend"""
    print("\n🚀 Запуск frontend сервера...")
    frontend_dir = Path("frontend")
    try:
        # Запускаем frontend в фоновом режиме
        frontend_process = subprocess.Popen(["npm", "start"], cwd=frontend_dir)
        print("✅ Frontend сервер запущен на http://localhost:3000")
        return frontend_process
    except Exception as e:
        print(f"❌ Ошибка запуска frontend: {e}")
        return None

def main():
    """Главная функция"""
    print("🏆 Football Prediction System - Запуск")
    print("=" * 50)
    
    # Проверяем зависимости
    if not check_dependencies():
        print("\n❌ Не все зависимости установлены. Установите их и попробуйте снова.")
        return
    
    # Устанавливаем зависимости
    if not install_backend_dependencies():
        return
    
    if not install_frontend_dependencies():
        return
    
    # Запускаем сервисы
    backend_process = start_backend()
    if not backend_process:
        return
    
    # Ждем немного, чтобы backend запустился
    print("\n⏳ Ожидание запуска backend...")
    time.sleep(3)
    
    frontend_process = start_frontend()
    if not frontend_process:
        backend_process.terminate()
        return
    
    print("\n🎉 Система запущена!")
    print("\n📱 Доступные URL:")
    print("   • Frontend: http://localhost:3000")
    print("   • Backend API: http://127.0.0.1:8000")
    print("   • API Docs: http://127.0.0.1:8000/docs")
    
    print("\n💡 Для остановки нажмите Ctrl+C")
    
    try:
        # Ждем завершения процессов
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 Остановка системы...")
        
        # Завершаем процессы
        if backend_process:
            backend_process.terminate()
            print("✅ Backend остановлен")
        
        if frontend_process:
            frontend_process.terminate()
            print("✅ Frontend остановлен")
        
        print("👋 Система остановлена")

if __name__ == "__main__":
    main()

