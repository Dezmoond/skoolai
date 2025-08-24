#!/usr/bin/env python3
"""
Тест исправлений геймификации
"""

import asyncio
import sys
import os

# Добавляем путь к проекту
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from bot.utils import get_gamification_response

async def test_gamification_fix():
    """Тестируем исправления геймификации"""
    
    print("🧪 Тестирование исправлений геймификации...")
    
    # Тест 1: Проверяем функцию get_gamification_response
    print("\n1. Тестируем get_gamification_response...")
    
    test_prompts = [
        "Ты - учитель английского. Уровень студента: B1. Студент говорит: 'Hello, how are you?'",
        "Ты - врач. Уровень пациента: A2. Пациент говорит: 'I have headache'",
        "Ты - продавец. Уровень покупателя: B2. Покупатель говорит: 'I want to buy a laptop'"
    ]
    
    for i, prompt in enumerate(test_prompts, 1):
        try:
            response = await get_gamification_response(prompt)
            print(f"✅ Тест {i}: {response[:50]}...")
        except Exception as e:
            print(f"❌ Тест {i} ошибка: {e}")
    
    print("\n🎉 Тестирование завершено!")

if __name__ == "__main__":
    asyncio.run(test_gamification_fix())



