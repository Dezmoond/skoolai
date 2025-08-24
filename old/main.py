import asyncio
import logging
import sys
import os
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

# Добавляем текущую директорию в путь Python
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import BOT_TOKEN
from bot.statistics import UserStatistics
from bot.utils import UserProgress
# Включаем логирование
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


async def main():
    """Главная функция запуска бота"""
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN не найден! Создайте файл .env и добавьте BOT_TOKEN=your_token")
        return

    bot = Bot(token=BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Инициализируем UserStatistics ОДИН РАЗ и делаем его доступным для хэндлеров
    user_statistics = UserStatistics()
    dp["user_statistics"] = user_statistics

    # Инициализируем UserProgress ОДИН РАЗ и делаем его доступным для хэндлеров
    user_progress = UserProgress()
    dp["user_progress"] = user_progress

    @dp.update.middleware()
    async def global_debug_middleware(handler, event, data):
        # Этот middleware будет перехватывать ВСЕ входящие обновления
        user_id = None
        event_type = "unknown"

        if event.message:
            user_id = event.message.from_user.id
            event_type = "message"
        elif event.callback_query:
            user_id = event.callback_query.from_user.id
            event_type = "callback_query"
        elif event.inline_query:
            user_id = event.inline_query.from_user.id
            event_type = "inline_query"
        elif event.channel_post:  # Добавляем обработку постов в канале
            if event.channel_post.from_user:  # Может быть None, если пост от анонимного админа
                user_id = event.channel_post.from_user.id
            event_type = "channel_post"
        elif event.edited_message:  # Добавляем обработку отредактированных сообщений
            user_id = event.edited_message.from_user.id
            event_type = "edited_message"

        if user_id is not None:
            print(f"--- GLOBAL DEBUG (Middleware): Incoming {event_type} from user ID: {user_id} ---")
        else:
            print(f"--- GLOBAL DEBUG (Middleware): Incoming {event_type} update. No user ID found or N/A. ---")

        return await handler(event, data)
    try:
        from bot.handlers.start import router as start_router
        from bot.handlers.lesson import router as lesson_router
        from bot.commands import set_bot_commands

        dp.include_router(start_router)
        dp.include_router(lesson_router)

        await set_bot_commands(bot)

    except ImportError as e:
        logger.error(f"Ошибка импорта обработчиков: {e}")
        return

    logger.info("🤖 Бот запускается...")
    logger.info("🎯 Специализация: Английский для программистов и Data Science")

    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Ошибка запуска бота: {e}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())