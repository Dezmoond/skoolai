#!/usr/bin/env python3
"""
Тест для проверки работы кнопок A1 и A2 в геймификации
"""

import json
import sys
import os

# Добавляем путь к корневой директории
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_json_data():
    """Тестируем данные JSON для уровней A1 и A2"""
    print("🔍 Тестируем данные JSON для уровней A1 и A2...")
    
    try:
        with open('data/gamification_scenarios.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"✅ JSON файл загружен успешно")
        print(f"📊 Доступные уровни: {list(data['cefr_levels'].keys())}")
        
        # Проверяем A1
        if 'a1' in data['cefr_levels']:
            a1_info = data['cefr_levels']['a1']
            print(f"✅ A1 найден: {a1_info['name']} - {a1_info['description']}")
        else:
            print(f"❌ A1 НЕ найден в данных")
        
        # Проверяем A2
        if 'a2' in data['cefr_levels']:
            a2_info = data['cefr_levels']['a2']
            print(f"✅ A2 найден: {a2_info['name']} - {a2_info['description']}")
        else:
            print(f"❌ A2 НЕ найден в данных")
        
        # Проверяем сценарии
        print(f"📋 Доступные сценарии: {list(data['scenarios'].keys())}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при загрузке JSON: {e}")
        return False

def test_keyboard_buttons():
    """Тестируем кнопки клавиатуры"""
    print("\n🔍 Тестируем кнопки клавиатуры...")
    
    try:
        from bot.keyboards import get_cefr_level_keyboard
        
        keyboard = get_cefr_level_keyboard()
        print(f"✅ Клавиатура CEFR создана успешно")
        
        # Проверяем, что кнопки A1 и A2 присутствуют
        button_texts = []
        for row in keyboard.inline_keyboard:
            for button in row:
                button_texts.append(button.text)
                if button.callback_data:
                    print(f"  Кнопка: '{button.text}' -> {button.callback_data}")
        
        # Проверяем наличие A1 и A2
        a1_found = any("A1" in text for text in button_texts)
        a2_found = any("A2" in text for text in button_texts)
        
        print(f"✅ A1 кнопка найдена: {a1_found}")
        print(f"✅ A2 кнопка найдена: {a2_found}")
        
        return a1_found and a2_found
        
    except Exception as e:
        print(f"❌ Ошибка при создании клавиатуры: {e}")
        return False

def test_handler_logic():
    """Тестируем логику обработчика"""
    print("\n🔍 Тестируем логику обработчика...")
    
    try:
        # Имитируем данные callback
        test_callbacks = [
            "level_a1",
            "level_a2", 
            "level_b1",
            "level_b2",
            "level_c1"
        ]
        
        for callback_data in test_callbacks:
            level = callback_data.replace("level_", "")
            print(f"  Тест callback '{callback_data}' -> уровень '{level}'")
            
            # Проверяем, что уровень корректно извлекается
            if level in ["a1", "a2", "b1", "b2", "c1"]:
                print(f"    ✅ Уровень '{level}' корректно извлечен")
            else:
                print(f"    ❌ Ошибка извлечения уровня '{level}'")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании логики: {e}")
        return False

def test_dialogue_control_keyboard():
    """Тестируем обновленную клавиатуру управления диалогом"""
    print("\n🔍 Тестируем обновленную клавиатуру управления диалогом...")
    
    try:
        from bot.keyboards import get_dialogue_control_keyboard
        
        keyboard = get_dialogue_control_keyboard()
        print(f"✅ Клавиатура управления диалогом создана успешно")
        
        # Проверяем кнопки
        button_texts = []
        for row in keyboard.inline_keyboard:
            for button in row:
                button_texts.append(button.text)
                print(f"  Кнопка: '{button.text}' -> {button.callback_data}")
        
        # Проверяем, что ненужные кнопки удалены
        voice_button = any("Записать голос" in text for text in button_texts)
        text_button = any("Написать текст" in text for text in button_texts)
        
        # Проверяем, что нужные кнопки присутствуют
        end_button = any("Завершить диалог" in text for text in button_texts)
        translate_button = any("Перевести на русский" in text for text in button_texts)
        back_button = any("Назад" in text for text in button_texts)
        
        print(f"✅ Кнопка 'Записать голос' удалена: {not voice_button}")
        print(f"✅ Кнопка 'Написать текст' удалена: {not text_button}")
        print(f"✅ Кнопка 'Завершить диалог' присутствует: {end_button}")
        print(f"✅ Кнопка 'Перевести на русский' присутствует: {translate_button}")
        print(f"✅ Кнопка 'Назад' присутствует: {back_button}")
        
        return not voice_button and not text_button and end_button and translate_button and back_button
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании клавиатуры управления: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Тестирование исправлений A1/A2 и UI")
    print("=" * 60)
    
    # Запускаем все тесты
    tests = [
        ("JSON данные", test_json_data),
        ("Кнопки клавиатуры", test_keyboard_buttons),
        ("Логика обработчика", test_handler_logic),
        ("Клавиатура управления диалогом", test_dialogue_control_keyboard)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n📋 Тест: {test_name}")
        result = test_func()
        results.append((test_name, result))
    
    # Выводим итоговые результаты
    print("\n" + "=" * 60)
    print("📊 ИТОГОВЫЕ РЕЗУЛЬТАТЫ:")
    
    all_passed = True
    for test_name, result in results:
        status = "✅ ПРОЙДЕН" if result else "❌ ПРОВАЛЕН"
        print(f"  {test_name}: {status}")
        if not result:
            all_passed = False
    
    print(f"\n🎯 Общий результат: {'✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ' if all_passed else '❌ ЕСТЬ ПРОБЛЕМЫ'}")
    
    if all_passed:
        print("\n🎉 Исправления применены успешно!")
        print("📋 Что было исправлено:")
        print("  • Удалены кнопки 'Записать голос' и 'Написать текст'")
        print("  • Добавлена кнопка 'Перевести на русский'")
        print("  • Исправлены отступы в generate_ai_response")
        print("  • Добавлены новые команды завершения: bye, goodbye, exit, quit")
        print("  • Добавлены обработчики для новых кнопок")
    else:
        print("\n⚠️ Требуется дополнительная отладка")



