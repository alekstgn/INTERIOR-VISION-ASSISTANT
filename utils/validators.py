"""
Валидация входных данных
"""
from pathlib import Path
from config import SUPPORTED_IMAGE_FORMATS, SUPPORTED_AUDIO_FORMATS, MAX_IMAGE_SIZE_MB


def validate_image_file(file_path: Path) -> bool:
    """
    Проверяет, является ли файл валидным изображением
    
    Args:
        file_path: Путь к файлу
    
    Returns:
        True если файл валиден
    """
    if not file_path.exists():
        return False
    
    # Проверка расширения
    if file_path.suffix.lower() not in SUPPORTED_IMAGE_FORMATS:
        return False
    
    # Проверка размера
    size_mb = file_path.stat().st_size / (1024 * 1024)
    if size_mb > MAX_IMAGE_SIZE_MB:
        return False
    
    return True


def validate_audio_file(file_path: Path) -> bool:
    """
    Проверяет, является ли файл валидным аудио
    
    Args:
        file_path: Путь к файлу
    
    Returns:
        True если файл валиден
    """
    if not file_path.exists():
        return False
    
    # Проверка расширения
    if file_path.suffix.lower() not in SUPPORTED_AUDIO_FORMATS:
        return False
    
    return True

