"""
Дополнительные команды для Telegram бота
"""
from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ParseMode
from utils.database import db
from utils.logger import setup_logger
from bot.keyboards import get_main_keyboard

logger = setup_logger(__name__)


async def history_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /history - показывает историю диалогов пользователя"""
    user_id = update.effective_user.id
    
    conversations = db.get_user_conversations(user_id, limit=12)
    
    if not conversations:
        await update.message.reply_text(
            "📝 У вас пока нет сохраненных диалогов.\n"
            "Начните работу, нажав '📸 Начать новый дизайн'",
            reply_markup=get_main_keyboard()
        )
        return
    
    message = f"📚 <b>История диалогов</b> (последние {len(conversations)}):\n\n"
    
    for i, conv in enumerate(conversations, 1):
        date = conv['created_at'][:10] if conv.get('created_at') else "N/A"
        style = "N/A"
        if conv.get('design_brief') and isinstance(conv['design_brief'], dict):
            style = conv['design_brief'].get('style', 'N/A')
        elif conv.get('design_brief'):
            # Если это строка JSON
            import json
            try:
                brief = json.loads(conv['design_brief']) if isinstance(conv['design_brief'], str) else conv['design_brief']
                style = brief.get('style', 'N/A') if isinstance(brief, dict) else 'N/A'
            except:
                pass
        
        message += f"{i}. {date} - <b>{style}</b>\n"
    
    message += "\n💡 Используйте кнопку '📸 Начать новый дизайн' для создания нового дизайна"
    
    await update.message.reply_text(
        message,
        parse_mode=ParseMode.HTML,
        reply_markup=get_main_keyboard()
    )


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /stats - показывает статистику пользователя"""
    user_id = update.effective_user.id
    
    stats = db.get_user_stats(user_id)
    
    if stats['total_conversations'] == 0:
        await update.message.reply_text(
            "📊 У вас пока нет статистики.\n"
            "Начните работу, нажав '📸 Начать новый дизайн'",
            reply_markup=get_main_keyboard()
        )
        return
    
    message = f"📊 <b>Ваша статистика:</b>\n\n"
    message += f"Всего диалогов: <b>{stats['total_conversations']}</b>\n"
    
    if stats.get('first_conversation'):
        message += f"Первый диалог: {stats['first_conversation'][:10]}\n"
    if stats.get('last_conversation'):
        message += f"Последний диалог: {stats['last_conversation'][:10]}\n"
    
    message += "\n💡 Я помню ваши последние 12 диалогов!"
    
    await update.message.reply_text(
        message,
        parse_mode=ParseMode.HTML,
        reply_markup=get_main_keyboard()
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда помощи"""
    help_text = """
ℹ️ <b>Помощь</b>

<b>Как использовать бота:</b>

1️⃣ <b>Начать новый дизайн:</b>
   • Нажмите "📸 Начать новый дизайн" или отправьте фото комнаты
   • Отправьте голосовое сообщение с описанием ваших пожеланий
   • Получите готовую дизайн-концепцию!

<b>Пример голосового сообщения:</b>
"Спальня в скандинавском стиле, минимализм, светлая, есть красная стена которую хочу сохранить, бюджет 100 тысяч рублей"

<b>Что вы получите:</b>
🖼️ Визуализацию дизайна
📝 Текстовое описание
🛒 Список покупок с ссылками на Яндекс.Маркет, Ozon, Wildberries
🎨 Цветовую палитру

<b>Дополнительные функции:</b>
📚 История диалогов - просмотр последних 12 диалогов
📊 Статистика - ваша статистика использования

<b>Команды:</b>
/start - начать работу
/history - история диалогов
/stats - статистика
/cancel - отменить текущую операцию
"""
    
    await update.message.reply_text(
        help_text,
        parse_mode=ParseMode.HTML,
        reply_markup=get_main_keyboard()
    )


async def handle_menu_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик кнопок меню"""
    text = update.message.text
    
    if text == "📸 Начать новый дизайн":
        # Начинаем новый диалог
        from bot.bot import start, WAITING_FOR_IMAGE
        return await start(update, context)
    elif text == "📚 История диалогов":
        return await history_command(update, context)
    elif text == "📊 Статистика":
        return await stats_command(update, context)
    elif text == "ℹ️ Помощь":
        return await help_command(update, context)
    elif text == "🔙 Главное меню":
        await update.message.reply_text(
            "🏠 Главное меню",
            reply_markup=get_main_keyboard()
        )

