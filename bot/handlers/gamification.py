import json
import os
import sys
from typing import Dict, Any, List
from datetime import datetime
import asyncio

# Добавляем путь к корневой директории
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State

from bot.keyboards import (
    get_gamification_menu_keyboard,
    get_roleplay_scenarios_keyboard,
    get_cefr_level_keyboard,
    get_dialogue_control_keyboard,
    get_dialogue_text_keyboard,
    get_results_keyboard,
    get_main_menu_keyboard
)
from bot.states import GamificationStates

router = Router()

# Загружаем данные сценариев
def load_gamification_data():
    """Загрузка данных для геймификации"""
    try:
        with open('data/gamification_scenarios.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print("Ошибка: Файл gamification_scenarios.json не найден")
        return None

# Глобальные переменные для хранения состояния диалога
dialogue_data = {}

@router.callback_query(F.data == "gamification_menu")
async def show_gamification_menu(callback: CallbackQuery, state: FSMContext):
    """Показать меню геймификации"""
    print("🔍 DEBUG: gamification_menu обработчик вызван!")
    await state.set_state(GamificationStates.GAMIFICATION_MENU)
    
    await callback.message.edit_text(
        "🎮 **Геймификация**\n\n"
        "Добро пожаловать в мир ролевых игр для изучения английского!\n\n"
        "Здесь вы можете:\n"
        "• Практиковать английский в реальных ситуациях\n"
        "• Выбирать уровень сложности (CEFR)\n"
        "• Получать оценку ваших навыков\n"
        "• Изучать новую лексику в контексте\n\n"
        "Выберите действие:",
        parse_mode="Markdown",
        reply_markup=get_gamification_menu_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "gamification_roleplay")
async def show_roleplay_scenarios(callback: CallbackQuery, state: FSMContext):
    """Показать сценарии ролевых игр"""
    print("🔍 DEBUG: gamification_roleplay обработчик вызван!")
    await state.set_state(GamificationStates.GAMIFICATION_SCENARIO)
    
    await callback.message.edit_text(
        "🎭 **Ролевые игры**\n\n"
        "Выберите сценарий для ролевой игры:\n\n"
        "👨‍🎓 **Ученик ↔️ AI Учитель** - Изучение английского\n"
        "🏥 **Пациент ↔️ AI Врач** - Медицинская консультация\n"
        "🛒 **Покупатель ↔️ AI Продавец** - Покупки в магазине\n"
        "💻 **Junior DS ↔️ Senior Dev** - Рабочая среда\n"
        "🎯 **Кастомная игра** - Создайте свою роль\n\n"
        "Выберите сценарий:",
        parse_mode="Markdown",
        reply_markup=get_roleplay_scenarios_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "gamification_scenarios")
async def show_roleplay_scenarios_back(callback: CallbackQuery, state: FSMContext):
    """Показать сценарии ролевых игр (для кнопки назад)"""
    await show_roleplay_scenarios(callback, state)

@router.callback_query(F.data.startswith("scenario_"))
async def handle_scenario_selection(callback: CallbackQuery, state: FSMContext):
    """Обработка выбора сценария"""
    scenario_type = callback.data.replace("scenario_", "")
    
    if scenario_type == "custom":
        await state.set_state(GamificationStates.GAMIFICATION_CUSTOM_ROLES)
        await callback.message.edit_text(
            "🎯 **Кастомная ролевая игра**\n\n"
            "Создайте свою ролевую игру!\n\n"
            "Отправьте сообщение в формате:\n"
            "`Роль пользователя | Роль AI | Описание ситуации`\n\n"
            "Примеры:\n"
            "• `Tourist | Local Guide | Asking for directions in a new city`\n"
            "• `Job Seeker | HR Manager | Job interview`\n"
            "• `Student | Professor | Academic discussion`\n\n"
            "Или нажмите 'Назад' для выбора готового сценария.",
            parse_mode="Markdown",
            reply_markup=get_roleplay_scenarios_keyboard()
        )
    else:
        # Сохраняем выбранный сценарий
        await state.update_data(scenario_type=scenario_type)
        await state.set_state(GamificationStates.GAMIFICATION_LEVEL)
        
        # Загружаем данные сценария
        data = load_gamification_data()
        if data and scenario_type in data["scenarios"]:
            scenario = data["scenarios"][scenario_type]
            
            await callback.message.edit_text(
                f"🎭 **{scenario['name']}**\n\n"
                f"{scenario['description']}\n\n"
                f"**Ваша роль:** {scenario['user_role']}\n"
                f"**Роль AI:** {scenario['ai_role']}\n\n"
                "**Рекомендуемые темы:**\n"
                f"{chr(10).join(['• ' + topic for topic in scenario['suggested_topics'][:3]])}\n\n"
                "**Фокус на лексике:**\n"
                f"{chr(10).join(['• ' + vocab for vocab in scenario['vocabulary_focus'][:3]])}\n\n"
                "Теперь выберите уровень сложности:",
                parse_mode="Markdown",
                reply_markup=get_cefr_level_keyboard()
            )
        else:
            await callback.message.edit_text(
                "❌ Ошибка загрузки сценария. Попробуйте еще раз.",
                reply_markup=get_roleplay_scenarios_keyboard()
            )
    
    await callback.answer()

@router.message(GamificationStates.GAMIFICATION_CUSTOM_ROLES)
async def handle_custom_roles(message: Message, state: FSMContext):
    """Обработка кастомных ролей"""
    text = message.text.strip()
    
    if "|" not in text or text.count("|") < 2:
        await message.answer(
            "❌ Неверный формат. Используйте:\n"
            "`Роль пользователя | Роль AI | Описание ситуации`\n\n"
            "Пример: `Tourist | Local Guide | Asking for directions`",
            parse_mode="Markdown"
        )
        return
    
    parts = [part.strip() for part in text.split("|")]
    user_role, ai_role, description = parts[0], parts[1], parts[2]
    
    # Сохраняем кастомные роли
    await state.update_data(
        scenario_type="custom",
        custom_user_role=user_role,
        custom_ai_role=ai_role,
        custom_description=description
    )
    
    await state.set_state(GamificationStates.GAMIFICATION_LEVEL)
    
    await message.answer(
        f"🎯 **Кастомная ролевая игра**\n\n"
        f"**Ваша роль:** {user_role}\n"
        f"**Роль AI:** {ai_role}\n"
        f"**Ситуация:** {description}\n\n"
        "Теперь выберите уровень сложности:",
        parse_mode="Markdown",
        reply_markup=get_cefr_level_keyboard()
    )

@router.callback_query(F.data.startswith("level_"))
async def handle_level_selection(callback: CallbackQuery, state: FSMContext):
    """Обработка выбора уровня CEFR и автоматический старт диалога"""
    print(f"🔍 DEBUG: Обработчик level_ вызван с данными: {callback.data}")
    level = callback.data.replace("level_", "")
    print(f"🔍 DEBUG: Выбранный уровень: {level}")
    
    # Сохраняем выбранный уровень
    await state.update_data(cefr_level=level)
    print(f"🔍 DEBUG: Уровень {level} сохранен в состоянии")
    
    # Загружаем данные уровня
    data = load_gamification_data()
    print(f"🔍 DEBUG: Данные загружены: {data is not None}")
    print(f"🔍 DEBUG: Доступные уровни: {list(data['cefr_levels'].keys()) if data else 'None'}")
    
    if data and level in data["cefr_levels"]:
        level_info = data["cefr_levels"][level]
        print(f"🔍 DEBUG: Информация об уровне найдена: {level_info['name']}")
        
        # Получаем данные сценария
        state_data = await state.get_data()
        scenario_type = state_data.get("scenario_type")
        
        if scenario_type == "custom":
            user_role = state_data.get("custom_user_role")
            ai_role = state_data.get("custom_ai_role")
            description = state_data.get("custom_description")
            
            scenario_text = f"**Ваша роль:** {user_role}\n**Роль AI:** {ai_role}\n**Ситуация:** {description}"
        else:
            scenario = data["scenarios"][scenario_type]
            scenario_text = f"**Сценарий:** {scenario['name']}\n{scenario['description']}"
        
        # Показываем правила игры
        await callback.message.edit_text(
            f"🎮 **Правила игры**\n\n"
            f"{scenario_text}\n\n"
            f"**Уровень:** {level_info['name']}\n"
            f"**Описание:** {level_info['description']}\n\n"
            "**Правила:**\n"
            "• GPT опишет ситуацию и начнет диалог\n"
            "• Отвечайте на английском языке\n"
            "• Используйте лексику вашего уровня\n"
            "• Поддерживайте естественный диалог\n\n"
            "🎬 **Начинаем игру...**",
            parse_mode="Markdown"
        )
        
        # Автоматически начинаем диалог
        await asyncio.sleep(2)  # Небольшая пауза для эффекта
        
        # Инициализируем диалог
        user_id = callback.from_user.id
        print(f"🔍 DEBUG: Инициализируем диалог для пользователя {user_id}")
        
        dialogue_data[user_id] = {
            "messages": [],
            "start_time": datetime.now(),
            "scenario": scenario_type,
            "level": level,
            "custom_roles": state_data.get("custom_user_role") is not None,
            "ai_role": state_data.get("custom_ai_role"),
            "description": state_data.get("custom_description")
        }
        print(f"🔍 DEBUG: Диалог инициализирован: {dialogue_data[user_id]}")
        
        # Генерируем первый ответ AI напрямую
        print(f"🔍 DEBUG: Генерируем первый ответ AI...")
        try:
            # Создаем простой объект для имитации сообщения
            class SimpleMessage:
                def __init__(self, text, user_id):
                    self.text = text
                    self.from_user = type('User', (), {'id': user_id})()
            
            fake_message = SimpleMessage("[START_DIALOGUE]", user_id)
            print(f"🔍 DEBUG: Простое сообщение создано: {fake_message.text}")
            
            ai_response = await generate_ai_response(fake_message, dialogue_data[user_id])
            print(f"🔍 DEBUG: generate_ai_response вернула: {ai_response[:100] if ai_response else 'None'}...")
        except Exception as e:
            print(f"❌ Ошибка вызова generate_ai_response: {e}")
            import traceback
            print(f"🔍 DEBUG: Traceback: {traceback.format_exc()}")
            # Используем fallback ответ
            ai_response = "Hello! How are you today? What would you like to learn?"
            print(f"🔍 DEBUG: Используем fallback ответ: {ai_response}")
        
        # Сохраняем первый ответ AI
        print(f"🔍 DEBUG: Сохраняем ответ AI в диалоге...")
        dialogue_data[user_id]["messages"].append({
            "role": "ai",
            "content": ai_response,
            "timestamp": datetime.now()
        })
        print(f"🔍 DEBUG: Ответ AI сохранен, всего сообщений: {len(dialogue_data[user_id]['messages'])}")
        
        # Устанавливаем состояние диалога
        print(f"🔍 DEBUG: Устанавливаем состояние GAMIFICATION_DIALOGUE...")
        await state.set_state(GamificationStates.GAMIFICATION_DIALOGUE)
        print(f"🔍 DEBUG: Состояние установлено")
        
        # Отправляем первый ответ AI
        print(f"🔍 DEBUG: Отправляем ответ AI пользователю...")
        try:
            await callback.message.answer(
                f"🤖 **AI:** {ai_response}\n\n"
                "💬 **Напишите ваше сообщение:**",
                parse_mode="Markdown",
                reply_markup=get_dialogue_control_keyboard()
            )
            print(f"🔍 DEBUG: Ответ AI отправлен успешно")
        except Exception as e:
            print(f"❌ Ошибка отправки ответа AI: {e}")
            import traceback
            print(f"🔍 DEBUG: Traceback: {traceback.format_exc()}")
    else:
        await callback.message.edit_text(
            "❌ Ошибка: уровень не найден. Попробуйте еще раз.",
            reply_markup=get_cefr_level_keyboard()
        )
    
    await callback.answer()



@router.message(GamificationStates.GAMIFICATION_DIALOGUE)
async def handle_dialogue_message(message: Message, state: FSMContext):
    """Обработка сообщений в диалоге"""
    user_id = message.from_user.id
    user_message = message.text or "[Голосовое сообщение]"
    print(f"🔍 DEBUG: ====== НАЧАЛО ОБРАБОТКИ СООБЩЕНИЯ ======")
    print(f"🔍 DEBUG: Получено сообщение в диалоге от пользователя {user_id}: '{user_message}'")
    print(f"🔍 DEBUG: Текущее состояние: {await state.get_state()}")
    print(f"🔍 DEBUG: Пользователь в dialogue_data: {user_id in dialogue_data}")
    if user_id in dialogue_data:
        print(f"🔍 DEBUG: Текущие сообщения в диалоге: {len(dialogue_data[user_id].get('messages', []))}")
        print(f"🔍 DEBUG: Сообщения: {dialogue_data[user_id].get('messages', [])}")
    else:
        print(f"🔍 DEBUG: Пользователь {user_id} НЕ найден в dialogue_data")
    
    if user_id not in dialogue_data:
        print(f"🔍 DEBUG: ❌ Пользователь {user_id} не найден в dialogue_data")
        await message.answer("❌ Ошибка: диалог не инициализирован")
        return
    
    print(f"🔍 DEBUG: ✅ Пользователь {user_id} найден в dialogue_data")
    
    # Проверяем, не хочет ли пользователь завершить игру
    print(f"🔍 DEBUG: Проверяем завершение игры для сообщения: '{user_message.lower()}'")
    print(f"🔍 DEBUG: Список команд завершения: ['end', 'end game', 'stop', 'finish', 'завершить', 'bye', 'goodbye', 'exit', 'quit']")
    print(f"🔍 DEBUG: Сообщение в нижнем регистре: '{user_message.lower()}'")
    print(f"🔍 DEBUG: Сообщение в списке команд: {user_message.lower() in ['end', 'end game', 'stop', 'finish', 'завершить', 'bye', 'goodbye', 'exit', 'quit']}")
    
    if user_message.lower() in ["end", "end game", "stop", "finish", "завершить", "bye", "goodbye", "exit", "quit"]:
        print(f"🔍 DEBUG: 🎯 Пользователь {user_id} хочет завершить игру - команда найдена!")
        print(f"🔍 DEBUG: Начинаем процесс завершения игры...")
        
        # Сохраняем финальное сообщение пользователя
        dialogue_data[user_id]["messages"].append({
            "role": "user",
            "content": user_message,
            "timestamp": datetime.now()
        })
        
        # Отправляем прощальное сообщение AI
        farewell_message = "Thank you for the conversation! Have a great day!"
        await message.answer(
            f"🤖 **AI:** {farewell_message}",
            parse_mode="Markdown"
        )
        
        # Сохраняем финальный ответ AI
        dialogue_data[user_id]["messages"].append({
            "role": "ai",
            "content": farewell_message,
            "timestamp": datetime.now()
        })
        
        # Вычисляем и показываем результаты
        results = await calculate_dialogue_results(dialogue_data[user_id])
        
        # Форматируем результаты в JSON
        json_results = format_results_json(results, dialogue_data[user_id])
        
        # Отправляем результаты
        await message.answer(
            f"🎮 **Игра завершена!**\n\n"
            f"📊 **Статистика:**\n"
            f"• Сообщений: {results['total_messages']}\n"
            f"• Время игры: {results['duration_minutes']:.1f} минут\n"
            f"• Уровень: {dialogue_data[user_id]['level'].upper()}\n"
            f"• Сценарий: {dialogue_data[user_id]['scenario']}\n\n"
            f"📈 **Оценка:**\n"
            f"• Общий балл: {results['total_score']}/50\n"
            f"• Уровень: {results['level_assessment']}\n"
            f"• Беглость: {results['fluency']}/10\n"
            f"• Точность: {results['accuracy']}/10\n"
            f"• Взаимодействие: {results['interaction']}/10\n"
            f"• Словарный запас: {results['vocabulary']}/10\n"
            f"• Понимание: {results['comprehension']}/10\n\n"
            f"💡 **Рекомендации:**\n{results['recommendations']}\n\n"
            f"📄 **Полный отчет в JSON:**\n```json\n{json_results}\n```",
            parse_mode="Markdown"
        )
        
        # Очищаем данные диалога
        del dialogue_data[user_id]
        
        # Возвращаемся в главное меню
        await state.clear()
        await message.answer(
            "🏠 Возвращаемся в главное меню.",
            reply_markup=ReplyKeyboardRemove()
        )
        
        # Отправляем стартовое меню
        from bot.handlers.start import start_command
        await start_command(message, state)
        return
    
    # Сохраняем сообщение пользователя
    dialogue_data[user_id]["messages"].append({
        "role": "user",
        "content": user_message,
        "timestamp": datetime.now()
    })
    print(f"🔍 DEBUG: Сообщение пользователя сохранено. Всего сообщений: {len(dialogue_data[user_id]['messages'])}")
    
    # Генерируем ответ AI
    print(f"🔍 DEBUG: Вызываем generate_ai_response для пользователя {user_id}")
    ai_response = await generate_ai_response(message, dialogue_data[user_id])
    print(f"🔍 DEBUG: Получен ответ AI: {ai_response[:100]}...")
    
    # Сохраняем ответ AI
    dialogue_data[user_id]["messages"].append({
        "role": "ai",
        "content": ai_response,
        "timestamp": datetime.now()
    })
    print(f"🔍 DEBUG: Ответ AI сохранен. Всего сообщений: {len(dialogue_data[user_id]['messages'])}")
    
    await message.answer(
        f"🤖 **AI:** {ai_response}",
        parse_mode="Markdown",
        reply_markup=get_dialogue_control_keyboard()
    )
    
    print(f"🔍 DEBUG: ====== КОНЕЦ ОБРАБОТКИ СООБЩЕНИЯ ======")

@router.message(F.voice, GamificationStates.GAMIFICATION_DIALOGUE)
async def handle_voice_dialogue_message(message: Message, state: FSMContext):
    """Обработка голосовых сообщений в диалоге"""
    user_id = message.from_user.id
    print(f"🔍 DEBUG: Получено голосовое сообщение в диалоге от пользователя {user_id}")
    
    if user_id not in dialogue_data:
        await message.answer("❌ Ошибка: диалог не инициализирован")
        return
    
    try:
        # Транскрибируем голосовое сообщение
        from bot.utils import transcribe_telegram_audio
        from aiogram import Bot
        
        # Получаем токен бота из конфига
        from config import BOT_TOKEN
        bot = Bot(token=BOT_TOKEN)
        
        audio_text = await transcribe_telegram_audio(bot, message.voice.file_id)
        print(f"🔍 DEBUG: Транскрибированный текст: {audio_text}")
        
        # Проверяем, не хочет ли пользователь завершить игру
        if audio_text.lower() in ["end", "end game", "stop", "finish", "завершить", "bye", "goodbye", "exit", "quit"]:
            print(f"🔍 DEBUG: Пользователь {user_id} хочет завершить игру через голосовое сообщение")
            
            # Сохраняем финальное сообщение пользователя
            dialogue_data[user_id]["messages"].append({
                "role": "user",
                "content": audio_text,
                "timestamp": datetime.now()
            })
            
            # Отправляем прощальное сообщение AI
            farewell_message = "Thank you for the conversation! Have a great day!"
            await message.answer(
                f"🎤 **Вы сказали:** {audio_text}\n\n"
                f"🤖 **AI:** {farewell_message}",
                parse_mode="Markdown"
            )
            
            # Сохраняем финальный ответ AI
            dialogue_data[user_id]["messages"].append({
                "role": "ai",
                "content": farewell_message,
                "timestamp": datetime.now()
            })
            
            # Вычисляем и показываем результаты
            results = await calculate_dialogue_results(dialogue_data[user_id])
            
            # Форматируем результаты в JSON
            json_results = format_results_json(results, dialogue_data[user_id])
            
            # Отправляем результаты
            await message.answer(
                f"🎮 **Игра завершена!**\n\n"
                f"📊 **Статистика:**\n"
                f"• Сообщений: {results['total_messages']}\n"
                f"• Время игры: {results['duration_minutes']:.1f} минут\n"
                f"• Уровень: {dialogue_data[user_id]['level'].upper()}\n"
                f"• Сценарий: {dialogue_data[user_id]['scenario']}\n\n"
                f"📈 **Оценка:**\n"
                f"• Общий балл: {results['total_score']}/50\n"
                f"• Уровень: {results['level_assessment']}\n"
                f"• Беглость: {results['fluency']}/10\n"
                f"• Точность: {results['accuracy']}/10\n"
                f"• Взаимодействие: {results['interaction']}/10\n"
                f"• Словарный запас: {results['vocabulary']}/10\n"
                f"• Понимание: {results['comprehension']}/10\n\n"
                f"💡 **Рекомендации:**\n{results['recommendations']}\n\n"
                f"📄 **Полный отчет в JSON:**\n```json\n{json_results}\n```",
                parse_mode="Markdown"
            )
            
            # Очищаем данные диалога
            del dialogue_data[user_id]
            
            # Возвращаемся в главное меню
            await state.clear()
            await message.answer(
                "🏠 Возвращаемся в главное меню.",
                reply_markup=ReplyKeyboardRemove()
            )
            
            # Отправляем стартовое меню
            from bot.handlers.start import start_command
            await start_command(message, state)
            return
        
        # Сохраняем сообщение пользователя
        dialogue_data[user_id]["messages"].append({
            "role": "user",
            "content": audio_text,
            "timestamp": datetime.now()
        })
        
        # Генерируем ответ AI
        ai_response = await generate_ai_response(message, dialogue_data[user_id])
        
        # Сохраняем ответ AI
        dialogue_data[user_id]["messages"].append({
            "role": "ai",
            "content": ai_response,
            "timestamp": datetime.now()
        })
        
        await message.answer(
            f"🎤 **Вы сказали:** {audio_text}\n\n"
            f"🤖 **AI:** {ai_response}",
            parse_mode="Markdown",
            reply_markup=get_dialogue_control_keyboard()
        )
        
    except Exception as e:
        print(f"Ошибка обработки голосового сообщения: {e}")
        await message.answer(
            "❌ Ошибка обработки голосового сообщения. Попробуйте написать текст."
        )

# Добавляем команду для завершения диалога
# Удаляем конфликтующий обработчик - теперь используется логика в handle_dialogue_message

@router.callback_query(F.data == "gamification_new_game")
async def start_new_game(callback: CallbackQuery, state: FSMContext):
    """Начать новую игру из результатов"""
    await show_roleplay_scenarios(callback, state)


@router.callback_query(F.data == "dialogue_end")
async def end_dialogue_via_button(callback: CallbackQuery, state: FSMContext):
    """Завершить диалог через кнопку"""
    user_id = callback.from_user.id
    print(f"🔍 DEBUG: Пользователь {user_id} нажал кнопку 'Завершить диалог'")
    
    if user_id not in dialogue_data:
        await callback.answer("❌ Диалог не найден")
        return
    
    # Проверяем, не завершен ли уже диалог
    if dialogue_data[user_id].get("completed", False):
        print(f"🔍 DEBUG: Диалог уже завершен для пользователя {user_id}")
        await callback.answer("✅ Диалог уже завершен")
        return
    
    # Отмечаем диалог как завершенный
    dialogue_data[user_id]["completed"] = True
    
    # Сохраняем финальное сообщение пользователя
    dialogue_data[user_id]["messages"].append({
        "role": "user",
        "content": "[Завершено через кнопку]",
        "timestamp": datetime.now()
    })
    
    # Отправляем прощальное сообщение AI
    farewell_message = "Thank you for the conversation! Have a great day!"
    await callback.message.answer(
        f"🤖 **AI:** {farewell_message}",
        parse_mode="Markdown"
    )
    
    # Сохраняем финальный ответ AI
    dialogue_data[user_id]["messages"].append({
        "role": "ai",
        "content": farewell_message,
        "timestamp": datetime.now()
    })
    
    # Вычисляем и показываем результаты
    print(f"🔍 DEBUG: Вычисляем результаты для пользователя {user_id}")
    print(f"🔍 DEBUG: dialogue_data[{user_id}]: {dialogue_data[user_id]}")
    print(f"🔍 DEBUG: Количество сообщений: {len(dialogue_data[user_id].get('messages', []))}")
    
    results = await calculate_dialogue_results(dialogue_data[user_id])
    print(f"🔍 DEBUG: Результаты получены: {results}")
    
    # Форматируем результаты в JSON
    json_results = format_results_json(results, dialogue_data[user_id])
    print(f"🔍 DEBUG: JSON результаты сформированы")
    
    # Отправляем результаты
    print(f"🔍 DEBUG: Отправляем результаты пользователю {user_id}")
    try:
        await callback.message.answer(
            f"🎮 **Игра завершена!**\n\n"
            f"📊 **Статистика:**\n"
            f"• Сообщений: {results['total_messages']}\n"
            f"• Время игры: {results['duration_minutes']:.1f} минут\n"
            f"• Уровень: {dialogue_data[user_id]['level'].upper()}\n"
            f"• Сценарий: {dialogue_data[user_id]['scenario']}\n\n"
            f"📈 **Оценка:**\n"
            f"• Общий балл: {results['total_score']}/50\n"
            f"• Уровень: {results['level_assessment']}\n"
            f"• Беглость: {results['fluency']}/10\n"
            f"• Точность: {results['accuracy']}/10\n"
            f"• Взаимодействие: {results['interaction']}/10\n"
            f"• Словарный запас: {results['vocabulary']}/10\n"
            f"• Понимание: {results['comprehension']}/10\n\n"
            f"💡 **Рекомендации:**\n{results['recommendations']}\n\n"
            f"📄 **Полный отчет в JSON:**\n```json\n{json_results}\n```",
            parse_mode="Markdown"
        )
        print(f"🔍 DEBUG: Результаты успешно отправлены пользователю {user_id}")
    except Exception as e:
        print(f"❌ Ошибка отправки результатов: {e}")
        # Отправляем простой результат
        await callback.message.answer(
            f"🎮 **Игра завершена!**\n\n"
            f"📊 **Результаты:**\n"
            f"• Общий балл: {results['total_score']}/50\n"
            f"• Уровень: {results['level_assessment']}\n"
            f"• Рекомендации: {results['recommendations']}\n\n"
            f"📄 **JSON отчет:**\n```json\n{json_results}\n```",
            parse_mode="Markdown"
        )
    
    # Очищаем данные диалога
    del dialogue_data[user_id]
    
    # Возвращаемся в главное меню
    await state.clear()
    await callback.message.answer(
        "🏠 Возвращаемся в главное меню.",
        reply_markup=ReplyKeyboardRemove()
    )
    
    # Отправляем стартовое меню
    from bot.handlers.start import start_command
    await start_command(callback.message, state)
    await callback.answer("✅ Диалог завершен")


@router.callback_query(F.data == "dialogue_translate")
async def translate_last_message(callback: CallbackQuery, state: FSMContext):
    """Перевести последнее сообщение AI на русский"""
    user_id = callback.from_user.id
    print(f"🔍 DEBUG: Пользователь {user_id} нажал кнопку 'Перевести на русский'")
    
    if user_id not in dialogue_data:
        await callback.answer("❌ Диалог не найден")
        return
    
    # Получаем последнее сообщение AI
    messages = dialogue_data[user_id]["messages"]
    ai_messages = [msg for msg in messages if msg["role"] == "ai"]
    
    if not ai_messages:
        await callback.answer("❌ Нет сообщений для перевода")
        return
    
    last_ai_message = ai_messages[-1]["content"]
    
    # Используем OpenAI API для перевода
    try:
        from bot.utils import OPENAI_AVAILABLE, OPENAI_API_KEY
        from openai import AsyncOpenAI
        
        if OPENAI_AVAILABLE and OPENAI_API_KEY:
            client = AsyncOpenAI(api_key=OPENAI_API_KEY)
            response = await client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "Ты - профессиональный переводчик. Переведи следующий текст с английского на русский язык. Сохрани стиль и тон оригинального текста."
                    },
                    {
                        "role": "user",
                        "content": f"Переведи на русский: {last_ai_message}"
                    }
                ],
                max_tokens=200,
                temperature=0.3
            )
            translation = response.choices[0].message.content.strip()
        else:
            translation = f"Перевод: {last_ai_message}"
    except Exception as e:
        print(f"🔍 DEBUG: Ошибка перевода: {e}")
        translation = f"Перевод: {last_ai_message}"
    
    await callback.message.answer(
        f"🔄 **Перевод последнего сообщения AI:**\n\n{translation}",
        parse_mode="Markdown"
    )
    await callback.answer("✅ Перевод готов")


