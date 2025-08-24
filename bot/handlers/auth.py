from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter
import re

from bot.states import AuthStates
from bot.database import db_manager

router = Router()
print(f"🔍 DEBUG: auth router создан: {router}")

@router.callback_query(F.data == "auth_menu")
async def auth_menu_handler(callback: CallbackQuery, state: FSMContext):
    """Обработчик кнопки авторизации/регистрации"""
    print(f"🔍 DEBUG: auth_menu_handler вызван! User ID: {callback.from_user.id}")

    await callback.answer()
    
    # Создаем клавиатуру для выбора действия
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="📝 Регистрация", callback_data="auth_register")
    keyboard.button(text="🔑 Авторизация", callback_data="auth_login")
    keyboard.button(text="🔙 Назад", callback_data="main_menu")
    keyboard.adjust(2, 1)
    
    await callback.message.edit_text(
        "🔐 <b>Авторизация / Регистрация</b>\n\n"
        "Выберите действие:",
        parse_mode="HTML",
        reply_markup=keyboard.as_markup()
    )

# ОБРАБОТЧИКИ РЕГИСТРАЦИИ
@router.callback_query(F.data == "auth_register")
async def start_register_handler(callback: CallbackQuery, state: FSMContext):
    """Начало регистрации"""
    await callback.answer()
    await state.set_state(AuthStates.REGISTER_USERNAME)
    
    # Создаем клавиатуру отмены
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="🔙 Отмена", callback_data="auth_menu")
    
    await callback.message.edit_text(
        "📝 <b>Регистрация</b>\n\n"
        "Введите <b>имя пользователя</b> (обязательно, минимум 3 символа):",
        parse_mode="HTML",
        reply_markup=keyboard.as_markup()
    )

# Все обработчики сообщений, использующие состояния (StateFilter),
# были перенесены напрямую в main.py для обеспечения стабильной работы FSM.
# Обработчики кнопок (callback_query) остаются в этом роутере.

@router.callback_query(F.data == "register_confirm")
async def register_confirm_handler(callback: CallbackQuery, state: FSMContext):
    """Подтверждение регистрации"""
    await callback.answer()
    
    data = await state.get_data()
    telegram_id = callback.from_user.id

    print("\n--- DEBUG: register_confirm_handler ЗАПУЩЕН ---")
    print(f"--- DEBUG: Данные из FSM: {data} ---")
    print(f"--- DEBUG: Telegram ID: {telegram_id} ---")
    
    try:
        # Создаем пользователя в базе данных
        print("--- DEBUG: Вызов db_manager.create_user... ---")
        success = db_manager.create_user(
            username=data['username'],
            email=data['email'],
            password=data['password'],
            first_name=data.get('first_name', ''),
            last_name=data.get('last_name', ''),
            telegram_id=telegram_id
        )
        print(f"--- DEBUG: db_manager.create_user вернул: {success} ---")
        
        if success:
            from aiogram.utils.keyboard import InlineKeyboardBuilder
            keyboard = InlineKeyboardBuilder()
            keyboard.button(text="🏠 Главное меню", callback_data="main_menu")
            await callback.message.edit_text(
                "✅ <b>Регистрация успешно завершена!</b>\n\n"
                f"👤 Пользователь: {data['username']}\n"
                f"📧 Email: {data['email']}\n"
                f"🆔 Telegram ID: {telegram_id}\n\n"
                "Теперь вы можете использовать все функции бота!",
                parse_mode="HTML",
                reply_markup=keyboard.as_markup()
            )
        else:
            print("--- DEBUG: success is False, показываем ошибку ---")
            from aiogram.utils.keyboard import InlineKeyboardBuilder
            keyboard = InlineKeyboardBuilder()
            keyboard.button(text="📝 Регистрация", callback_data="auth_register")
            keyboard.button(text="🔑 Авторизация", callback_data="auth_login")
            keyboard.button(text="🔙 Назад", callback_data="main_menu")
            keyboard.adjust(2, 1)
            await callback.message.edit_text(
                "❌ <b>Ошибка при регистрации!</b>\n\n"
                "Попробуйте позже или обратитесь к администратору.",
                parse_mode="HTML",
                reply_markup=keyboard.as_markup()
            )
    except Exception as e:
        print(f"!!! КРИТИЧЕСКАЯ ОШИБКА в register_confirm_handler: {e} !!!")
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text="📝 Регистрация", callback_data="auth_register")
        keyboard.button(text="🔑 Авторизация", callback_data="auth_login")
        keyboard.button(text="🔙 Назад", callback_data="main_menu")
        keyboard.adjust(2, 1)
        await callback.message.edit_text(
            "❌ <b>Ошибка при регистрации!</b>\n\n"
            "Попробуйте позже или обратитесь к администратору.",
            parse_mode="HTML",
            reply_markup=keyboard.as_markup()
        )
    
    print("--- DEBUG: Очистка состояния FSM... ---")
    await state.clear()
    print("--- DEBUG: register_confirm_handler ЗАВЕРШЕН ---")

# ОБРАБОТЧИКИ АВТОРИЗАЦИИ
@router.callback_query(F.data == "auth_login")
async def start_login_handler(callback: CallbackQuery, state: FSMContext):
    """Начало авторизации"""
    await callback.answer()
    await state.set_state(AuthStates.LOGIN_EMAIL)
    
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="🔙 Отмена", callback_data="auth_menu")
    
    await callback.message.edit_text(
        "🔑 <b>Авторизация</b>\n\n"
        "Введите ваш <b>email</b>:",
        parse_mode="HTML",
        reply_markup=keyboard.as_markup()
    )

@router.callback_query(F.data == "auth_cancel")
async def auth_cancel_handler(callback: CallbackQuery, state: FSMContext):
    """Отмена авторизации/регистрации"""
    await callback.answer()
    await state.clear()
    
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="📝 Регистрация", callback_data="auth_register")
    keyboard.button(text="🔑 Авторизация", callback_data="auth_login")
    keyboard.button(text="🔙 Назад", callback_data="main_menu")
    keyboard.adjust(2, 1)
    
    await callback.message.edit_text(
        "🔐 <b>Авторизация / Регистрация</b>\n\n"
        "Выберите действие:",
        parse_mode="HTML",
        reply_markup=keyboard.as_markup()
    )

print(f"🔍 DEBUG: auth handlers зарегистрированы")
