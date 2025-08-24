from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from bot.database import db_manager

class AuthMiddleware(BaseMiddleware):
    """Middleware для проверки авторизации пользователей"""
    
    def __init__(self, require_auth: bool = True):
        super().__init__()
        self.require_auth = require_auth
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        # Получаем telegram_id пользователя
        user_id = event.from_user.id
        
        # Проверяем, авторизован ли пользователь
        try:
            user = db_manager.get_user_by_telegram_id(user_id)
            print(f"🔍 DEBUG: AuthMiddleware - User ID: {user_id}, User found: {user is not None}")
        except Exception as e:
            print(f"🔍 DEBUG: AuthMiddleware - Error getting user: {e}")
            user = None
        
        # Добавляем информацию о пользователе в data
        data['auth_user'] = user
        data['is_authenticated'] = user is not None
        
        # Если авторизация не требуется, пропускаем
        if not self.require_auth:
            return await handler(event, data)
        
        # Список команд, которые доступны без авторизации
        allowed_without_auth = {
            '/start',
            'auth_menu',
            'auth_register', 
            'auth_login',
            'main_menu',
            'register_confirm'
        }
        
        # Проверяем, является ли это callback_query
        if isinstance(event, CallbackQuery):
            callback_data = event.data
            print(f"🔍 DEBUG: AuthMiddleware - Callback data: {callback_data}")
            if callback_data in allowed_without_auth:
                print(f"🔍 DEBUG: AuthMiddleware - Allowing callback: {callback_data}")
                return await handler(event, data)
            else:
                print(f"🔍 DEBUG: AuthMiddleware - Callback not in allowed list: {callback_data}")
        elif isinstance(event, Message):
            # Для сообщений проверяем команды
            if event.text and event.text.startswith('/start'):
                return await handler(event, data)
        
        # Если пользователь не авторизован и пытается получить доступ к защищенным функциям
        if not user:
            if isinstance(event, CallbackQuery):
                await event.answer("🔐 Требуется авторизация!", show_alert=True)
                return
            elif isinstance(event, Message):
                await event.answer(
                    "🔐 <b>Требуется авторизация!</b>\n\n"
                    "Для использования бота необходимо авторизоваться.",
                    parse_mode="HTML"
                )
                return
        
        # Пользователь авторизован, продолжаем обработку
        return await handler(event, data) 