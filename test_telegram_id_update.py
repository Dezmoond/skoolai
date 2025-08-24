#!/usr/bin/env python3
"""
Тестовый скрипт для проверки обновления telegram_id в базе данных
"""

import sys
import os

# Добавляем путь к проекту
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from bot.database import db_manager

def test_telegram_id_update():
    """Тестирование обновления telegram_id"""
    print("🧪 Тестирование обновления telegram_id в базе данных")
    print("=" * 50)
    
    # Тестовые данные
    test_user_id = 1  # ID существующего пользователя в базе
    test_telegram_id = 123456789
    
    print(f"📋 Тестовые данные:")
    print(f"   User ID: {test_user_id}")
    print(f"   Telegram ID: {test_telegram_id}")
    print()
    
    # Проверяем соединение с базой данных
    print("🔌 Проверка соединения с базой данных...")
    connection = db_manager.get_connection()
    if not connection:
        print("❌ Не удалось подключиться к базе данных")
        return False
    
    print("✅ Соединение с базой данных установлено")
    connection.close()
    
    # Проверяем существование пользователя
    print(f"👤 Проверка существования пользователя с ID {test_user_id}...")
    connection = db_manager.get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT id, username, email, telegram_id FROM users_user WHERE id = %s", (test_user_id,))
    user = cursor.fetchone()
    cursor.close()
    connection.close()
    
    if not user:
        print(f"❌ Пользователь с ID {test_user_id} не найден")
        print("💡 Создайте тестового пользователя в базе данных или измените test_user_id")
        return False
    
    print(f"✅ Пользователь найден:")
    print(f"   ID: {user[0]}")
    print(f"   Username: {user[1]}")
    print(f"   Email: {user[2]}")
    print(f"   Текущий Telegram ID: {user[3]}")
    print()
    
    # Тестируем обновление telegram_id
    print("🔄 Тестирование обновления telegram_id...")
    success = db_manager.update_telegram_id(test_user_id, test_telegram_id)
    
    if success:
        print("✅ Telegram ID успешно обновлен")
        
        # Проверяем результат
        connection = db_manager.get_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT telegram_id FROM users_user WHERE id = %s", (test_user_id,))
        result = cursor.fetchone()
        cursor.close()
        connection.close()
        
        if result and str(result[0]) == str(test_telegram_id):
            print(f"✅ Проверка успешна: telegram_id = {result[0]}")
        else:
            print(f"❌ Проверка не прошла: ожидалось {test_telegram_id}, получено {result[0] if result else 'None'}")
            return False
    else:
        print("❌ Ошибка при обновлении telegram_id")
        return False
    
    print()
    print("🎉 Все тесты прошли успешно!")
    return True

if __name__ == "__main__":
    try:
        success = test_telegram_id_update()
        if success:
            print("✅ Тестирование завершено успешно")
        else:
            print("❌ Тестирование завершено с ошибками")
            sys.exit(1)
    except Exception as e:
        print(f"💥 Критическая ошибка при тестировании: {e}")
        sys.exit(1) 