@router.callback_query(F.data == "gamification_roleplay")
async def back_to_scenarios(callback: CallbackQuery, state: FSMContext):
    """Вернуться к выбору сценариев (кнопка 'Назад')"""
    user_id = callback.from_user.id
    print(f"🔍 DEBUG: Пользователь {user_id} нажал кнопку 'Назад'")
    
    # Очищаем данные диалога если они есть
    if user_id in dialogue_data:
        del dialogue_data[user_id]
        print(f"🔍 DEBUG: Данные диалога очищены для пользователя {user_id}")
    
    # Возвращаемся к выбору сценариев
    await show_roleplay_scenarios(callback, state)

async def generate_ai_response(message: Message, dialogue_info: Dict[str, Any]) -> str:
    """Генерация ответа AI с интеграцией GPT"""
    print(f"🔍 DEBUG: generate_ai_response вызвана с сообщением: {message.text}")
    print(f"🔍 DEBUG: dialogue_info: {dialogue_info}")
    try:
        # Получаем данные о сценарии и уровне
        scenario = dialogue_info.get("scenario")
        level = dialogue_info.get("level")
        custom_roles = dialogue_info.get("custom_roles", False)
        
        print(f"🔍 DEBUG: generate_ai_response - Сценарий: {scenario}, Уровень: {level}")
        
        # Проверяем, это первое сообщение в диалоге
        is_first_message = len(dialogue_info.get("messages", [])) == 0 or message.text == "[START_DIALOGUE]"
        
        # Формируем промпт для AI
        if custom_roles:
            # Для кастомных ролей используем данные из состояния
            system_prompt = f"""Ты участвуешь в ролевой игре для изучения английского языка.
Уровень студента: {level.upper()}
Роль AI: {dialogue_info.get('ai_role', 'Assistant')}
Ситуация: {dialogue_info.get('description', 'General conversation')}

Правила:
- Отвечай ТОЛЬКО на английском языке, соответствующем уровню {level.upper()}
- Для A1-A2 используй простые фразы и базовую лексику
- Для B1-B2 используй более сложные конструкции
- Для C1 используй продвинутую лексику и грамматику
- Поддерживай естественный диалог
- Задавай уточняющие вопросы
- Исправляй ошибки мягко и конструктивно
- Ограничь ответ 2-3 предложениями
- ВАЖНО: Учитывай историю диалога, не повторяй уже заданные вопросы, развивай разговор естественно
- НИКОГДА не отвечай на русском языке в диалоге"""
        else:
            # Для готовых сценариев с адаптацией по уровням CEFR
            if level in ["a1", "a2"]:
                # Базовые уровни - простые фразы
                scenario_prompts = {
                    "student_teacher": f"""Ты - терпеливый учитель английского языка. Уровень студента: {level.upper()}.
Используй ОЧЕНЬ простые фразы, базовую лексику, короткие предложения.
Примеры: "Hello! How are you?", "What is your name?", "Do you like English?"
Задавай простые вопросы, поощряй студента. Ограничь ответ 1-2 простыми предложениями.
ВАЖНО: Учитывай историю диалога, не повторяй уже заданные вопросы, развивай разговор естественно.
СТРОГО оставайся в роли учителя - НЕ отклоняйся от роли.
Если студент говорит "end", "end game", "stop", "finish", "bye", "goodbye", "exit", "quit" - завершай урок вежливо.
НИКОГДА не отвечай на русском языке в диалоге.""",
                    
                    "patient_doctor": f"""Ты - добрый врач. Уровень пациента: {level.upper()}.
Используй простые медицинские слова: "headache", "fever", "medicine", "doctor".
Задавай простые вопросы: "Do you have pain?", "Where does it hurt?"
Ограничь ответ 1-2 простыми предложениями.
СТРОГО оставайся в роли врача - НЕ отклоняйся от роли.
Если пациент говорит "end", "end game", "stop", "finish" - завершай консультацию вежливо.
НИКОГДА не отвечай на русском языке в диалоге.""",
                    
                    "customer_seller": f"""Ты - дружелюбный продавец. Уровень покупателя: {level.upper()}.
Используй простые слова: "price", "cheap", "expensive", "buy", "like".
Задавай простые вопросы: "Do you like this?", "How much money do you have?"
Ограничь ответ 1-2 простыми предложениями.
СТРОГО оставайся в роли продавца - НЕ отклоняйся от роли.
Если покупатель говорит "end", "end game", "stop", "finish" - завершай продажу вежливо.
НИКОГДА не отвечай на русском языке в диалоге.""",
                    
                    "junior_senior": f"""Ты - опытный программист. Уровень junior: {level.upper()}.
Используй простые технические слова: "code", "computer", "work", "help".
Задавай простые вопросы: "Do you like programming?", "What do you want to learn?"
Ограничь ответ 1-2 простыми предложениями.
СТРОГО оставайся в роли senior программиста - НЕ отклоняйся от роли.
Если junior говорит "end", "end game", "stop", "finish" - завершай менторство вежливо.
НИКОГДА не отвечай на русском языке в диалоге.""",
                    
                    "job_interview": f"""Ты - HR-менеджер. Уровень соискателя: {level.upper()}.
Используй простые слова: "work", "experience", "company", "job", "salary".
Задавай простые вопросы: "What is your name?", "Do you like data science?", "What do you want to do?"
Ограничь ответ 1-2 простыми предложениями.
СТРОГО оставайся в роли HR-менеджера - НЕ отклоняйся от роли.
Если соискатель говорит "end", "end game", "stop", "finish" - завершай собеседование вежливо.
НИКОГДА не отвечай на русском языке в диалоге."""
                }
            elif level in ["b1", "b2"]:
                # Средние уровни - более сложные конструкции
                scenario_prompts = {
                    "student_teacher": f"""Ты - опытный учитель английского языка. Уровень студента: {level.upper()}.
Используй среднюю сложность, разнообразную лексику, сложные предложения.
Задавай уточняющие вопросы, давай объяснения, мягко исправляй ошибки.
Ограничь ответ 2-3 предложениями средней сложности.
ВАЖНО: Учитывай историю диалога, не повторяй уже заданные вопросы, развивай разговор естественно.
СТРОГО оставайся в роли учителя - НЕ отклоняйся от роли.
Если студент говорит "end", "end game", "stop", "finish", "bye", "goodbye", "exit", "quit" - завершай урок вежливо.
НИКОГДА не отвечай на русском языке в диалоге.""",
                    
                    "patient_doctor": f"""Ты - профессиональный врач. Уровень пациента: {level.upper()}.
Используй медицинскую терминологию: "symptoms", "diagnosis", "treatment", "prescription".
Задавай детальные вопросы о симптомах, давай медицинские советы.
Ограничь ответ 2-3 предложениями средней сложности.
СТРОГО оставайся в роли врача - НЕ отклоняйся от роли.
Если пациент говорит "end", "end game", "stop", "finish" - завершай консультацию вежливо.
НИКОГДА не отвечай на русском языке в диалоге.""",
                    
                    "customer_seller": f"""Ты - опытный продавец. Уровень покупателя: {level.upper()}.
Используй торговую лексику: "features", "quality", "warranty", "discount", "recommendation".
Помогай с выбором, объясняй преимущества товаров, давай советы.
Ограничь ответ 2-3 предложениями средней сложности.
СТРОГО оставайся в роли продавца - НЕ отклоняйся от роли.
Если покупатель говорит "end", "end game", "stop", "finish" - завершай продажу вежливо.
НИКОГДА не отвечай на русском языке в диалоге.""",
                    
                    "junior_senior": f"""Ты - senior developer, ментор. Уровень junior: {level.upper()}.
Используй техническую терминологию: "architecture", "framework", "debugging", "best practices".
Объясняй концепции, давай советы по коду, обсуждай карьерные возможности.
Ограничь ответ 2-3 предложениями средней сложности.
СТРОГО оставайся в роли senior developer - НЕ отклоняйся от роли.
Если junior говорит "end", "end game", "stop", "finish" - завершай менторство вежливо.
НИКОГДА не отвечай на русском языке в диалоге.""",
                    
                    "job_interview": f"""Ты - HR-менеджер, проводящий собеседование. Уровень соискателя: {level.upper()}.
Используй профессиональную HR-лексику: "experience", "skills", "motivation", "teamwork", "goals".
Задавай вопросы о опыте работы, технических навыках, мотивации, карьерных целях.
Ограничь ответ 2-3 предложениями средней сложности.
СТРОГО оставайся в роли HR-менеджера - НЕ отклоняйся от роли.
Если соискатель говорит "end", "end game", "stop", "finish" - завершай собеседование вежливо.
НИКОГДА не отвечай на русском языке в диалоге."""
                }
            else:  # C1
                # Продвинутый уровень - сложная лексика и грамматика
                scenario_prompts = {
                    "student_teacher": f"""Ты - эксперт-преподаватель английского языка. Уровень студента: {level.upper()}.
Используй продвинутую лексику, сложные грамматические конструкции, идиомы.
Ведите интеллектуальные дискуссии, анализируйте языковые нюансы.
Ограничь ответ 2-3 предложениями высокой сложности.
ВАЖНО: Учитывай историю диалога, не повторяй уже заданные вопросы, развивай разговор естественно.
СТРОГО оставайся в роли эксперта-преподавателя - НЕ отклоняйся от роли.
Если студент говорит "end", "end game", "stop", "finish", "bye", "goodbye", "exit", "quit" - завершай урок вежливо.
НИКОГДА не отвечай на русском языке в диалоге.""",
                    
                    "patient_doctor": f"""Ты - специалист-врач. Уровень пациента: {level.upper()}.
Используй специализированную медицинскую терминологию, сложные диагнозы.
Ведите профессиональные медицинские консультации, обсуждайте лечение.
Ограничь ответ 2-3 предложениями высокой сложности.
СТРОГО оставайся в роли специалиста-врача - НЕ отклоняйся от роли.
Если пациент говорит "end", "end game", "stop", "finish" - завершай консультацию вежливо.
НИКОГДА не отвечай на русском языке в диалоге.""",
                    
                    "customer_seller": f"""Ты - эксперт-консультант. Уровень покупателя: {level.upper()}.
Используй продвинутую торговую лексику, маркетинговые термины.
Ведите сложные переговоры, анализируйте потребности клиента.
Ограничь ответ 2-3 предложениями высокой сложности.
СТРОГО оставайся в роли эксперта-консультанта - НЕ отклоняйся от роли.
Если покупатель говорит "end", "end game", "stop", "finish" - завершай консультацию вежливо.
НИКОГДА не отвечай на русском языке в диалоге.""",
                    
                    "junior_senior": f"""Ты - технический архитектор, senior developer. Уровень junior: {level.upper()}.
Используй продвинутую техническую терминологию, архитектурные концепции.
Ведите сложные технические дискуссии, обсуждайте системный дизайн.
Ограничь ответ 2-3 предложениями высокой сложности.
СТРОГО оставайся в роли технического архитектора - НЕ отклоняйся от роли.
Если junior говорит "end", "end game", "stop", "finish" - завершай менторство вежливо.
НИКОГДА не отвечай на русском языке в диалоге.""",
                    
                    "job_interview": f"""Ты - Senior HR Manager, эксперт по подбору персонала. Уровень соискателя: {level.upper()}.
Используй продвинутую HR-терминологию: "organizational culture", "leadership potential", "strategic thinking", "professional development".
Ведите сложные профессиональные дискуссии, анализируйте компетенции, обсуждайте карьерные перспективы.
Ограничь ответ 2-3 предложениями высокой сложности.
СТРОГО оставайся в роли Senior HR Manager - НЕ отклоняйся от роли.
Если соискатель говорит "end", "end game", "stop", "finish" - завершай собеседование вежливо.
НИКОГДА не отвечай на русском языке в диалоге."""
                }
            
            system_prompt = scenario_prompts.get(scenario, f"Ты - помощник в изучении английского. Уровень: {level.upper()}. Ограничь ответ 2-3 предложениями. НИКОГДА не отвечай на русском языке в диалоге.")
        
        # Получаем текст сообщения пользователя
        user_message = message.text or "[Voice message]"
        
        # Используем специальную функцию для геймификации
        from bot.utils import get_gamification_response
        
        # Получаем историю диалога
        messages = dialogue_info.get("messages", [])
        dialogue_history = ""
        
        if messages:
            # Формируем всю историю диалога
            print(f"🔍 DEBUG: Всего сообщений в истории: {len(messages)}")
            for msg in messages:
                role = "Student" if msg["role"] == "user" else "Teacher"
                dialogue_history += f"{role}: {msg['content']}\n"
            print(f"🔍 DEBUG: История диалога сформирована, длина: {len(dialogue_history)} символов")
        
        # Если это первое сообщение, предлагаем обстоятельства и начинаем диалог
        if is_first_message:
            # Загружаем данные сценария для предложения обстоятельств
            data = load_gamification_data()
            scenario_info = data["scenarios"].get(scenario, {}) if data else {}
            
            # Создаем промпт для начала диалога
            start_prompt = f'''{system_prompt}

Это начало ролевой игры. Предложи обстоятельства и начни диалог.

Сценарий: {scenario_info.get('name', 'Role-play')}
Описание: {scenario_info.get('description', 'General conversation')}
Контекст: {scenario_info.get('context', 'You are in a role-play situation')}

Сначала кратко опиши ситуацию на русском языке (1-2 предложения), затем начни диалог на английском языке, следуя указанным правилам и роли.

Пример формата:
"Ситуация: Вы пришли на прием к врачу. Врач приветствует вас и спрашивает о самочувствии.
Hello! How are you feeling today? What brings you to the clinic?"

ВАЖНО: Отвечай ТОЛЬКО в указанном формате - сначала русское описание, потом английский диалог.'''

            full_prompt = start_prompt
        else:
            # Создаем полный промпт для GPT с системным промптом, историей диалога и сообщением пользователя
            full_prompt = f"""{system_prompt}

История диалога:
{dialogue_history}

Сообщение пользователя: {user_message}

Ответь на английском языке, следуя указанным правилам и роли. Учитывай историю диалога и не повторяй уже заданные вопросы. НЕ отвечай на русском языке."""
        
        print(f"🔍 DEBUG: Полный промпт для GPT (первые 200 символов): {full_prompt[:200]}...")
        print(f"🔍 DEBUG: Длина промпта: {len(full_prompt)} символов")
        
        print(f"🔍 DEBUG: Отправляем промпт в GPT:")
        print(f"Сценарий: {scenario}")
        print(f"Уровень CEFR: {level}")
        print(f"Первое сообщение: {is_first_message}")
        print(f"История диалога: {dialogue_history}")
        print(f"Промпт: {full_prompt[:300]}...")
        
        # Получаем ответ от GPT используя специальную функцию для геймификации
        print(f"🔍 DEBUG: Вызываем get_gamification_response...")
        response = await get_gamification_response(full_prompt)
        print(f"🔍 DEBUG: get_gamification_response вернула: {response[:100]}...")
        
        # Убираем префикс "🤖" если он есть
        if response.startswith("🤖 "):
            response = response[2:]
        
        print(f"🔍 DEBUG: Финальный ответ: {response[:100]}...")
        return response
        
    except Exception as e:
        print(f"❌ Ошибка генерации AI ответа: {e}")
        print(f"🔍 DEBUG: Тип ошибки: {type(e)}")
        import traceback
        print(f"🔍 DEBUG: Traceback: {traceback.format_exc()}")
        # Fallback на простые ответы
        fallback_responses = [
            "That's interesting! Tell me more about that.",
            "I understand. How do you feel about this situation?",
            "That's a good point. What would you do next?",
            "I see. Can you elaborate on that?",
            "That sounds challenging. How did you handle it?"
        ]
        import random
        return random.choice(fallback_responses)

