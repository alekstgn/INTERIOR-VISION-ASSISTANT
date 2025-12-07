"""
Модуль транскрибирования голоса с помощью Whisper
"""
from utils.api_handler import transcribe_audio
from utils.logger import setup_logger

logger = setup_logger(__name__)


def transcribe_voice(audio_data: bytes, filename: str = "audio.mp3") -> str:
    """
    Транскрибирует голосовое описание
    
    Args:
        audio_data: Бинарные данные аудио файла
        filename: Имя файла (для определения формата)
    
    Returns:
        Транскрибированный текст
    """
    logger.info(f"Транскрибирование аудио файла: {filename}")
    
    transcription = transcribe_audio(audio_data, filename)
    
    logger.info(f"Транскрипция завершена. Длина текста: {len(transcription)} символов")
    
    return transcription

