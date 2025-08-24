#!/usr/bin/env python3
"""
Тест для проверки запуска бота
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_bot_startup():
    """Тест запуска бота"""
    print("🔍 Тест запуска бота...")
    
    try:
        # Импортируем необходимые модули
        print("1. Импортируем модули...")
        from aiogram import Bot, Dispatcher
        from aiogram.fsm.storage.memory import MemoryStorage
        print("✅ Модули импортированы")
        
        # Создаем диспетчер
        print("2. Создаем диспетчер...")
        storage = MemoryStorage()
        dp = Dispatcher(storage=storage)
        print("✅ Диспетчер создан")
        
        # Импортируем роутеры
        print("3. Импортируем роутеры...")
        from bot.handlers.start import router as start_router
        from bot.handlers.lesson import router as lesson_router
        from bot.handlers.auth import router as auth_router
        print("✅ Роутеры импортированы")
        
        # Включаем роутеры
        print("4. Включаем роутеры...")
        dp.include_router(start_router)
        print("✅ start_router включен")
        dp.include_router(lesson_router)
        print("✅ lesson_router включен")
        dp.include_router(auth_router)
        print("✅ auth_router включен")
        
        # Проверяем, что роутеры включены
        print("5. Проверяем роутеры...")
        print(f"🔍 DEBUG: Всего роутеров в диспетчере: {len(dp.sub_routers)}")
        for i, router in enumerate(dp.sub_routers):
            print(f"🔍 DEBUG: Роутер {i}: {router}")
        
        # Проверяем, что обработчик существует
        print("6. Проверяем обработчик...")
        if hasattr(auth_router, 'auth_menu_handler'):
            print("✅ auth_menu_handler найден в auth_router")
        else:
            print("❌ auth_menu_handler НЕ найден в auth_router")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_bot_startup()
    if success:
        print("\n✅ Бот готов к запуску!")
    else:
        print("\n❌ Проблемы с запуском бота!") 