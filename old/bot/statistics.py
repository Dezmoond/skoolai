import json
import os
from config import DATA_PATH, CURRENT_LESSON_ID
from datetime import datetime
from collections import defaultdict
from typing import Dict, Any, Tuple, List
import traceback

class UserStatistics:
    def __init__(self, data_file="user_statistics.json"):
        self.data_file = os.path.join(DATA_PATH, data_file)
        self._load_data()

    def _load_data(self):
        """Загружает данные статистики из файла. Добавлена базовая миграция."""
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r', encoding='utf-8') as f:
                try:
                    self.data = json.load(f)
                    for user_id_str, user_stats in list(self.data.items()):
                        # Миграция старых данных, если необходимо
                        if "lesson_progress" in user_stats and "lessons" not in user_stats:
                            print(f"DEBUG: Миграция данных для пользователя {user_id_str} из старой структуры.")
                            lessons_data = {
                                CURRENT_LESSON_ID: {
                                    "status": "completed" if user_stats.get("lessons_completed_count",
                                                                            0) > 0 else "in_progress",
                                    "blocks": {
                                        "terms": user_stats["lesson_progress"].get("terms", {"completed": False,
                                                                                             "average_score": None}),
                                        "pronunciation": user_stats["lesson_progress"].get("pronunciation",
                                                                                           {"completed": False,
                                                                                            "average_score": None}),
                                        "pronunciation_attempts": user_stats.get("pronunciation_attempts", [])
                                    },
                                    "overall_lesson_score": None
                                }
                            }
                            user_stats["total_lessons_completed"] = user_stats.pop("lessons_completed_count", 0)
                            user_stats["lessons"] = lessons_data
                            user_stats.pop("lesson_progress", None)
                            user_stats.pop("pronunciation_attempts", None)
                            self._save_data()
                        # Убедимся, что все необходимые блоки и подблоки инициализированы
                        lesson_stats = user_stats["lessons"].get(CURRENT_LESSON_ID)
                        if lesson_stats:
                            if "lexical" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["lexical"] = {"completed": False, "average_score": None}
                            if "lexical_en_to_ru" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["lexical_en_to_ru"] = {"completed": False, "average_score": None,
                                                                              "attempts": []}
                            if "lexical_ru_to_en" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["lexical_ru_to_en"] = {"completed": False, "average_score": None,
                                                                              "attempts": []}
                            if "lexical_word_build" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["lexical_word_build"] = {"completed": False,
                                                                                "average_score": None, "attempts": []}
                            if "grammar" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["grammar"] = {"completed": False, "average_score": None}
                            # НОВЫЕ ИНИЦИАЛИЗАЦИИ ДЛЯ lexico_grammar и его подблоков
                            if "lexico_grammar" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["lexico_grammar"] = {"completed": False, "average_score": None}
                            if "lexico_grammar_verb" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["lexico_grammar_verb"] = {"completed": False,
                                                                                 "average_score": None, "attempts": []}
                            if "lexico_grammar_mchoice" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["lexico_grammar_mchoice"] = {"completed": False,
                                                                                    "average_score": None,
                                                                                    "attempts": []}
                            if "lexico_grammar_negative" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["lexico_grammar_negative"] = {"completed": False,
                                                                                     "average_score": None,
                                                                                     "attempts": []}
                            if "lexico_grammar_question" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["lexico_grammar_question"] = {"completed": False,
                                                                                     "average_score": None,
                                                                                     "attempts": []}
                            if "lexico_grammar_missing_word" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["lexico_grammar_missing_word"] = {"completed": False,
                                                                                         "average_score": None,
                                                                                         "attempts": []}
                            # НОВЫЕ ИНИЦИАЛИЗАЦИИ ДЛЯ listening и его подблоков
                            if "listening" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["listening"] = {"completed": False, "average_score": None}
                            if "listening_true_false" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["listening_true_false"] = {"completed": False,
                                                                                  "average_score": None, "attempts": []}
                            if "listening_choice" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["listening_choice"] = {"completed": False,
                                                                              "average_score": None, "attempts": []}
                            if "listening_phrases" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["listening_phrases"] = {"completed": False,
                                                                               "average_score": None, "attempts": []}
                            # НОВЫЕ ИНИЦИАЛИЗАЦИИ ДЛЯ writing и его подблоков
                            if "writing" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["writing"] = {"completed": False, "average_score": None}
                            if "writing_sentences" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["writing_sentences"] = {"completed": False,
                                                                               "average_score": None, "attempts": []}
                            if "writing_translation" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["writing_translation"] = {"completed": False,
                                                                                 "average_score": None, "attempts": []}
                            # НОВЫЕ ИНИЦИАЛИЗАЦИИ ДЛЯ speaking и его подблоков
                            if "speaking" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["speaking"] = {"completed": False, "average_score": None}
                            if "speaking_topics" not in lesson_stats["blocks"]:
                                lesson_stats["blocks"]["speaking_topics"] = {"completed": False,
                                                                             "average_score": None, "attempts": []}


                except json.JSONDecodeError:
                    self.data = {}
        else:
            self.data = {}

    def _save_data(self):
        """Сохраняет данные статистики в файл."""
        print(f"DEBUG: Вход в _save_data. Путь файла: {self.data_file}") # НОВОЕ ОТЛАДОЧНОЕ СООБЩЕНИЕ
        try:
            os.makedirs(DATA_PATH, exist_ok=True)
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=4, ensure_ascii=False)
            print(f"DEBUG: Данные успешно сохранены в {self.data_file}.") # НОВОЕ ОТЛАДОЧНОЕ СООБЩЕНИЕ
        except IOError as e:
            print(f"ERROR: Ошибка ввода/вывода при сохранении данных: {e}")
            print(traceback.format_exc())
        except Exception as e:
            print(f"ERROR: Неизвестная ошибка при сохранении данных: {e}")
            print(traceback.format_exc())
        print(f"DEBUG: Выход из _save_data.") # НОВОЕ ОТЛАДОЧНОЕ СООБЩЕНИЕ

    def get_user_stats(self, user_id: int):
        """Возвращает статистику для конкретного пользователя, инициализируя если нет."""
        user_id_str = str(user_id)
        if user_id_str not in self.data:
            self.data[user_id_str] = self._get_default_user_data_structure()
            self._save_data()
        return self.data[user_id_str]

    def _get_default_user_data_structure(self):
        """Возвращает структуру по умолчанию для нового пользователя (общая)."""
        return {
            "lessons": {},
            "total_lessons_completed": 0,
            "global_settings": {}
        }

    def _get_default_lesson_structure(self, lesson_id: str):
        """
        Возвращает структуру по умолчанию для нового урока.
        """
        return {
            "status": "in_progress",
            "blocks": {
                "terms": {"completed": False, "average_score": None},
                "pronunciation": {"completed": False, "average_score": None, "attempts": []},
                "lexical": {"completed": False, "average_score": None},  # Общий блок лексики
                "lexical_en_to_ru": {"completed": False, "average_score": None, "attempts": []},
                "lexical_ru_to_en": {"completed": False, "average_score": None, "attempts": []},
                "lexical_word_build": {"completed": False, "average_score": None, "attempts": []},
                "grammar": {"completed": False, "average_score": None},
                # НОВЫЕ БЛОКИ ДЛЯ lexico_grammar
                "lexico_grammar": {"completed": False, "average_score": None},  # Общий блок лексико-грамматики
                "lexico_grammar_verb": {"completed": False, "average_score": None, "attempts": []},
                "lexico_grammar_mchoice": {"completed": False, "average_score": None, "attempts": []},
                "lexico_grammar_negative": {"completed": False, "average_score": None, "attempts": []},
                "lexico_grammar_question": {"completed": False, "average_score": None, "attempts": []},
                "lexico_grammar_missing_word": {"completed": False, "average_score": None, "attempts": []},
                # НОВЫЕ БЛОКИ ДЛЯ listening
                "listening": {"completed": False, "average_score": None}, # Общий блок аудирования
                "listening_true_false": {"completed": False, "average_score": None, "attempts": []},
                "listening_choice": {"completed": False, "average_score": None, "attempts": []},
                "listening_phrases": {"completed": False, "average_score": None, "attempts": []},
                # НОВЫЕ БЛОКИ ДЛЯ writing
                "writing": {"completed": False, "average_score": None}, # Общий блок письменной речи
                "writing_sentences": {"completed": False, "average_score": None, "attempts": []},
                "writing_translation": {"completed": False, "average_score": None, "attempts": []},
                # НОВЫЕ БЛОКИ ДЛЯ speaking
                "speaking": {"completed": False, "average_score": None}, # Общий блок говорения
                "speaking_topics": {"completed": False, "average_score": None, "attempts": []},
            },
            "overall_lesson_score": None
        }

    def get_lesson_stats(self, user_id: int, lesson_id: str = CURRENT_LESSON_ID):
        """Получает статистику для конкретного урока пользователя, инициализируя если нет."""
        user_id_str = str(user_id)
        user_data = self.get_user_stats(user_id)
        if lesson_id not in user_data["lessons"]:
            user_data["lessons"][lesson_id] = self._get_default_lesson_structure(lesson_id)
            self._save_data()
        return user_data["lessons"][lesson_id]

    def update_block_status(self, user_id: int, block_name: str, completed: bool, average_score: float = None,
                            lesson_id: str = CURRENT_LESSON_ID):
        """Обновляет статус прохождения блока и его средний балл внутри конкретного урока."""
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)

        if block_name not in lesson_stats["blocks"]:
            # Инициализируем блок, если его нет
            lesson_stats["blocks"][block_name] = {"completed": False, "average_score": None}
            if (block_name.startswith("lexical_") or
                block_name.startswith("lexico_grammar_") or
                block_name.startswith("listening_") or
                block_name.startswith("writing_") or # Добавлено для writing
                block_name.startswith("speaking_")) and "attempts" not in \
                    lesson_stats["blocks"][block_name]:
                lesson_stats["blocks"][block_name]["attempts"] = []

        lesson_stats["blocks"][block_name]["completed"] = completed
        if average_score is not None:
            lesson_stats["blocks"][block_name]["average_score"] = average_score
        self._save_data()

    def add_pronunciation_attempt(self, user_id: int, word: str, score: float, lesson_id: str = CURRENT_LESSON_ID):
        """
        Добавляет/обновляет результат одной попытки произношения для конкретного слова
        в текущем блоке произношения текущего урока.
        """
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)
        pronunciation_block = lesson_stats["blocks"]["pronunciation"]

        if "attempts" not in pronunciation_block:
            pronunciation_block["attempts"] = []

        found = False
        for attempt in pronunciation_block["attempts"]:
            if attempt["word"] == word:
                attempt["score"] = score
                attempt["timestamp"] = datetime.now().isoformat()
                found = True
                break
        if not found:
            pronunciation_block["attempts"].append({
                "word": word,
                "score": score,
                "timestamp": datetime.now().isoformat()
            })
        self._save_data()

    def get_current_pronunciation_attempts(self, user_id: int, lesson_id: str = CURRENT_LESSON_ID) -> list:
        """Возвращает список всех сохраненных попыток произношения для текущего урока."""
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)
        return lesson_stats["blocks"].get("pronunciation", {}).get("attempts", [])

    def calculate_average_pronunciation_score_for_block(self, user_id: int,
                                                        lesson_id: str = CURRENT_LESSON_ID) -> float:
        """
        Рассчитывает средний процент произношения для блока,
        учитывая только последний результат для каждого уникального слова.
        """
        attempts = self.get_current_pronunciation_attempts(user_id, lesson_id)

        last_scores = {}
        for attempt in attempts:
            last_scores[attempt["word"]] = attempt["score"]

        if not last_scores:
            return 0.0

        total_score = sum(last_scores.values())
        return total_score / len(last_scores)

    def mark_lesson_completed(self, user_id: int, lesson_id: str = CURRENT_LESSON_ID):
        """Отмечает урок как завершенный и увеличивает общий счетчик."""
        user_data = self.get_user_stats(user_id)
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)

        if lesson_stats["status"] != "completed":
            lesson_stats["status"] = "completed"
            user_data["total_lessons_completed"] += 1
            print(
                f"DEBUG: Пользователь {user_id} завершил урок '{lesson_id}'. Всего уроков: {user_data['total_lessons_completed']}")
            self._save_data()
        else:
            print(f"DEBUG: Урок '{lesson_id}' для пользователя {user_id} уже был отмечен как завершенный.")

    def is_block_completed(self, user_id: int, block_name: str, lesson_id: str = CURRENT_LESSON_ID) -> bool:
        """Проверяет, пройден ли определенный блок для пользователя в конкретном уроке."""
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)
        # Проверяем, существует ли блок и имеет ли он ключ 'completed'
        if block_name in lesson_stats["blocks"]:
            return lesson_stats["blocks"][block_name].get("completed", False)
        # Если блок не существует, он не может быть завершен
        return False

    # --- Методы для лексического блока ---
    def add_lexical_attempt(self, user_id: int, sub_block_name: str, word: str, is_correct: bool,
                            lesson_id: str = CURRENT_LESSON_ID):
        """Добавляет попытку для конкретного слова в лексическом подблоке."""
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)
        block_key = f"lexical_{sub_block_name}" if sub_block_name in ["en_to_ru", "ru_to_en",
                                                                      "word_build"] else f"lexico_grammar_{sub_block_name}"  # Адаптировано для lexico_grammar

        if block_key not in lesson_stats["blocks"]:
            lesson_stats["blocks"][block_key] = {"completed": False, "average_score": None, "attempts": []}
        elif "attempts" not in lesson_stats["blocks"][block_key]:
            lesson_stats["blocks"][block_key]["attempts"] = []

        # Обновляем существующую попытку или добавляем новую
        found = False
        for attempt in lesson_stats["blocks"][block_key]["attempts"]:
            if attempt["word"] == word:
                attempt["is_correct"] = is_correct # Обновляем результат
                attempt["timestamp"] = datetime.now().isoformat()
                found = True
                break
        if not found:
            lesson_stats["blocks"][block_key]["attempts"].append({
                "word": word,
                "is_correct": is_correct,
                "timestamp": datetime.now().isoformat()
            })
        self._save_data()

    def get_lexical_block_score(self, user_id: int, sub_block_name: str,
                                lesson_id: str = CURRENT_LESSON_ID) -> Tuple[int, int]:
        """
        Возвращает (количество_правильных_уникальных_слов, общее_количество_уникальных_слов)
        для заданного лексического подблока.
        Учитывается только последний результат для каждого уникального слова.
        """
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)
        block_key = f"lexical_{sub_block_name}" if sub_block_name in ["en_to_ru", "ru_to_en",
                                                                      "word_build"] else f"lexico_grammar_{sub_block_name}"  # Адаптировано для lexico_grammar

        lexical_data = lesson_stats["blocks"].get(block_key, {})
        attempts = lexical_data.get("attempts", [])

        unique_correct_words = set()
        unique_total_words = set()

        # Собираем только последние попытки для каждого слова
        latest_attempts = {}
        for attempt in attempts:
            latest_attempts[attempt["word"]] = attempt["is_correct"]

        for word, is_correct in latest_attempts.items():
            unique_total_words.add(word)
            if is_correct:
                unique_correct_words.add(word)

        return len(unique_correct_words), len(unique_total_words)

    def get_overall_lexical_score(self, user_id: int, lesson_id: str = CURRENT_LESSON_ID) -> float:
        """
        Рассчитывает общий средний балл по основным лексическим подблокам (en_to_ru, ru_to_en, word_build).
        """
        sub_blocks = ["en_to_ru", "ru_to_en", "word_build"]

        total_correct_all_lexical = 0
        total_questions_all_lexical = 0

        for sb_name in sub_blocks:
            correct, total = self.get_lexical_block_score(user_id, sb_name, lesson_id)
            total_correct_all_lexical += correct
            total_questions_all_lexical += total

        if total_questions_all_lexical == 0:
            return 0.0
        return (total_correct_all_lexical / total_questions_all_lexical) * 100

    def get_overall_lexico_grammar_score(self, user_id: int, lesson_id: str = CURRENT_LESSON_ID) -> float:
        """
        Рассчитывает общий средний балл по всем подблокам лексико-грамматического блока.
        """
        sub_blocks = ["verb", "mchoice", "negative", "question", "missing_word"]  # Все подблоки lexico_grammar

        total_correct_all_lexico_grammar = 0
        total_questions_all_lexico_grammar = 0

        for sb_name in sub_blocks:
            # Используем get_lexical_block_score, так как она универсальна для подсчета правильных/всего
            correct, total = self.get_lexical_block_score(user_id, sb_name, lesson_id)
            total_correct_all_lexico_grammar += correct
            total_questions_all_lexico_grammar += total

        if total_questions_all_lexico_grammar == 0:
            return 0.0
        return (total_correct_all_lexico_grammar / total_questions_all_lexico_grammar) * 100

    # --- Новые методы для блока аудирования ---
    def add_listening_attempt(self, user_id: int, sub_block_name: str, item_id: str, is_correct: bool,
                              lesson_id: str = CURRENT_LESSON_ID, score: float = None):
        """
        Добавляет или обновляет попытку для элемента в подблоке аудирования.
        Если item_id уже существует, обновляет его.
        """
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)
        block_key = f"listening_{sub_block_name}"

        if block_key not in lesson_stats["blocks"]:
            lesson_stats["blocks"][block_key] = {"completed": False, "average_score": None, "attempts": []}
        elif "attempts" not in lesson_stats["blocks"][block_key]:
            lesson_stats["blocks"][block_key]["attempts"] = []

        attempts = lesson_stats["blocks"][block_key]["attempts"]

        found = False
        for attempt in attempts:
            if attempt["item_id"] == item_id:
                attempt["is_correct"] = is_correct
                if score is not None:
                    attempt["score"] = score # Для произношения фраз
                attempt["timestamp"] = datetime.now().isoformat()
                found = True
                break
        if not found:
            new_attempt = {
                "item_id": item_id,
                "is_correct": is_correct,
                "timestamp": datetime.now().isoformat()
            }
            if score is not None:
                new_attempt["score"] = score
            attempts.append(new_attempt)
        self._save_data()

    def get_listening_block_score(self, user_id: int, sub_block_name: str,
                                  lesson_id: str = CURRENT_LESSON_ID) -> Tuple[int, int]:
        """
        Возвращает (количество_правильных_уникальных_элементов, общее_количество_уникальных_элементов)
        для заданного подблока аудирования.
        Учитывается только последний результат для каждого item_id.
        """
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)
        block_key = f"listening_{sub_block_name}"

        listening_data = lesson_stats["blocks"].get(block_key, {})
        attempts = listening_data.get("attempts", [])

        unique_correct_items = set()
        unique_total_items = set()

        latest_results = {} # Словарь для хранения последних результатов по item_id
        for attempt in attempts:
            latest_results[attempt["item_id"]] = attempt["is_correct"]

        for item_id, is_correct in latest_results.items():
            unique_total_items.add(item_id)
            if is_correct:
                unique_correct_items.add(item_id)

        return len(unique_correct_items), len(unique_total_items)

    def get_listening_phrases_score(self, user_id: int, lesson_id: str = CURRENT_LESSON_ID) -> Tuple[int, int]:
        """
        Возвращает (количество_правильных_уникальных_фраз, общее_количество_уникальных_фраз)
        для подблока listening_phrases, используя поле 'score'.
        """
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)
        block_key = "listening_phrases"

        listening_data = lesson_stats["blocks"].get(block_key, {})
        attempts = listening_data.get("attempts", [])

        unique_phrases_latest_score = {} # {item_id: score}

        for attempt in attempts:
            if "score" in attempt: # Убедимся, что это попытка с произношением
                unique_phrases_latest_score[attempt["item_id"]] = attempt["score"]

        correct_count = 0
        total_count = len(unique_phrases_latest_score)

        for score in unique_phrases_latest_score.values():
            if score >= 68.0: # Порог успешности произношения
                correct_count += 1

        return correct_count, total_count

    def get_overall_listening_score(self, user_id: int, lesson_id: str = CURRENT_LESSON_ID) -> float:
        """
        Рассчитывает общий средний балл по всем подблокам аудирования.
        """
        sub_blocks = ["true_false", "choice"] # Для этих блоков используем is_correct

        total_correct_all_listening = 0
        total_questions_all_listening = 0

        for sb_name in sub_blocks:
            correct, total = self.get_listening_block_score(user_id, sb_name, lesson_id)
            total_correct_all_listening += correct
            total_questions_all_listening += total

        # Отдельно обрабатываем listening_phrases, так как у него score, а не is_correct
        phrases_correct, phrases_total = self.get_listening_phrases_score(user_id, lesson_id)
        total_correct_all_listening += phrases_correct
        total_questions_all_listening += phrases_total


        if total_questions_all_listening == 0:
            return 0.0
        return (total_correct_all_listening / total_questions_all_listening) * 100

    # --- Новые методы для блока письменной речи ---
    def add_writing_attempt(self, user_id: int, sub_block_name: str, item_id: str, is_correct: bool,
                            lesson_id: str = CURRENT_LESSON_ID):
        """
        Добавляет или обновляет попытку для элемента в подблоке письменной речи.
        """
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)
        block_key = f"writing_{sub_block_name}"

        if block_key not in lesson_stats["blocks"]:
            lesson_stats["blocks"][block_key] = {"completed": False, "average_score": None, "attempts": []}
        elif "attempts" not in lesson_stats["blocks"][block_key]:
            lesson_stats["blocks"][block_key]["attempts"] = []

        attempts = lesson_stats["blocks"][block_key]["attempts"]

        found = False
        for attempt in attempts:
            if attempt["item_id"] == item_id:
                attempt["is_correct"] = is_correct
                attempt["timestamp"] = datetime.now().isoformat()
                found = True
                break
        if not found:
            new_attempt = {
                "item_id": item_id,
                "is_correct": is_correct,
                "timestamp": datetime.now().isoformat()
            }
            attempts.append(new_attempt)
        self._save_data()

    def get_writing_block_score(self, user_id: int, sub_block_name: str,
                                lesson_id: str = CURRENT_LESSON_ID) -> Tuple[int, int]:
        """
        Возвращает (количество_правильных_уникальных_элементов, общее_количество_уникальных_элементов)
        для заданного подблока письменной речи.
        """
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)
        block_key = f"writing_{sub_block_name}"

        writing_data = lesson_stats["blocks"].get(block_key, {})
        attempts = writing_data.get("attempts", [])

        unique_correct_items = set()
        unique_total_items = set()

        latest_results = {}
        for attempt in attempts:
            latest_results[attempt["item_id"]] = attempt["is_correct"]

        for item_id, is_correct in latest_results.items():
            unique_total_items.add(item_id)
            if is_correct:
                unique_correct_items.add(item_id)

        return len(unique_correct_items), len(unique_total_items)

    def get_overall_writing_score(self, user_id: int, lesson_id: str = CURRENT_LESSON_ID) -> float:
        """
        Рассчитывает общий средний балл по всем подблокам письменной речи.
        """
        sub_blocks = ["sentences", "translation"]

        total_correct_all_writing = 0
        total_questions_all_writing = 0

        for sb_name in sub_blocks:
            correct, total = self.get_writing_block_score(user_id, sb_name, lesson_id)
            total_correct_all_writing += correct
            total_questions_all_writing += total

        if total_questions_all_writing == 0:
            return 0.0
        return (total_correct_all_writing / total_questions_all_writing) * 100

    # --- Новые методы для блока говорения ---
    def add_speaking_attempt(self, user_id: int, sub_block_name: str, item_id: str, is_correct: bool,
                             lesson_id: str = CURRENT_LESSON_ID):
        """
        Добавляет или обновляет попытку для элемента в подблоке говорения.
        """
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)
        block_key = f"speaking_{sub_block_name}"

        if block_key not in lesson_stats["blocks"]:
            lesson_stats["blocks"][block_key] = {"completed": False, "average_score": None, "attempts": []}
        elif "attempts" not in lesson_stats["blocks"][block_key]:
            lesson_stats["blocks"][block_key]["attempts"] = []

        attempts = lesson_stats["blocks"][block_key]["attempts"]

        found = False
        for attempt in attempts:
            if attempt["item_id"] == item_id:
                attempt["is_correct"] = is_correct
                attempt["timestamp"] = datetime.now().isoformat()
                found = True
                break
        if not found:
            new_attempt = {
                "item_id": item_id,
                "is_correct": is_correct,
                "timestamp": datetime.now().isoformat()
            }
            attempts.append(new_attempt)
        self._save_data()

    def get_speaking_block_score(self, user_id: int, sub_block_name: str,
                                 lesson_id: str = CURRENT_LESSON_ID) -> Tuple[int, int]:
        """
        Возвращает (количество_правильных_уникальных_элементов, общее_количество_уникальных_элементов)
        для заданного подблока говорения.
        """
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)
        block_key = f"speaking_{sub_block_name}"

        speaking_data = lesson_stats["blocks"].get(block_key, {})
        attempts = speaking_data.get("attempts", [])

        unique_correct_items = set()
        unique_total_items = set()

        latest_results = {}
        for attempt in attempts:
            latest_results[attempt["item_id"]] = attempt["is_correct"]

        for item_id, is_correct in latest_results.items():
            unique_total_items.add(item_id)
            if is_correct:
                unique_correct_items.add(item_id)

        return len(unique_correct_items), len(unique_total_items)

    def get_overall_speaking_score(self, user_id: int, lesson_id: str = CURRENT_LESSON_ID) -> float:
        """
        Рассчитывает общий средний балл по всем подблокам говорения.
        """
        sub_blocks = ["topics"]

        total_correct_all_speaking = 0
        total_questions_all_speaking = 0

        for sb_name in sub_blocks:
            correct, total = self.get_speaking_block_score(user_id, sb_name, lesson_id)
            total_correct_all_speaking += correct
            total_questions_all_speaking += total

        if total_questions_all_speaking == 0:
            return 0.0
        return (total_correct_all_speaking / total_questions_all_speaking) * 100

    def _check_and_mark_lesson_completed(self, user_id: int, lesson_id: str):
        """
        Проверяет, завершены ли все требуемые основные блоки в уроке,
        и отмечает урок как завершенный, если это так.
        """
        print(f"DEBUG: Вызвана _check_and_mark_lesson_completed для пользователя {user_id}, урок {lesson_id}.")
        try:
            lesson_stats = self.get_lesson_stats(user_id, lesson_id)
            print(f"DEBUG: Статус урока '{lesson_id}' для пользователя {user_id}: {lesson_stats['status']}.")

            # Определите все требуемые ОСНОВНЫЕ блоки для полного завершения урока
            required_blocks = [
                "terms",
                "pronunciation",
                "lexical",
                "grammar",
                "lexico_grammar",
                "listening",
                "writing", # Добавляем writing как обязательный
                "speaking" # Добавляем speaking как обязательный
            ]

            if lesson_stats["status"] == "completed":
                print(f"DEBUG: Урок {lesson_id} уже завершен для пользователя {user_id}. Возврат.")
                return

            all_required_blocks_completed = True
            for block_name in required_blocks:
                is_completed = self.is_block_completed(user_id, block_name, lesson_id)
                print(f"DEBUG: Проверка блока '{block_name}': Завершен = {is_completed}.")
                if not is_completed:
                    all_required_blocks_completed = False
                    print(f"DEBUG: Блок '{block_name}' не завершен для пользователя {user_id}.")


            if all_required_blocks_completed:
                print(f"DEBUG: Все необходимые блоки завершены для пользователя {user_id}. Отмечаем урок как завершенный.")
                self.mark_lesson_completed(user_id, lesson_id)
            else:
                print(f"DEBUG: Не все необходимые блоки завершены для пользователя {user_id}. Урок не отмечен как завершенный.")
        except Exception as e:
            print(f"ERROR: Ошибка в _check_and_mark_lesson_completed для пользователя {user_id}: {e}")
            print(traceback.format_exc())


    def init_lesson_block_data(self, user_id: int, lesson_id: str, block_name: str, sub_block_name: str = None):
        """Инициализирует данные для подблока внутри основного блока."""
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)
        if block_name not in lesson_stats["blocks"]:
            lesson_stats["blocks"][block_name] = {"completed": False, "average_score": None}

        if sub_block_name:
            full_sub_block_name = f"{block_name}_{sub_block_name}"
            if full_sub_block_name not in lesson_stats["blocks"]:
                lesson_stats["blocks"][full_sub_block_name] = {"completed": False, "average_score": None,
                                                               "attempts": []}
        self._save_data()

    def update_block_score(self, user_id: int, lesson_id: str, block_name: str, sub_block_name: str, score: int,
                           total: int):
        """Обновляет счет для конкретного подблока."""
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)
        full_sub_block_name = f"{block_name}_{sub_block_name}"

        if full_sub_block_name not in lesson_stats["blocks"]:
            self.init_lesson_block_data(user_id, lesson_id, block_name, sub_block_name)

        # Сохраняем счет как средний процент
        average_score = (score / total) * 100 if total > 0 else 0.0
        lesson_stats["blocks"][full_sub_block_name]["average_score"] = average_score

        # Для упражнений с подсчетом правильных/всего
        lesson_stats["blocks"][full_sub_block_name]["correct_count"] = score
        lesson_stats["blocks"][full_sub_block_name]["total_count"] = total

        self._save_data()

    def mark_block_completed(self, user_id: int, lesson_id: str, block_name: str, sub_block_name: str = None,
                             completed: bool = True):
        """Отмечает блок или подблок как завершенный."""
        lesson_stats = self.get_lesson_stats(user_id, lesson_id)

        if sub_block_name:
            full_sub_block_name = f"{block_name}_{sub_block_name}"
            if full_sub_block_name not in lesson_stats["blocks"]:
                self.init_lesson_block_data(user_id, lesson_id, block_name, sub_block_name)
            lesson_stats["blocks"][full_sub_block_name]["completed"] = completed
        else:
            if block_name not in lesson_stats["blocks"]:
                lesson_stats["blocks"][block_name] = {"completed": False, "average_score": None}
            lesson_stats["blocks"][block_name]["completed"] = completed
        self._save_data()

