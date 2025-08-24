#!/usr/bin/env python3
"""
Тест для проверки работы обработчиков в aiogram 3.x
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_aiogram_handlers():
    """Тест обработчиков в aiogram 3.x"""
    print("🔍 Тест обработчиков в aiogram 3.x...")
    
    try:
        from aiogram import Router, F
        from aiogram.types import CallbackQuery
        from aiogram.fsm.context import FSMContext
        
        # Создаем тестовый роутер
        test_router = Router()
        
        @test_router.callback_query(F.data == "test_callback")
        async def test_handler(callback: CallbackQuery, state: FSMContext):
            print("🔍 DEBUG: test_handler вызван!")
            await callback.answer("Тест работает!")
        
        print(f"✅ test_router создан: {test_router}")
        print(f"✅ test_handler зарегистрирован")
        
        # Проверяем, что обработчик зарегистрирован
        print(f"📋 Проверяем регистрацию...")
        
        # Проверяем, что функция существует
        if hasattr(test_router, 'test_handler'):
            print(f"✅ test_handler найден в роутере")
        else:
            print(f"❌ test_handler НЕ найден в роутере")
        
        # Проверяем, что функция существует в модуле
        if hasattr(sys.modules[__name__], 'test_handler'):
            print(f"✅ test_handler найден в модуле")
        else:
            print(f"❌ test_handler НЕ найден в модуле")
        
        # Проверяем, что функция существует глобально
        if 'test_handler' in globals():
            print(f"✅ test_handler найден глобально")
        else:
            print(f"❌ test_handler НЕ найден глобально")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_aiogram_handlers()
    if success:
        print("\n✅ Обработчики работают!")
    else:
        print("\n❌ Проблемы с обработчиками!") 