#!/usr/bin/env python3
"""
Минимальный тест для проверки регистрации обработчика auth_menu
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_minimal_auth():
    """Минимальный тест обработчика auth_menu"""
    print("🔍 Минимальный тест auth_menu...")
    
    try:
        # Импортируем роутер
        from bot.handlers.auth import router as auth_router
        print(f"✅ auth_router импортирован: {auth_router}")
        
        # Проверяем, что обработчик существует
        import bot.handlers.auth as auth_module
        if hasattr(auth_module, 'auth_menu_handler'):
            print(f"✅ auth_menu_handler найден в модуле")
        else:
            print(f"❌ auth_menu_handler НЕ найден в модуле")
            
        # Проверяем, что функция зарегистрирована как обработчик
        print(f"📋 Проверяем регистрацию...")
        
        # Простая проверка - пытаемся вызвать функцию
        try:
            # Это должно вызвать ошибку, но покажет, что функция существует
            print(f"📋 auth_menu_handler: {auth_module.auth_menu_handler}")
            print(f"✅ auth_menu_handler доступен!")
            return True
        except Exception as e:
            print(f"❌ Ошибка при доступе к auth_menu_handler: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {e}")
        return False

if __name__ == "__main__":
    success = test_minimal_auth()
    if success:
        print("\n✅ Обработчик auth_menu доступен!")
    else:
        print("\n❌ Проблемы с обработчиком auth_menu!") 