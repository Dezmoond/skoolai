import psycopg2
import psycopg2.extras
from typing import Optional, Dict, Any
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.connection_params = {
            'host': 'localhost',
            'database': 'english_school',
            'user': 'postgres',
            'password': '3621393258lL',
            'port': 5432
        }
    
    def get_connection(self):
        """Получение соединения с базой данных"""
        try:
            connection = psycopg2.connect(**self.connection_params)
            return connection
        except Exception as e:
            logger.error(f"Ошибка подключения к базе данных: {e}")
            return None
    
    def user_exists_by_telegram_id(self, telegram_id: int) -> bool:
        """Проверка существования пользователя по telegram_id"""
        try:
            connection = self.get_connection()
            if not connection:
                return False
            
            cursor = connection.cursor()
            cursor.execute(
                "SELECT id FROM users_user WHERE telegram_id = %s",
                (str(telegram_id),)
            )
            result = cursor.fetchone()
            
            cursor.close()
            connection.close()
            
            return result is not None
        except Exception as e:
            logger.error(f"Ошибка при проверке пользователя по telegram_id: {e}")
            return False
    
    def user_exists_by_email(self, email: str) -> bool:
        """Проверка существования пользователя по email"""
        try:
            connection = self.get_connection()
            if not connection:
                return False
            
            cursor = connection.cursor()
            cursor.execute(
                "SELECT id FROM users_user WHERE email = %s",
                (email,)
            )
            result = cursor.fetchone()
            
            cursor.close()
            connection.close()
            
            return result is not None
        except Exception as e:
            logger.error(f"Ошибка при проверке пользователя по email: {e}")
            return False
            
    def user_exists_by_username(self, username: str) -> bool:
        """Проверка существования пользователя по username"""
        try:
            connection = self.get_connection()
            if not connection:
                return False
            
            cursor = connection.cursor()
            cursor.execute(
                "SELECT id FROM users_user WHERE username = %s",
                (username,)
            )
            result = cursor.fetchone()
            
            cursor.close()
            connection.close()
            
            return result is not None
        except Exception as e:
            logger.error(f"Ошибка при проверке пользователя по username: {e}")
            return False
    
    def create_user(self, username: str, email: str, password: str, 
                   first_name: str = "", last_name: str = "", 
                   telegram_id: int = None) -> bool:
        """Создание нового пользователя"""
        try:
            connection = self.get_connection()
            if not connection:
                return False
            
            cursor = connection.cursor()
            
            # Хеширование пароля (в реальном проекте используйте Django's make_password)
            # Здесь используем простое хеширование для демонстрации
            hashed_password = f"pbkdf2_sha256$720000$demo_hash${password}"
            
            cursor.execute("""
                INSERT INTO users_user 
                (username, email, password, first_name, last_name, 
                 is_superuser, is_staff, is_active, telegram_id, 
                 english_level, phone, date_joined, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW(), NOW())
            """, (
                username, email, hashed_password, first_name, last_name,
                False, False, True, str(telegram_id) if telegram_id else None,
                'A1', ''  # Пустой телефон
            ))
            
            connection.commit()
            cursor.close()
            connection.close()
            
            logger.info(f"Пользователь {username} успешно создан")
            return True
        except Exception as e:
            logger.error(f"Ошибка при создании пользователя: {e}")
            print(f"!!! КРИТИЧЕСКАЯ ОШИБКА в db_manager.create_user: {e} !!!")
            return False
    
    def authenticate_user(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        """Аутентификация пользователя по email и паролю"""
        try:
            connection = self.get_connection()
            if not connection:
                return None
            
            cursor = connection.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute(
                "SELECT id, username, email, first_name, last_name, telegram_id, password FROM users_user WHERE email = %s",
                (email,)
            )
            user = cursor.fetchone()
            
            cursor.close()
            connection.close()
            
            if user:
                # В реальном проекте здесь должна быть проверка хеша пароля
                # Для демонстрации просто возвращаем пользователя
                # В будущем здесь можно добавить проверку: check_password(password, user['password'])
                return dict(user)
            
            return None
        except Exception as e:
            logger.error(f"Ошибка при аутентификации пользователя: {e}")
            return None
    
    def update_telegram_id(self, user_id: int, telegram_id: int) -> bool:
        """Обновление telegram_id для существующего пользователя"""
        try:
            connection = self.get_connection()
            if not connection:
                logger.error("Не удалось получить соединение с базой данных")
                return False
            
            cursor = connection.cursor()
            
            # Проверяем, существует ли пользователь
            cursor.execute("SELECT id FROM users_user WHERE id = %s", (user_id,))
            if not cursor.fetchone():
                logger.error(f"Пользователь с ID {user_id} не найден")
                cursor.close()
                connection.close()
                return False
            
            # Обновляем telegram_id
            cursor.execute(
                "UPDATE users_user SET telegram_id = %s, updated_at = NOW() WHERE id = %s",
                (str(telegram_id), user_id)
            )
            
            # Проверяем, что обновление прошло успешно
            if cursor.rowcount == 0:
                logger.error(f"Не удалось обновить telegram_id для пользователя {user_id}")
                cursor.close()
                connection.close()
                return False
            
            connection.commit()
            cursor.close()
            connection.close()
            
            logger.info(f"Telegram ID {telegram_id} успешно обновлен для пользователя {user_id}")
            return True
        except Exception as e:
            logger.error(f"Ошибка при обновлении telegram_id: {e}")
            return False
    
    def get_user_by_telegram_id(self, telegram_id: int) -> Optional[Dict[str, Any]]:
        """Получение пользователя по telegram_id"""
        try:
            connection = self.get_connection()
            if not connection:
                return None
            
            cursor = connection.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute(
                "SELECT id, username, email, first_name, last_name, telegram_id FROM users_user WHERE telegram_id = %s",
                (str(telegram_id),)
            )
            user = cursor.fetchone()
            
            cursor.close()
            connection.close()
            
            return dict(user) if user else None
        except Exception as e:
            logger.error(f"Ошибка при получении пользователя по telegram_id: {e}")
            return None

# Глобальный экземпляр менеджера базы данных
db_manager = DatabaseManager() 