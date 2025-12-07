"""
Telegram бот для INTERIOR VISION ASSISTANT
"""
import asyncio
import json
from pathlib import Path
from typing import Dict
from telegram import Update, ReplyKeyboardRemove
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler
)
from telegram.constants import ParseMode

from core.pipeline import InteriorDesignPipeline
from utils.logger import setup_logger
from utils.database import db
from bot.commands import history_command, stats_command, help_command, handle_menu_button
from bot.keyboards import get_main_keyboard
from config import TELEGRAM_BOT_TOKEN, OUTPUT_DIR

logger = setup_logger(__name__)

# Состояния для ConversationHandler
WAITING_FOR_IMAGE, WAITING_FOR_AUDIO = range(2)

# Хранилище временных данных пользователей
user_data: Dict[int, Dict] = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обработчик команды /start"""
    user = update.effective_user
    user_id = user.id
    user_data[user_id] = {}
    
    # Сохраняем/обновляем информацию о пользователе
    db.add_or_update_user(
        user_id=user_id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name
    )
    
    # Получаем статистику пользователя
    stats = db.get_user_stats(user_id)
    
    welcome_message = """
🎨 <b>INTERIOR VISION ASSISTANT</b>

Я помогу вам создать дизайн-концепцию интерьера!

<b>Как это работает:</b>
1. Отправьте мне 📸 <b>фотографию комнаты</b>
2. Затем отправьте 🎙️ <b>голосовое сообщение</b> с описанием ваших пожеланий

<b>Пример голосового сообщения:</b>
"Спальня в скандинавском стиле, минимализм, светлая, есть красная стена которую хочу сохранить, бюджет 100 тысяч рублей"

Отправьте фотографию комнаты, чтобы начать!
"""
    
    # Добавляем статистику, если есть история
    if stats['total_conversations'] > 0:
        welcome_message += f"\n\n📊 У вас уже {stats['total_conversations']} диалогов. Я помню последние 12!"
    
    await update.message.reply_text(
        welcome_message,
        parse_mode=ParseMode.HTML
    )
    
    return WAITING_FOR_IMAGE


async def handle_image(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обработчик изображения"""
    user_id = update.effective_user.id
    
    if user_id not in user_data:
        user_data[user_id] = {}
    
    # Получаем файл изображения
    photo = update.message.photo[-1]  # Берем самое большое разрешение
    file = await context.bot.get_file(photo.file_id)
    
    # Сохраняем изображение
    image_path = OUTPUT_DIR / f"temp_{user_id}_image.jpg"
    await file.download_to_drive(image_path)
    
    user_data[user_id]["image_path"] = image_path
    
    await update.message.reply_text(
        "✅ Фотография получена!\n\n"
        "Теперь отправьте 🎙️ <b>голосовое сообщение</b> с описанием ваших пожеланий к дизайну.",
        parse_mode=ParseMode.HTML,
        reply_markup=ReplyKeyboardRemove()
    )
    
    return WAITING_FOR_AUDIO


