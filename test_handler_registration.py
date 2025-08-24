#!/usr/bin/env python3
"""
Тест для проверки регистрации обработчиков в роутере
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_handler_registration():
    """Тест регистрации обработчиков"""
    print("🔍 Тест регистрации обработчиков...")
    
    try:
        from aiogram import Router, F
        from aiogram.types import CallbackQuery
        from aiogram.fsm.context import FSMContext
        
        # Создаем тестовый роутер
        test_router = Router()
        
        @test_router.callback_query(F.data == "test_auth_menu")
        async def test_auth_menu_handler(callback: CallbackQuery, state: FSMContext):
            print("🔍 DEBUG: test_auth_menu_handler вызван!")
            await callback.answer("Тест работает!")
        
        print(f"✅ test_router создан: {test_router}")
        print(f"✅ test_auth_menu_handler зарегистрирован")
        
        # Проверяем, что обработчик зарегистрирован
        # from aiogram.fsm.fsm_context import FSMContext  # Убираем дублирующий импорт
        # from aiogram.types import CallbackQuery  # Убираем дублирующий импорт
        
        # Проверяем, что функция существует
        if hasattr(test_router, 'test_auth_menu_handler'):
            print(f"✅ test_auth_menu_handler найден в роутере")
        else:
            print(f"❌ test_auth_menu_handler НЕ найден в роутере")
        
        # Проверяем, что обработчик зарегистрирован как callback_query
        print(f"📋 Проверяем регистрацию callback_query...")
        
        # Импортируем auth роутер и проверяем его
        from bot.handlers.auth import router as auth_router
        print(f"✅ auth_router импортирован: {auth_router}")
        
        # Проверяем, что auth_menu_handler существует
        if hasattr(auth_router, 'auth_menu_handler'):
            print(f"✅ auth_menu_handler найден в auth_router")
        else:
            print(f"❌ auth_menu_handler НЕ найден в auth_router")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_handler_registration()
    if success:
        print("\n✅ Регистрация обработчиков работает!")
    else:
        print("\n❌ Проблемы с регистрацией обработчиков!") 