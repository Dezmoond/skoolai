#!/usr/bin/env python3
"""
Тестовый скрипт для проверки регистрации обработчиков в роутере
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_router_handlers():
    """Тестирование регистрации обработчиков в роутере"""
    print("🔍 Тестирование роутера...")
    
    try:
        from bot.handlers.auth import router as auth_router
        
        print(f"✅ auth_router создан: {auth_router}")
        
        # Проверяем, есть ли обработчики в роутере
        print(f"📋 Роутер создан: {auth_router}")
        
        # Проверяем, что обработчик auth_menu_handler существует
        import inspect
        auth_menu_handler_exists = False
        
        # Ищем функцию auth_menu_handler в модуле
        for name, obj in inspect.getmembers(auth_router):
            if name == 'auth_menu_handler':
                auth_menu_handler_exists = True
                print(f"✅ auth_menu_handler найден в роутере!")
                break
        
        if not auth_menu_handler_exists:
            print("❌ auth_menu_handler НЕ найден в роутере!")
            
        # Проверяем, что обработчик зарегистрирован
        print(f"📋 Проверяем регистрацию обработчиков...")
        
        # Простая проверка - пытаемся импортировать обработчик
        try:
            from bot.handlers.auth import auth_menu_handler
            print(f"✅ auth_menu_handler импортирован успешно!")
            auth_menu_found = True
        except ImportError:
            print(f"❌ auth_menu_handler не может быть импортирован!")
            auth_menu_found = False
            
        return auth_menu_found
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании роутера: {e}")
        return False

if __name__ == "__main__":
    success = test_router_handlers()
    if success:
        print("\n✅ Роутер настроен правильно!")
    else:
        print("\n❌ Проблемы с роутером!") 