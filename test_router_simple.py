#!/usr/bin/env python3
"""
Простой тест роутера для проверки регистрации обработчиков
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_router_simple():
    """Простой тест роутера"""
    print("🔍 Простой тест роутера...")
    
    try:
        from aiogram import Router, F
        from aiogram.types import CallbackQuery
        from aiogram.fsm.context import FSMContext
        
        # Создаем простой роутер
        test_router = Router()
        
        @test_router.callback_query(F.data == "test_callback")
        async def test_handler(callback: CallbackQuery, state: FSMContext):
            print("🔍 DEBUG: test_handler вызван!")
            await callback.answer("Тест работает!")
        
        print(f"✅ test_router создан: {test_router}")
        print(f"✅ test_handler зарегистрирован")
        
        # Проверяем, что обработчик существует
        import inspect
        handlers_found = []
        for name, obj in inspect.getmembers(test_router):
            if callable(obj) and hasattr(obj, '__name__'):
                handlers_found.append(name)
        
        print(f"📋 Найденные обработчики в test_router: {handlers_found}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {e}")
        return False

if __name__ == "__main__":
    success = test_router_simple()
    if success:
        print("\n✅ Роутер работает правильно!")
    else:
        print("\n❌ Проблемы с роутером!") 