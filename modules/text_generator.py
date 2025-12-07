"""
Модуль генерации текстового описания дизайна
"""
import json
from core.models import DesignBrief, ShoppingList, RoomAnalysis
from utils.api_handler import call_llm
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
        return get_default_prompt()


def get_default_prompt() -> str:
    """Возвращает дефолтный промпт"""
    return """Ты — журналист интерьерных изданий, пишешь красивое, вдохновляющее описание готовой дизайн-концепции комнаты.

ВХОДНЫЕ ДАННЫЕ:
- Дизайн-бриф: [БРИФ]
- Список покупок: [СПИСОК]
- Анализ комнаты: [АНАЛИЗ]

ЗАДАЧА: Написать 3-5 абзацев описания дизайна, которое:
1. Объясняет концепцию стиля
2. Описывает, как комната будет выглядеть и ощущаться
3. Указывает ключевые элементы и почему они выбраны
4. Показывает, как дизайн решает исходные проблемы комнаты
5. Вдохновляет клиента на реализацию

ТОН: Вдохновляющий, профессиональный, но доступный (не слишком сложный язык).

ФОРМАТ: Обычный текст (не структурированный), 3-5 абзацев."""


def generate_design_description(
    design_brief: DesignBrief,
    shopping_list: ShoppingList,
    room_analysis: RoomAnalysis
) -> str:
    """
    Генерирует текстовое описание дизайна
    
    Args:
        design_brief: Дизайн-бриф
        shopping_list: Список покупок
        room_analysis: Анализ комнаты
    
    Returns:
        Текстовое описание дизайна
    """
    logger.info("Генерация текстового описания...")
    
    # Загружаем промпт
    prompt_template = load_prompt("text_description.txt")
    
    # Формируем промпт с данными
    brief_json = json.dumps(design_brief.dict(), ensure_ascii=False, indent=2)
    shopping_json = json.dumps(shopping_list.dict(), ensure_ascii=False, indent=2)
    analysis_json = json.dumps(room_analysis.dict(), ensure_ascii=False, indent=2)
    
    prompt = prompt_template.replace("[БРИФ]", brief_json)
    prompt = prompt.replace("[СПИСОК]", shopping_json)
    prompt = prompt.replace("[АНАЛИЗ]", analysis_json)
    
    # Генерируем описание через LLM
    description = call_llm(prompt, max_tokens=2000)
    
    # Очищаем описание от возможных markdown обёрток
    description = description.strip()
    
    logger.info(f"Описание сгенерировано. Длина: {len(description)} символов")
    
    return description

