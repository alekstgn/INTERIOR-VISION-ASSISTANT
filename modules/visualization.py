"""
Модуль генерации визуализации комнаты с помощью DALL-E 3
"""
from core.models import DesignBrief, RoomAnalysis, ShoppingList
from utils.api_handler import call_llm, generate_image
from utils.logger import setup_logger
from config import PROMPTS_DIR, DALLE_SIZE, DALLE_QUALITY

logger = setup_logger(__name__)


def load_prompt(prompt_name: str) -> str:
    """Загружает промпт из файла"""
    prompt_path = PROMPTS_DIR / prompt_name
    if prompt_path.exists():
        return prompt_path.read_text(encoding="utf-8")
    else:
        logger.warning(f"Промпт {prompt_name} не найден, используем дефолтный")
        return get_default_prompt()


def get_default_prompt() -> str:
    """Возвращает дефолтный промпт"""
    return """Ты — опытный art director, создаешь детальный промпт для генерации изображения комнаты в определённом стиле.

ВХОДНЫЕ ДАННЫЕ:
- Дизайн-бриф: [БРИФ]
- Анализ комнаты: [АНАЛИЗ]
- Список покупок: [СПИСОК]

КРИТИЧЕСКИ ВАЖНО: Визуализация должна ТОЧНО соответствовать списку покупок. На изображении должны быть ТОЛЬКО те предметы, которые указаны в списке покупок.

ЗАДАЧА: Создать детальный, визуально описательный промпт на английском для DALL-E 3, который генерирует визуализацию комнаты, ТОЧНО соответствующую списку покупок.

ВЫВЕДИ ТОЛЬКО ГОТОВЫЙ ПРОМПТ (на английском) без объяснений."""


def generate_room_visualization(
    design_brief: DesignBrief, 
    room_analysis: RoomAnalysis,
    shopping_list: ShoppingList
) -> str:
    """
    Генерирует визуализацию комнаты на основе списка покупок
    
    Args:
        design_brief: Дизайн-бриф
        room_analysis: Анализ комнаты
        shopping_list: Список покупок (чтобы визуализация точно соответствовала)
    
    Returns:
        URL сгенерированного изображения
    """
    logger.info("Генерация промпта для DALL-E на основе списка покупок...")
    
    # Загружаем промпт для создания описания
    prompt_template = load_prompt("dalle_generation.txt")
    
    # Формируем промпт с данными
    import json
    brief_json = json.dumps(design_brief.dict(), ensure_ascii=False, indent=2)
    analysis_json = json.dumps(room_analysis.dict(), ensure_ascii=False, indent=2)
    shopping_json = json.dumps(shopping_list.dict(), ensure_ascii=False, indent=2)
    
    prompt = prompt_template.replace("[БРИФ]", brief_json)
    prompt = prompt.replace("[АНАЛИЗ]", analysis_json)
    prompt = prompt.replace("[СПИСОК]", shopping_json)
    
    # Генерируем промпт для DALL-E
    dalle_prompt = call_llm(prompt, max_tokens=500)
    
    # Очищаем промпт от возможных markdown обёрток
    dalle_prompt = dalle_prompt.strip()
    if dalle_prompt.startswith('"') and dalle_prompt.endswith('"'):
        dalle_prompt = dalle_prompt[1:-1]
    if dalle_prompt.startswith("'") and dalle_prompt.endswith("'"):
        dalle_prompt = dalle_prompt[1:-1]
    
    logger.info(f"Промпт для DALL-E: {dalle_prompt[:100]}...")
    
    # Генерируем изображение
    logger.info("Генерация изображения с помощью DALL-E 3...")
    image_url = generate_image(dalle_prompt, size=DALLE_SIZE, quality=DALLE_QUALITY)
    
    logger.info(f"Изображение сгенерировано: {image_url}")
    
    return image_url

