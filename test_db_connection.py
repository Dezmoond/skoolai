#!/usr/bin/env python3
"""
Тестовый скрипт для проверки подключения к PostgreSQL базе данных
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from bot.database import db_manager

def test_database_connection():
    """Тестирование подключения к базе данных"""
    print("🔍 Тестирование подключения к PostgreSQL...")
    
    try:
        # Тест 1: Подключение к базе данных
        connection = db_manager.get_connection()
        if connection:
            print("✅ Подключение к базе данных успешно!")
            connection.close()
        else:
            print("❌ Ошибка подключения к базе данных!")
            return False
        
        # Тест 2: Проверка существования пользователя с telegram_id
        test_telegram_id = 1261714822
        user_exists = db_manager.user_exists_by_telegram_id(test_telegram_id)
        print(f"👤 Пользователь с telegram_id {test_telegram_id}: {'Найден' if user_exists else 'Не найден'}")
        
        # Тест 3: Получение пользователя по telegram_id
        user = db_manager.get_user_by_telegram_id(test_telegram_id)
        if user:
            print(f"✅ Пользователь найден: {user['username']} ({user['email']})")
        else:
            print("ℹ️ Пользователь не найден (это нормально для нового пользователя)")
        
        # Тест 4: Проверка существования пользователя по email
        test_email = "xxxdezmoondxxx@gmail.com"
        email_exists = db_manager.user_exists_by_email(test_email)
        print(f"📧 Пользователь с email {test_email}: {'Найден' if email_exists else 'Не найден'}")
        
        print("\n🎉 Все тесты пройдены успешно!")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {e}")
        return False

if __name__ == "__main__":
    success = test_database_connection()
    if success:
        print("\n✅ База данных готова к работе!")
    else:
        print("\n❌ Проблемы с базой данных!")
        print("\nПроверьте:")
        print("1. Запущен ли PostgreSQL сервер")
        print("2. Правильность параметров подключения в bot/database.py")
        print("3. Существование базы данных 'english_school'")
        print("4. Права доступа пользователя 'dezmoond'") 