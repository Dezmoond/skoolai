#!/usr/bin/env python3
"""
Тестовый скрипт для проверки импортов системы авторизации
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Тестирование всех необходимых импортов"""
    print("🔍 Тестирование импортов...")
    
    try:
        # Тест 1: Основные модули aiogram
        print("1. Тестирование aiogram...")
        from aiogram import Router, F
        from aiogram.types import Message, CallbackQuery
        from aiogram.fsm.context import FSMContext
        from aiogram.fsm.state import State, StatesGroup
        print("✅ aiogram импортирован успешно")
        
        # Тест 2: Наши состояния
        print("2. Тестирование состояний...")
        from bot.states import AuthStates
        print("✅ AuthStates импортированы успешно")
        
        # Тест 3: Клавиатуры
        print("3. Тестирование клавиатур...")
        from bot.keyboards import (
            get_auth_choice_keyboard, 
            get_register_confirm_keyboard, 
            get_auth_cancel_keyboard,
            get_main_menu_keyboard
        )
        print("✅ Клавиатуры импортированы успешно")
        
        # Тест 4: База данных
        print("4. Тестирование базы данных...")
        from bot.database import db_manager
        print("✅ DatabaseManager импортирован успешно")
        
        # Тест 5: Middleware
        print("5. Тестирование middleware...")
        from bot.middleware import AuthMiddleware
        print("✅ AuthMiddleware импортирован успешно")
        
        # Тест 6: Обработчики авторизации
        print("6. Тестирование обработчиков авторизации...")
        from bot.handlers.auth import router as auth_router
        print("✅ auth_router импортирован успешно")
        
        print("\n🎉 Все импорты работают корректно!")
        return True
        
    except ImportError as e:
        print(f"❌ Ошибка импорта: {e}")
        return False
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}")
        return False

if __name__ == "__main__":
    success = test_imports()
    if success:
        print("\n✅ Система авторизации готова к работе!")
    else:
        print("\n❌ Проблемы с импортами!") 