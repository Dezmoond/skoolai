#!/usr/bin/env python3
"""
Тестовый скрипт для проверки геймификации
"""

import asyncio
import json
import sys
import os

# Добавляем путь к проекту
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from bot.handlers.gamification import load_gamification_data, generate_ai_response
from aiogram.types import Message
from datetime import datetime

async def test_gamification():
    """Тестируем функции геймификации"""
    
    print("🧪 Тестирование геймификации...")
    
    # Тест 1: Загрузка данных
    print("\n1. Тестируем загрузку данных...")
    data = load_gamification_data()
    if data:
        print("✅ Данные загружены успешно")
        print(f"   Доступные сценарии: {list(data['scenarios'].keys())}")
        print(f"   Доступные уровни: {list(data['cefr_levels'].keys())}")
    else:
        print("❌ Ошибка загрузки данных")
        return
    
    # Тест 2: Проверяем уровни A1 и A2
    print("\n2. Проверяем уровни A1 и A2...")
    for level in ["a1", "a2"]:
        if level in data["cefr_levels"]:
            level_info = data["cefr_levels"][level]
            print(f"✅ Уровень {level.upper()}: {level_info['name']}")
        else:
            print(f"❌ Уровень {level.upper()} не найден")
    
    # Тест 3: Тестируем генерацию AI ответа для A1
    print("\n3. Тестируем генерацию AI ответа для A1...")
    try:
        # Создаем фиктивное сообщение
        fake_message = Message(text="[START_DIALOGUE]")
        fake_message.from_user = type('User', (), {'id': 123})()
        
        # Создаем данные диалога
        dialogue_info = {
            "scenario": "student_teacher",
            "level": "a1",
            "custom_roles": False,
            "messages": []
        }
        
        # Генерируем ответ
        response = await generate_ai_response(fake_message, dialogue_info)
        print(f"✅ AI ответ для A1 сгенерирован:")
        print(f"   {response[:100]}...")
        
    except Exception as e:
        print(f"❌ Ошибка генерации AI ответа: {e}")
    
    # Тест 4: Тестируем генерацию AI ответа для A2
    print("\n4. Тестируем генерацию AI ответа для A2...")
    try:
        dialogue_info["level"] = "a2"
        response = await generate_ai_response(fake_message, dialogue_info)
        print(f"✅ AI ответ для A2 сгенерирован:")
        print(f"   {response[:100]}...")
        
    except Exception as e:
        print(f"❌ Ошибка генерации AI ответа: {e}")
    
    print("\n🎉 Тестирование завершено!")

if __name__ == "__main__":
    asyncio.run(test_gamification())



