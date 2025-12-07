"""
Обработка API запросов через ProxyAPI
"""
import json
from typing import Optional, Dict, Any
from openai import OpenAI
from config import (
    PROXY_API_BASE_URL,
    PROXY_API_KEY,
    DEFAULT_MODEL,
    WHISPER_MODEL,
    DALLE_MODEL
)
from utils.logger import setup_logger

logger = setup_logger(__name__)

# Инициализация клиента ProxyAPI
openai_client = OpenAI(
    api_key=PROXY_API_KEY,
    base_url=PROXY_API_BASE_URL
)


def call_gpt4_vision(image_base64: str, prompt: str, max_tokens: int = 1000) -> str:
    """
    Вызывает модель для анализа изображения через ProxyAPI
    
    Args:
        image_base64: Base64 строка изображения
        prompt: Промпт для анализа
        max_tokens: Максимальное количество токенов
    
    Returns:
        Ответ модели
    """
    try:
        response = openai_client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": image_base64
                            }
                        }
                    ]
                }
            ],
            max_tokens=max_tokens
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Ошибка при вызове модели для анализа изображения: {e}")
        raise


def call_llm(prompt: str, system_prompt: Optional[str] = None, max_tokens: int = 2000) -> str:
    """
    Вызывает LLM модель через ProxyAPI для текстовой обработки
    
    Args:
        prompt: Промпт запроса
        system_prompt: Системный промпт (опционально)
        max_tokens: Максимальное количество токенов
    
    Returns:
        Ответ модели
    """
    try:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = openai_client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=messages,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Ошибка при вызове LLM модели: {e}")
        raise


def transcribe_audio(audio_data: bytes, filename: str = "audio.mp3") -> str:
    """
    Транскрибирует аудио с помощью Whisper
    
    Args:
        audio_data: Бинарные данные аудио
        filename: Имя файла (для определения формата)
    
    Returns:
        Транскрипция текста
    """
    try:
        # Создаем временный файл для API
        import tempfile
        import os
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(filename)[1]) as tmp_file:
            tmp_file.write(audio_data)
            tmp_file_path = tmp_file.name
        
        try:
            with open(tmp_file_path, "rb") as audio_file:
                transcript = openai_client.audio.transcriptions.create(
                    model=WHISPER_MODEL,
                    file=audio_file,
                    language="ru"
                )
            return transcript.text
        finally:
            os.unlink(tmp_file_path)
    except Exception as e:
        logger.error(f"Ошибка при транскрибировании аудио: {e}")
        raise


def generate_image(prompt: str, size: str = "1024x1024", quality: str = "standard") -> str:
    """
    Генерирует изображение с помощью DALL-E 3
    
    Args:
        prompt: Промпт для генерации
        size: Размер изображения
        quality: Качество изображения
    
    Returns:
        URL сгенерированного изображения
    """
    try:
        response = openai_client.images.generate(
            model=DALLE_MODEL,
            prompt=prompt,
            size=size,
            quality=quality,
            n=1
        )
        return response.data[0].url
    except Exception as e:
        logger.error(f"Ошибка при генерации изображения: {e}")
        raise


# Алиас для обратной совместимости
call_gpt4 = call_llm

