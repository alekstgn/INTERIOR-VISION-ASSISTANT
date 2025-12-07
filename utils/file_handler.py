"""
Работа с файлами
"""
import base64
from pathlib import Path
from PIL import Image
from utils.logger import setup_logger

logger = setup_logger(__name__)


def image_to_base64(image_path: Path) -> str:
    """
    Конвертирует изображение в base64 строку
    
    Args:
        image_path: Путь к изображению
    
    Returns:
        Base64 строка с префиксом data URL
    """
    try:
        with open(image_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
            
            # Определяем MIME тип
            suffix = image_path.suffix.lower()
            mime_types = {
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.webp': 'image/webp'
            }
            mime_type = mime_types.get(suffix, 'image/jpeg')
            
            return f"data:{mime_type};base64,{encoded_string}"
    except Exception as e:
        logger.error(f"Ошибка при конвертации изображения: {e}")
        raise


def get_image_info(image_path: Path) -> dict:
    """
    Получает информацию об изображении
    
    Args:
        image_path: Путь к изображению
    
    Returns:
        Словарь с информацией об изображении
    """
    try:
        with Image.open(image_path) as img:
            return {
                "width": img.width,
                "height": img.height,
                "format": img.format,
                "mode": img.mode
            }
    except Exception as e:
        logger.error(f"Ошибка при получении информации об изображении: {e}")
        raise


def read_audio_file(audio_path: Path) -> bytes:
    """
    Читает аудио файл как бинарные данные
    
    Args:
        audio_path: Путь к аудио файлу
    
    Returns:
        Бинарные данные файла
    """
    try:
        with open(audio_path, "rb") as audio_file:
            return audio_file.read()
    except Exception as e:
        logger.error(f"Ошибка при чтении аудио файла: {e}")
        raise

