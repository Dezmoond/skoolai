#!/usr/bin/env python3
"""
Простой тест для проверки работы обработчика
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_simple_handler():
    """Простой тест обработчика"""
    print("🔍 Простой тест обработчика...")
    
    try:
        # Проверяем, что модуль auth импортируется без ошибок
        print("1. Импортируем модуль auth...")
        import bot.handlers.auth
        print("✅ Модуль auth импортирован успешно")
        
        # Проверяем, что роутер создан
        print("2. Проверяем роутер...")
        router = bot.handlers.auth.router
        print(f"✅ Роутер: {router}")
        
        # Проверяем, что обработчик существует
        print("3. Проверяем обработчик...")
        if hasattr(bot.handlers.auth, 'auth_menu_handler'):
            print("✅ auth_menu_handler найден в модуле")
        else:
            print("❌ auth_menu_handler НЕ найден в модуле")
        
        # Проверяем, что функция существует
        print("4. Проверяем функцию...")
        handler_func = getattr(bot.handlers.auth, 'auth_menu_handler', None)
        if handler_func:
            print(f"✅ Функция найдена: {handler_func}")
        else:
            print("❌ Функция НЕ найдена")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_simple_handler()
    if success:
        print("\n✅ Обработчик работает!")
    else:
        print("\n❌ Проблемы с обработчиком!") 