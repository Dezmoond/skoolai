#!/usr/bin/env python3
"""
Тест OpenAI API
"""

import asyncio
import sys
import os

# Добавляем путь к проекту
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from bot.utils import get_gamification_response

async def test_openai():
    """Тестируем OpenAI API"""
    
    print("🧪 Тестирование OpenAI API...")
    
    # Тест 1: Простой запрос
    print("\n1. Тестируем простой запрос...")
    try:
        response = await get_gamification_response("Ты - учитель английского. Уровень студента: A1. Студент говорит: 'Hello'")
        print(f"✅ Ответ получен: {response[:100]}...")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    
    # Тест 2: Запрос для начала диалога
    print("\n2. Тестируем запрос для начала диалога...")
    try:
        start_prompt = """Ты - терпеливый учитель английского языка. Уровень студента: A1.
Используй ОЧЕНЬ простые фразы, базовую лексику, короткие предложения.
Примеры: "Hello! How are you?", "What is your name?", "Do you like English?"
Задавай простые вопросы, поощряй студента. Ограничь ответ 1-2 простыми предложениями.
НИКОГДА не отвечай на русском языке в диалоге.

Это начало ролевой игры. Предложи обстоятельства и начни диалог.

Сценарий: 👨‍🎓 Ученик ↔️ AI Учитель
Описание: Вы - ученик, который изучает английский язык. AI - ваш учитель английского.
Контекст: You are in a role-play situation

Сначала кратко опиши ситуацию на русском языке (1-2 предложения), затем начни диалог на английском языке, следуя указанным правилам и роли.

Пример формата:
"Ситуация: Вы пришли на прием к врачу. Врач приветствует вас и спрашивает о самочувствии.
Hello! How are you feeling today? What brings you to the clinic?"

ВАЖНО: Отвечай ТОЛЬКО в указанном формате - сначала русское описание, потом английский диалог."""
        
        response = await get_gamification_response(start_prompt)
        print(f"✅ Ответ для начала диалога: {response[:200]}...")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    
    print("\n🎉 Тестирование завершено!")

if __name__ == "__main__":
    asyncio.run(test_openai())



