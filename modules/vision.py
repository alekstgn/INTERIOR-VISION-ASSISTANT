"""
Модуль анализа изображения комнаты с помощью GPT-4 Vision
"""
import json
from pathlib import Path
from core.models import RoomAnalysis
from utils.api_handler import call_gpt4_vision
from utils.logger import setup_logger
from config import PROMPTS_DIR

logger = setup_logger(__name__)


def load_prompt(prompt_name: str) -> str:
    """Загружает промпт из файла"""
    prompt_path = PROMPTS_DIR / prompt_name
    if prompt_path.exists():
        return prompt_path.read_text(encoding="utf-8")
    else:
        logger.warning(f"Промпт {prompt_name} не найден, используем дефолтный")
        return get_default_prompt(prompt_name)


def get_default_prompt(prompt_name: str) -> str:
    """Возвращает дефолтный промпт если файл не найден"""
    if "vision" in prompt_name.lower():
        return """Ты — опытный дизайнер интерьера со 10-летним опытом. 
Анализируешь фотографию комнаты и даешь объективную оценку её характеристик.

ЗАДАЧА: Проанализировать загруженное фото комнаты и описать:

1. **Размер и форма**: примерные размеры (маленькая/средняя/большая), форма (прямоугольная/квадратная/сложная)
2. **Освещение**: естественное (окна, их размер), искусственное (люстра, бра)
3. **Имеющиеся элементы**: мебель, стены (цвет, материал), полы, дверные проёмы
4. **Существующие проблемы**: низкие потолки, тёмные углы, неудачная планировка, старая отделка
5. **Потенциал комнаты**: что можно сохранить, что нужно переделать

ФОРМАТ ОТВЕТА (JSON):
{
  "room_analysis": {
    "dimensions": "описание размеров",
    "lighting": "описание освещения",
    "existing_elements": ["элемент1", "элемент2"],
    "problems": ["проблема1", "проблема2"],
    "potential": "описание потенциала"
  }
}

Будь конкретен, ссылайся на видимые детали фотографии."""
    return ""


def analyze_room_image(image_base64: str) -> RoomAnalysis:
    """
    Анализирует изображение комнаты
    
    Args:
        image_base64: Base64 строка изображения
    
    Returns:
        RoomAnalysis объект с результатами анализа
    """
    logger.info("Анализ изображения комнаты...")
    
    # Загружаем промпт
    prompt = load_prompt("vision_analysis.txt")
    
    # Вызываем GPT-4 Vision
    response = call_gpt4_vision(image_base64, prompt, max_tokens=1500)
    
    # Парсим JSON ответ
    try:
        # Извлекаем JSON из ответа (может быть обернут в markdown)
        if "```json" in response:
            json_start = response.find("```json") + 7
            json_end = response.find("```", json_start)
            json_str = response[json_start:json_end].strip()
        elif "```" in response:
            json_start = response.find("```") + 3
            json_end = response.find("```", json_start)
            json_str = response[json_start:json_end].strip()
        else:
            json_str = response.strip()
        
        data = json.loads(json_str)
        room_data = data.get("room_analysis", data)
        
        return RoomAnalysis(**room_data)
    except json.JSONDecodeError as e:
        logger.error(f"Ошибка парсинга JSON: {e}")
        logger.error(f"Ответ модели: {response}")
        # Возвращаем дефолтный анализ
        return RoomAnalysis(
            dimensions="Не удалось определить",
            lighting="Не удалось определить",
            existing_elements=[],
            problems=[],
            potential="Требуется дополнительный анализ"
        )