async def handle_audio(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обработчик аудио/голосового сообщения"""
    user_id = update.effective_user.id
    
    if user_id not in user_data or "image_path" not in user_data[user_id]:
        await update.message.reply_text(
            "❌ Сначала отправьте фотографию комнаты!"
        )
        return WAITING_FOR_IMAGE
    
    # Получаем файл аудио
    if update.message.voice:
        file = await context.bot.get_file(update.message.voice.file_id)
        audio_path = OUTPUT_DIR / f"temp_{user_id}_audio.ogg"
    elif update.message.audio:
        file = await context.bot.get_file(update.message.audio.file_id)
        audio_path = OUTPUT_DIR / f"temp_{user_id}_audio.mp3"
    else:
        await update.message.reply_text(
            "❌ Пожалуйста, отправьте голосовое сообщение или аудио файл."
        )
        return WAITING_FOR_AUDIO
    
    await file.download_to_drive(audio_path)
    user_data[user_id]["audio_path"] = audio_path
    
    # Отправляем сообщение о начале обработки
    processing_msg = await update.message.reply_text(
        "⏳ Обрабатываю ваш запрос...\n"
        "Это может занять несколько минут."
    )
    
    try:
        # Создаем пайплайн
        output_dir = OUTPUT_DIR / f"user_{user_id}"
        pipeline = InteriorDesignPipeline(output_dir=str(output_dir))
        
        # Обрабатываем запрос
        result = pipeline.process(
            user_data[user_id]["image_path"],
            audio_path,
            save_intermediate=False
        )
        
        # Сохраняем диалог в базу данных
        conversation_id = db.save_conversation(
            user_id=user_id,
            image_path=str(user_data[user_id]["image_path"]),
            audio_path=str(audio_path),
            voice_transcription=result.get("voice_transcription"),  # Если есть в результате
            room_analysis=result.get("room_analysis"),
            design_brief=result.get("design_brief"),
            visualization_path=result.get("visualization_path"),
            description=Path(result.get("description_path", "")).read_text(encoding="utf-8") if result.get("description_path") and Path(result["description_path"]).exists() else None,
            shopping_list=result.get("shopping_list"),
            color_palette=result.get("color_palette"),
            result_json=result
        )
        
        logger.info(f"Диалог {conversation_id} сохранен для пользователя {user_id}")
        
        # Отправляем результаты
        await send_results(update, context, result, processing_msg)
        
        # Очищаем временные файлы
        cleanup_user_data(user_id)
        
        return ConversationHandler.END
        
    except Exception as e:
        logger.error(f"Ошибка при обработке: {e}", exc_info=True)
        await processing_msg.edit_text(
            f"❌ Произошла ошибка при обработке:\n{str(e)}\n\n"
            "Попробуйте еще раз, отправив фотографию."
        )
        cleanup_user_data(user_id)
        return ConversationHandler.END


async def send_results(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    result: Dict,
    processing_msg
):
    """Отправляет результаты пользователю"""
    # Отправляем визуализацию
    if result.get("visualization_path") and Path(result["visualization_path"]).exists():
        with open(result["visualization_path"], "rb") as img:
            await context.bot.send_photo(
                chat_id=update.effective_chat.id,
                photo=img,
                caption="🖼️ <b>Визуализация дизайна</b>",
                parse_mode=ParseMode.HTML
            )
    
    # Отправляем описание
    if result.get("description_path") and Path(result["description_path"]).exists():
        description = Path(result["description_path"]).read_text(encoding="utf-8")
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=f"📝 <b>Описание дизайна:</b>\n\n{description}",
            parse_mode=ParseMode.HTML
        )
    
    # Отправляем список покупок
    if result.get("shopping_list_path") and Path(result["shopping_list_path"]).exists():
        shopping_data = json.loads(
            Path(result["shopping_list_path"]).read_text(encoding="utf-8")
        )
        
        shopping_text = "🛒 <b>Список покупок:</b>\n\n"
        for item in shopping_data.get("shopping_list", [])[:10]:  # Первые 10 элементов
            shopping_text += f"• <b>{item['item']}</b>\n"
            shopping_text += f"  {item['description']}\n"
            shopping_text += f"  💰 {item['price_range']}\n"
            shopping_text += f"  🏪 {item['store']}\n"
            
            # Добавляем ссылку, если она есть
            link = item.get('link', '')
            if link:
                # Проверяем, что ссылка полная
                if not link.startswith('http'):
                    link = f"https://{link}"
                # URL-кодируем ссылку для корректной работы в Telegram
                import urllib.parse
                # Разбиваем ссылку на части для правильного кодирования
                parsed = urllib.parse.urlparse(link)
                # Кодируем только query параметры
                if parsed.query:
                    encoded_query = urllib.parse.quote(parsed.query, safe='=&')
                    link = f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{encoded_query}"
                shopping_text += f"  🔗 <a href=\"{link}\">Найти в {item['store']}</a>\n"
            shopping_text += "\n"
        
        if shopping_data.get("total_budget"):
            shopping_text += f"💰 <b>Общий бюджет:</b> {shopping_data['total_budget']}\n"
        
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=shopping_text,
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=False
        )
    
    # Отправляем цветовую палитру
    if result.get("color_palette"):
        palette = result["color_palette"]
        palette_text = "🎨 <b>Цветовая палитра:</b>\n\n"
        palette_text += f"Основной цвет: {palette.get('primary', 'N/A')}\n"
        palette_text += f"Акцентные цвета: {palette.get('accents', 'N/A')}\n"
        palette_text += f"Вдохновение: {palette.get('inspiration', 'N/A')}"
        
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=palette_text,
            parse_mode=ParseMode.HTML
        )
    
    await processing_msg.edit_text(
        "✅ Обработка завершена!\n\n"
        "💡 Хотите уточнить что-то или создать новый дизайн?\n"
        "Используйте кнопки меню или отправьте новое фото!"
    )
    
    # Возвращаем клавиатуру меню
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="Выберите действие:",
        reply_markup=get_main_keyboard()
    )


def cleanup_user_data(user_id: int):
    """Очищает временные данные пользователя"""
    if user_id in user_data:
        # Удаляем временные файлы
        for key in ["image_path", "audio_path"]:
            if key in user_data[user_id]:
                path = user_data[user_id][key]
                if isinstance(path, Path) and path.exists():
                    try:
                        path.unlink()
                    except Exception as e:
                        logger.warning(f"Не удалось удалить файл {path}: {e}")
        
        # Удаляем данные пользователя
        del user_data[user_id]


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обработчик команды /cancel"""
    user_id = update.effective_user.id
    cleanup_user_data(user_id)
    
    await update.message.reply_text(
        "❌ Операция отменена. Используйте /start для начала новой работы."
    )
    
    return ConversationHandler.END


async def handle_photo_outside_conversation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик фото вне активного диалога - автоматически начинает новый диалог"""
    user = update.effective_user
    user_id = user.id
    
    # Сохраняем/обновляем информацию о пользователе
    db.add_or_update_user(
        user_id=user_id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name
    )
    
    # Если пользователь не в активном диалоге, начинаем новый
    if user_id not in user_data:
        user_data[user_id] = {}
    
    # Обрабатываем фото как начало нового диалога
    await update.message.reply_text(
        "📸 Фото получено! Начинаю новый диалог.\n\n"
        "Теперь отправьте 🎙️ голосовое сообщение с описанием ваших пожеланий.",
        reply_markup=ReplyKeyboardRemove()
    )
    
    return await handle_image(update, context)


async def handle_audio_outside_conversation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик аудио вне активного диалога - напоминает отправить фото"""
    await update.message.reply_text(
        "📸 Сначала отправьте фотографию комнаты, чтобы начать работу.\n"
        "Или используйте /start для начала нового диалога."
    )


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик ошибок"""
    logger.error(f"Ошибка при обработке обновления: {context.error}")
    
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "❌ Произошла ошибка. Попробуйте еще раз или используйте /start."
        )


def run_bot():
    """Запуск Telegram бота"""
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN не установлен в .env файле!")
        return
    
    # Создаем приложение
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Создаем ConversationHandler
    conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
            MessageHandler(filters.PHOTO, handle_photo_outside_conversation)  # Фото как точка входа
        ],
        states={
            WAITING_FOR_IMAGE: [
                MessageHandler(filters.PHOTO, handle_image),
                CommandHandler("cancel", cancel)
            ],
            WAITING_FOR_AUDIO: [
                MessageHandler(filters.VOICE | filters.AUDIO, handle_audio),
                CommandHandler("cancel", cancel)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    
    # Добавляем обработчики (сначала команды, потом ConversationHandler)
    application.add_handler(CommandHandler("history", history_command))
    application.add_handler(CommandHandler("stats", stats_command))
    application.add_handler(CommandHandler("help", help_command))
    
    # Обработчик кнопок меню (должен быть перед ConversationHandler)
    application.add_handler(MessageHandler(filters.TEXT & filters.Regex("^(📸 Начать новый дизайн|📚 История диалогов|📊 Статистика|ℹ️ Помощь|🔙 Главное меню)$"), handle_menu_button))
    
    application.add_handler(conv_handler)
    
    # Обработчик для аудио вне активного диалога
    application.add_handler(MessageHandler(filters.VOICE | filters.AUDIO, handle_audio_outside_conversation))
    
    application.add_error_handler(error_handler)
    
    # Запускаем бота
    logger.info("🤖 Telegram бот запущен...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

