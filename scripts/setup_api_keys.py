#!/usr/bin/env python3
"""
Скрипт для настройки API ключей для системы прогнозирования футбола
"""

import os
import sys
from pathlib import Path

def setup_api_keys():
    """Настройка API ключей"""
    print("🔧 Настройка API ключей для Football Prediction System")
    print("=" * 60)
    
    # Проверяем существование .env файла
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ Файл .env не найден. Создаем новый...")
        env_file.touch()
    
    # Читаем существующие переменные
    env_vars = {}
    if env_file.exists():
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                if '=' in line and not line.strip().startswith('#'):
                    key, value = line.strip().split('=', 1)
                    env_vars[key] = value
    
    print("\n📋 Текущие настройки API:")
    print(f"OpenAI API Key: {'✅ Настроен' if env_vars.get('OPENAI_API_KEY') else '❌ Не настроен'}")
    print(f"Football Data API: {'✅ Настроен' if env_vars.get('FOOTBALL_DATA_API_KEY') else '❌ Не настроен'}")
    print(f"API Sports: {'✅ Настроен' if env_vars.get('API_SPORTS_KEY') else '❌ Не настроен'}")
    
    print("\n🔑 Настройка API ключей:")
    print("1. Football-Data.org (БЕСПЛАТНО)")
    print("   - Зарегистрируйтесь на: https://www.football-data.org/client/register")
    print("   - Получите бесплатный API ключ")
    print("   - Лимит: 10 запросов в минуту")
    
    print("\n2. API-Sports (ПЛАТНО)")
    print("   - Зарегистрируйтесь на: https://www.api-football.com/")
    print("   - Более детальные данные")
    print("   - Лимит: зависит от тарифа")
    
    print("\n3. OpenAI API (УЖЕ НАСТРОЕН)")
    print("   - Используется для GPT анализа")
    print("   - Ключ уже настроен в системе")
    
    # Запрашиваем ключи
    new_vars = {}
    
    if not env_vars.get('FOOTBALL_DATA_API_KEY') or env_vars.get('FOOTBALL_DATA_API_KEY') == 'your_football_data_key_here':
        fd_key = input("\n🔑 Введите Football-Data.org API ключ (или Enter для пропуска): ").strip()
        if fd_key:
            new_vars['FOOTBALL_DATA_API_KEY'] = fd_key
    
    if not env_vars.get('API_SPORTS_KEY') or not env_vars.get('API_SPORTS_KEY'):
        as_key = input("🔑 Введите API-Sports ключ (или Enter для пропуска): ").strip()
        if as_key:
            new_vars['API_SPORTS_KEY'] = as_key
    
    # Обновляем .env файл
    if new_vars:
        print("\n💾 Сохранение настроек...")
        
        # Читаем существующий файл
        lines = []
        if env_file.exists():
            with open(env_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        
        # Обновляем переменные
        updated_lines = []
        updated_keys = set()
        
        for line in lines:
            if '=' in line and not line.strip().startswith('#'):
                key = line.split('=')[0].strip()
                if key in new_vars:
                    updated_lines.append(f"{key}={new_vars[key]}\n")
                    updated_keys.add(key)
                else:
                    updated_lines.append(line)
            else:
                updated_lines.append(line)
        
        # Добавляем новые переменные
        for key, value in new_vars.items():
            if key not in updated_keys:
                updated_lines.append(f"{key}={value}\n")
        
        # Записываем обновленный файл
        with open(env_file, 'w', encoding='utf-8') as f:
            f.writelines(updated_lines)
        
        print("✅ Настройки сохранены!")
    else:
        print("ℹ️  Настройки не изменены")
    
    print("\n🚀 Следующие шаги:")
    print("1. Запустите backend: python main.py")
    print("2. Запустите frontend: cd frontend && npm start")
    print("3. Откройте http://localhost:3000")
    
    print("\n📊 Демо-режим:")
    print("Если API ключи не настроены, система будет использовать демо-данные")
    print("с командами Лиги Чемпионов для тестирования")

if __name__ == "__main__":
    setup_api_keys()

