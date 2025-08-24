# 🔐 Система авторизации и регистрации

## Обзор

Система авторизации интегрирует Telegram бота с Django базой данных PostgreSQL для управления пользователями.

## 🗄️ Структура базы данных

### Таблица `users_user`
```sql
CREATE TABLE users_user (
    id SERIAL PRIMARY KEY,
    password VARCHAR(128) NOT NULL,
    last_login TIMESTAMP WITH TIME ZONE,
    is_superuser BOOLEAN NOT NULL,
    username VARCHAR(150) UNIQUE NOT NULL,
    first_name VARCHAR(150),
    last_name VARCHAR(150),
    is_staff BOOLEAN NOT NULL,
    is_active BOOLEAN NOT NULL,
    date_joined TIMESTAMP WITH TIME ZONE NOT NULL,
    email VARCHAR(254) UNIQUE NOT NULL,
    phone VARCHAR(20),
    english_level VARCHAR(10),
    avatar VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL,
    telegram_id VARCHAR(50) UNIQUE
);
```

## 🔧 Конфигурация

### Параметры подключения к базе данных
Файл: `bot/database.py`
```python
self.connection_params = {
    'host': 'localhost',
    'database': 'english_school',
    'user': 'dezmoond',
    'password': '3621393258lL',
    'port': 5432
}
```

### Включение/отключение обязательной авторизации
Файл: `main.py`
```python
# Отключаем обязательную авторизацию
dp.message.middleware(AuthMiddleware(require_auth=False))
dp.callback_query.middleware(AuthMiddleware(require_auth=False))

# Для включения обязательной авторизации:
# dp.message.middleware(AuthMiddleware(require_auth=True))
# dp.callback_query.middleware(AuthMiddleware(require_auth=True))
```

## 🚀 Функциональность

### 1. Автоматическая авторизация
- При запуске бота проверяется наличие `telegram_id` в базе данных
- Если пользователь найден - автоматическая авторизация
- Если не найден - предложение регистрации/авторизации

### 2. Регистрация новых пользователей
**Обязательные поля:**
- `username` - имя пользователя (3+ символов, буквы/цифры/подчеркивания)
- `email` - корректный email адрес
- `password` - пароль (6+ символов)

**Необязательные поля:**
- `first_name` - имя
- `last_name` - фамилия

### 3. Авторизация существующих пользователей
- Ввод email и пароля
- Привязка `telegram_id` к существующему аккаунту
- Обновление `updated_at` в базе данных

### 4. Проверка авторизации
- Middleware проверяет авторизацию для всех запросов
- Защищенные функции доступны только авторизованным пользователям
- Публичные функции (авторизация, регистрация) доступны всем

## 📁 Структура файлов

```
bot/
├── database.py          # Менеджер базы данных
├── middleware.py        # Middleware для авторизации
├── states.py           # Состояния FSM для авторизации
├── keyboards.py        # Клавиатуры для авторизации
└── handlers/
    └── auth.py         # Обработчики авторизации
```

## 🔍 Тестирование

### Проверка подключения к базе данных
```bash
python test_db_connection.py
```

### Установка зависимостей
```bash
pip install psycopg2-binary==2.9.9
```

## 🎯 Использование

### Для пользователей:
1. Запуск бота: `/start`
2. Нажатие кнопки "🔐 Авторизация / Регистрация"
3. Выбор регистрации или авторизации
4. Следование инструкциям

### Для разработчиков:
1. Настройка параметров подключения в `bot/database.py`
2. Включение/отключение обязательной авторизации в `main.py`
3. Тестирование подключения к базе данных
4. Запуск бота

## 🔒 Безопасность

### Текущие ограничения:
- Простое хеширование паролей (для демонстрации)
- Отсутствие проверки хеша пароля при авторизации

### Рекомендации для продакшена:
- Использование Django's `make_password` и `check_password`
- Добавление валидации паролей
- Логирование попыток авторизации
- Ограничение попыток входа
- Двухфакторная аутентификация

## 🐛 Отладка

### Логирование
```python
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
```

### Проверка состояния авторизации
```python
from bot.database import db_manager

user_id = 123456789
user = db_manager.get_user_by_telegram_id(user_id)
if user:
    print(f"Пользователь авторизован: {user['username']}")
else:
    print("Пользователь не авторизован")
```

## 📝 Примеры использования

### Создание пользователя
```python
success = db_manager.create_user(
    username="john_doe",
    email="john@example.com",
    password="secure_password",
    first_name="John",
    last_name="Doe",
    telegram_id=123456789
)
```

### Проверка авторизации
```python
user = db_manager.get_user_by_telegram_id(telegram_id)
if user:
    # Пользователь авторизован
    username = user['username']
else:
    # Пользователь не авторизован
    pass
```

### Обновление telegram_id
```python
success = db_manager.update_telegram_id(user_id, telegram_id)
``` 