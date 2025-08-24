#!/usr/bin/env python3
"""
Тестовый скрипт для проверки исправления проблемы с подсчетом статистики письма
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from bot.statistics import UserStatistics
from config import CURRENT_LESSON_ID

def test_writing_statistics():
    """Тестирует исправление статистики письма"""
    print("🧪 Тестирование исправления статистики письма...")
    
    # Создаем экземпляр статистики
    stats = UserStatistics()
    
    # Тестовый пользователь
    test_user_id = 999999
    
    # Очищаем данные тестового пользователя
    stats.clear_user_data(test_user_id, CURRENT_LESSON_ID)
    
    # Симулируем прохождение блока письма
    print("\n1. Симулируем добавление попыток письма...")
    
    # Добавляем попытки (как будто пользователь составил предложения)
    stats.add_writing_attempt(test_user_id, "sentences", "data", True, CURRENT_LESSON_ID)
    stats.add_writing_attempt(test_user_id, "sentences", "save", True, CURRENT_LESSON_ID)
    
    print("   ✅ Добавлены 2 попытки с is_correct=True")
    
    # Проверяем статистику до обновления
    print("\n2. Проверяем статистику до обновления...")
    correct_before, total_before = stats.get_writing_block_score(test_user_id, "sentences", CURRENT_LESSON_ID)
    print(f"   📊 До обновления: {correct_before}/{total_before}")
    
    # Обновляем счет (как это делает show_writing_sentence_task)
    print("\n3. Обновляем счет через update_block_score...")
    stats.update_block_score(test_user_id, CURRENT_LESSON_ID, "writing", "sentences", 2, 2)
    
    # Проверяем статистику после обновления
    print("\n4. Проверяем статистику после обновления...")
    correct_after, total_after = stats.get_writing_block_score(test_user_id, "sentences", CURRENT_LESSON_ID)
    print(f"   📊 После обновления: {correct_after}/{total_after}")
    
    # Проверяем данные в JSON
    print("\n5. Проверяем данные в JSON...")
    lesson_stats = stats.get_lesson_stats(test_user_id, CURRENT_LESSON_ID)
    writing_data = lesson_stats["blocks"].get("writing_sentences", {})
    
    print(f"   📄 correct_count: {writing_data.get('correct_count', 'НЕТ')}")
    print(f"   📄 total_count: {writing_data.get('total_count', 'НЕТ')}")
    print(f"   📄 attempts: {len(writing_data.get('attempts', []))} попыток")
    
    # Проверяем результат
    if correct_after == 2 and total_after == 2:
        print("\n✅ ТЕСТ ПРОЙДЕН! Статистика корректно показывает 2/2")
        return True
    else:
        print(f"\n❌ ТЕСТ ПРОВАЛЕН! Ожидалось 2/2, получено {correct_after}/{total_after}")
        return False

def test_simple_writing_check():
    """Тестирует исправление функции simple_writing_check"""
    print("\n🧪 Тестирование исправления simple_writing_check...")
    
    # Импортируем функцию
    from bot.utils import simple_writing_check
    import asyncio
    
    async def test():
        # Тест правильного предложения
        result = await simple_writing_check("I am learning data science", "sentence")
        print(f"   📝 Тест правильного предложения:")
        print(f"      Результат: {result[:50]}...")
        print(f"      Содержит ✅: {'✅' in result}")
        
        # Тест неправильного предложения
        result2 = await simple_writing_check("Hi", "sentence")
        print(f"   📝 Тест неправильного предложения:")
        print(f"      Результат: {result2[:50]}...")
        print(f"      Содержит ❌: {'❌' in result2}")
        
        return '✅' in result and '❌' in result2
    
    result = asyncio.run(test())
    if result:
        print("   ✅ ТЕСТ ПРОЙДЕН! Эмодзи корректно добавлены")
    else:
        print("   ❌ ТЕСТ ПРОВАЛЕН! Эмодзи не найдены")
    
    return result

if __name__ == "__main__":
    print("🚀 Запуск тестов исправления статистики письма...")
    
    test1_passed = test_writing_statistics()
    test2_passed = test_simple_writing_check()
    
    if test1_passed and test2_passed:
        print("\n🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ! Исправления работают корректно.")
    else:
        print("\n⚠️  НЕКОТОРЫЕ ТЕСТЫ ПРОВАЛЕНЫ. Проверьте исправления.") 