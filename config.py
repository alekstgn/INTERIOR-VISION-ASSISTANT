"""
Конфигурация проекта INTERIOR VISION ASSISTANT
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# ProxyAPI Configuration
PROXY_API_KEY = os.getenv("PROXY_API_KEY", "")
PROXY_API_BASE_URL = os.getenv("PROXY_API_BASE_URL", "https://api.proxyapi.ru/openai/v1")

# LLM Модели
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "gpt-4.1")
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "whisper-1")
DALLE_MODEL = os.getenv("DALLE_MODEL", "dall-e-3")

# Telegram Bot
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")

# Настройки генерации изображений
DALLE_SIZE = "1024x1024"
DALLE_QUALITY = "standard"

# Пути к файлам
BASE_DIR = Path(__file__).parent
PROMPTS_DIR = BASE_DIR / "prompts"
EXAMPLES_DIR = BASE_DIR / "examples"
OUTPUT_DIR = BASE_DIR / "output"

# Создаем директории если их нет
OUTPUT_DIR.mkdir(exist_ok=True)

# Настройки логирования
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Настройки валидации
MAX_IMAGE_SIZE_MB = 20
SUPPORTED_IMAGE_FORMATS = [".jpg", ".jpeg", ".png", ".webp"]
SUPPORTED_AUDIO_FORMATS = [".mp3", ".wav", ".m4a", ".ogg", ".flac"]

