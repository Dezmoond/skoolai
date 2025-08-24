#!/usr/bin/env python3
"""
Простой тест новой логики геймификации
"""

import asyncio
import sys
import os

# Добавляем путь к проекту
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from bot.handlers.gamification import load_gamification_data

async def test_gamification_simple():
    """Тестируем новую логику геймификации"""
    
    print("🧪 Тестирование новой логики геймификации...")
    
    # Тест 1: Загрузка данных
    print("\n1. Тестируем загрузку данных...")
    data = load_gamification_data()
    if data:
        print("✅ Данные загружены успешно")
        print(f"   Доступные сценарии: {list(data['scenarios'].keys())}")
        print(f"   Доступные уровни: {list(data['cefr_levels'].keys())}")
        
        # Проверяем уровни A1 и A2
        print("\n2. Проверяем уровни A1 и A2...")
        for level in ["a1", "a2"]:
            if level in data["cefr_levels"]:
                level_info = data["cefr_levels"][level]
                print(f"✅ Уровень {level.upper()}: {level_info['name']}")
            else:
                print(f"❌ Уровень {level.upper()} не найден")
    else:
        print("❌ Ошибка загрузки данных")
    
    print("\n🎉 Тестирование завершено!")

if __name__ == "__main__":
    asyncio.run(test_gamification_simple())



