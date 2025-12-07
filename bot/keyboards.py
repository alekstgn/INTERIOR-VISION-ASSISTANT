"""
Клавиатуры для Telegram бота
"""
from telegram import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove


def get_main_keyboard():
    """Создает главную клавиатуру меню"""
    keyboard = [
        [KeyboardButton("📸 Начать новый дизайн")],
        [KeyboardButton("📚 История диалогов"), KeyboardButton("📊 Статистика")],
        [KeyboardButton("ℹ️ Помощь")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)


def get_help_keyboard():
    """Создает клавиатуру для помощи"""
    keyboard = [
        [KeyboardButton("📸 Начать новый дизайн")],
        [KeyboardButton("🔙 Главное меню")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)