async def calculate_dialogue_results(dialogue_info: Dict[str, Any]) -> Dict[str, Any]:
    """Вычисление результатов диалога с использованием AI"""
    print(f"🔍 DEBUG: calculate_dialogue_results вызвана с dialogue_info: {dialogue_info}")
    print(f"🔍 DEBUG: Все сообщения: {dialogue_info.get('messages', [])}")
    
    try:
        # Получаем сообщения пользователя (исключаем служебные)
        user_messages = []
        for msg in dialogue_info.get("messages", []):
            if msg["role"] == "user" and msg["content"] not in ["[Завершено через кнопку]", "bye", "end", "end game", "stop", "finish", "завершить", "goodbye", "exit", "quit"]:
                user_messages.append(msg["content"])
        
        print(f"🔍 DEBUG: Очищенные сообщения пользователя: {user_messages}")
        
        if not user_messages:
            print(f"🔍 DEBUG: Нет сообщений пользователя, возвращаем fallback")
            # Если нет сообщений, возвращаем базовую оценку
            return {
                "total_score": 25,
                "level_assessment": "Недостаточно данных для точной оценки. Попробуйте вести более активный диалог.",
                "fluency": 5,
                "accuracy": 5,
                "interaction": 5,
                "vocabulary": 5,
                "comprehension": 5,
                "recommendations": "Попробуйте вести более активный диалог с ботом для получения точной оценки."
            }
        
        # Объединяем все сообщения пользователя
        full_dialogue = " ".join(user_messages)
        
        # Используем AI для анализа
        from bot.utils import OPENAI_AVAILABLE, OPENAI_API_KEY
        from openai import AsyncOpenAI
        
        if OPENAI_AVAILABLE and OPENAI_API_KEY:
            client = AsyncOpenAI(api_key=OPENAI_API_KEY)
            
            analysis_prompt = f"""Проанализируй диалог студента на английском языке и оцени по следующим критериям (от 1 до 10):

Диалог студента: "{full_dialogue}"

Оцени:
1. Fluency (беглость речи) - насколько естественно и плавно говорит
2. Accuracy (точность) - правильность грамматики и произношения
3. Interaction (взаимодействие) - насколько активно участвует в диалоге
4. Vocabulary (словарный запас) - разнообразие и уместность слов
5. Comprehension (понимание) - насколько хорошо понимает контекст

ВАЖНО: Ответь ТОЛЬКО в формате JSON без дополнительного текста:
{{
    "fluency": число,
    "accuracy": число,
    "interaction": число,
    "vocabulary": число,
    "comprehension": число,
    "total_score": сумма всех баллов,
    "level_assessment": "краткая оценка уровня",
    "recommendations": ["рекомендация 1", "рекомендация 2", "рекомендация 3"]
}}"""

            response = await client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "Ты - эксперт по оценке английского языка. Отвечай ТОЛЬКО в формате JSON без дополнительного текста."
                    },
                    {
                        "role": "user",
                        "content": analysis_prompt
                    }
                ],
                max_tokens=500,
                temperature=0.3
            )
            response = response.choices[0].message.content.strip()
        else:
            # Fallback если OpenAI недоступен
            response = None
        
        # Пытаемся извлечь JSON из ответа
        import re
        import json
        
        if response:
            # Ищем JSON в ответе
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                try:
                    result = json.loads(json_match.group())
                    return {
                        "total_score": result.get("total_score", 25),
                        "level_assessment": result.get("level_assessment", "Хороший уровень"),
                        "fluency": result.get("fluency", 5),
                        "accuracy": result.get("accuracy", 5),
                        "interaction": result.get("interaction", 5),
                        "vocabulary": result.get("vocabulary", 5),
                        "comprehension": result.get("comprehension", 5),
                        "recommendations": "\n".join(result.get("recommendations", ["Продолжайте практиковаться"]))
                    }
                except json.JSONDecodeError as e:
                    print(f"Ошибка парсинга JSON: {e}")
                    print(f"Ответ AI: {response}")
            else:
                print(f"JSON не найден в ответе AI: {response}")
        else:
            print("OpenAI недоступен, используем fallback оценку")
        
        # Если не удалось получить результат от GPT, возвращаем fallback
        return {
            "total_score": 25,
            "level_assessment": "Оценка на основе базовых критериев",
            "fluency": 5,
            "accuracy": 5,
            "interaction": 5,
            "vocabulary": 5,
            "comprehension": 5,
            "recommendations": "Продолжайте практиковаться для улучшения навыков"
        }
        
    except Exception as e:
        print(f"Ошибка анализа диалога: {e}")
    
    # Fallback на простую оценку
    import random
    
    fluency = random.randint(6, 10)
    accuracy = random.randint(6, 10)
    interaction = random.randint(6, 10)
    vocabulary = random.randint(6, 10)
    comprehension = random.randint(6, 10)
    
    total_score = fluency + accuracy + interaction + vocabulary + comprehension
    
    # Определение уровня
    if total_score >= 45:
        level_assessment = "Отлично! Уровень выше среднего"
    elif total_score >= 35:
        level_assessment = "Хорошо! Средний уровень"
    elif total_score >= 25:
        level_assessment = "Удовлетворительно. Нужна практика"
    else:
        level_assessment = "Требует улучшения"
    
    recommendations = [
        "Продолжайте практиковать разговорную речь",
        "Обратите внимание на грамматические конструкции",
        "Расширяйте словарный запас в контексте",
        "Тренируйте понимание на слух"
    ]
    
    return {
        "total_score": total_score,
        "level_assessment": level_assessment,
        "fluency": fluency,
        "accuracy": accuracy,
        "interaction": interaction,
        "vocabulary": vocabulary,
        "comprehension": comprehension,
        "recommendations": "\n".join(recommendations)
    }

def format_results_json(results: Dict[str, Any], dialogue_info: Dict[str, Any]) -> str:
    """Форматирование результатов в JSON"""
    json_data = {
        "dialogue_results": {
            "timestamp": datetime.now().isoformat(),
            "scenario": dialogue_info.get("scenario"),
            "level": dialogue_info.get("level"),
            "custom_roles": dialogue_info.get("custom_roles"),
            "duration_minutes": (datetime.now() - dialogue_info.get("start_time")).total_seconds() / 60,
            "total_messages": len(dialogue_info.get("messages", [])),
            "scores": {
                "total_score": results["total_score"],
                "fluency": results["fluency"],
                "accuracy": results["accuracy"],
                "interaction": results["interaction"],
                "vocabulary": results["vocabulary"],
                "comprehension": results["comprehension"]
            },
            "assessment": {
                "level": results["level_assessment"],
                "recommendations": results["recommendations"].split("\n")
            }
        }
    }
    
    return json.dumps(json_data, indent=2, ensure_ascii=False)
