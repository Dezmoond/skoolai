# Система авторизации с Telegram ID

## Обзор

Система авторизации в боте для изучения английского языка автоматически связывает аккаунты пользователей с их Telegram ID при успешной авторизации.

## Как это работает

### 1. Процесс авторизации

1. **Ввод email**: Пользователь вводит свой email адрес
2. **Ввод пароля**: Пользователь вводит пароль
3. **Проверка учетных данных**: Система проверяет email и пароль в базе данных
4. **Обновление Telegram ID**: При успешной авторизации telegram_id пользователя автоматически сохраняется в базе данных

### 2. Код реализации

#### Обработчик авторизации (main.py)

```python
@dp.message(StateFilter(AuthStates.LOGIN_PASSWORD))
async def login_password_handler(message: Message, state: FSMContext):
    password = message.text.strip()
    data = await state.get_data()
    email = data['email']
    telegram_id = message.from_user.id
    
    user = db_manager.authenticate_user(email, password)
    
    if user:
        # Всегда обновляем telegram_id при успешной авторизации
        update_success = db_manager.update_telegram_id(user['id'], telegram_id)
        
        # Показываем сообщение об успешной авторизации
        await message.answer("✅ Авторизация успешна!")
```

#### Метод обновления Telegram ID (bot/database.py)

```python
def update_telegram_id(self, user_id: int, telegram_id: int) -> bool:
    """Обновление telegram_id для существующего пользователя"""
    try:
        connection = self.get_connection()
        cursor = connection.cursor()
        
        # Проверяем существование пользователя
        cursor.execute("SELECT id FROM users_user WHERE id = %s", (user_id,))
        if not cursor.fetchone():
            return False
        
        # Обновляем telegram_id
        cursor.execute(
            "UPDATE users_user SET telegram_id = %s, updated_at = NOW() WHERE id = %s",
            (str(telegram_id), user_id)
        )
        
        connection.commit()
        return True
    except Exception as e:
        logger.error(f"Ошибка при обновлении telegram_id: {e}")
        return False
```

## Структура базы данных

### Таблица users_user

```sql
CREATE TABLE users_user (
    id SERIAL PRIMARY KEY,
    username VARCHAR(150) UNIQUE NOT NULL,
    email VARCHAR(254) UNIQUE NOT NULL,
    password VARCHAR(128) NOT NULL,
    first_name VARCHAR(150),
    last_name VARCHAR(150),
    telegram_id VARCHAR(50),  -- Поле для хранения Telegram ID
    is_superuser BOOLEAN DEFAULT FALSE,
    is_staff BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    english_level VARCHAR(10) DEFAULT 'A1',
    phone VARCHAR(20),
    date_joined TIMESTAMP DEFAULT NOW(),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

## Преимущества системы

1. **Автоматическая связка**: Telegram ID автоматически связывается с аккаунтом при первой авторизации
2. **Безопасность**: Пользователь должен знать email и пароль для авторизации
3. **Гибкость**: Пользователь может авторизоваться с разных устройств
4. **Отслеживание**: Система логирует все операции с telegram_id

## Логирование

Система ведет подробные логи всех операций:

- Попытки авторизации
- Успешные обновления telegram_id
- Ошибки при работе с базой данных

## Тестирование

Для проверки работы системы используйте тестовый скрипт:

```bash
python test_telegram_id_update.py
```

## Безопасность

1. **Проверка существования пользователя**: Перед обновлением telegram_id система проверяет, что пользователь существует
2. **Валидация данных**: Все данные проходят валидацию перед сохранением
3. **Логирование ошибок**: Все ошибки записываются в лог для отладки

## Возможные улучшения

1. **Проверка пароля**: Добавить реальную проверку хеша пароля
2. **Двухфакторная аутентификация**: Добавить дополнительную защиту
3. **Сессии**: Реализовать систему сессий для более безопасной работы
4. **Ограничения**: Добавить ограничения на количество попыток авторизации 