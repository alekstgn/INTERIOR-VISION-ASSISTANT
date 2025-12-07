"""
Модуль создания дизайн-брифа из голосового запроса и анализа комнаты
"""
import json
from core.models import DesignBrief, ColorScheme, RoomAnalysis
from utils.api_handler import call_gpt4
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
    return """Ты — дизайнер интерьера, анализируешь голосовую заметку от клиента и делаешь из неё структурированный дизайн-бриф.

ВХОДНЫЕ ДАННЫЕ:
Голосовая транскрипция от клиента: [ТЕКСТ ЗАПРОСА]
Анализ комнаты (из предыдущего шага): [JSON АНАЛИЗА]

ЗАДАЧА: Создать структурированный бриф, который содержит:
1. **Стиль**: скандинавский, минимализм, лофт, классика, эклектика и т.д.
2. **Цветовая схема**: основной цвет, акцентные цвета, вдохновение
3. **Бюджет**: точный или диапазон в рублях
4. **Функциональность**: спальня, гостиная, офис и нужные функции
5. **Особые требования**: конкретные объекты, которые нужно сохранить, ограничения
6. **Настроение**: какое впечатление должна создавать комната (уютная, минималистична, энергичная и т.д.)

ФОРМАТ ОТВЕТА (JSON):
{
  "design_brief": {
    "style": "скандинавский минимализм",
    "color_scheme": {
      "primary": "белый, светлый серый",
      "accents": "натуральное дерево, зелень растений",
      "inspiration": "свежесть природы"
    },
    "budget": "100,000 - 150,000 руб",
    "functionality": ["спальня", "свет для чтения"],
    "constraints": ["красная стена сохранить", "маленькое помещение"],
    "mood": "спокойная, минимальная, воздушная"
  }
}

Анализируй эмоции и интонацию из голоса (если указано), выхватывай ключевые фразы."""


def create_design_brief(voice_transcription: str, room_analysis: RoomAnalysis) -> DesignBrief:
    """
    Создает дизайн-бриф из голосового запроса и анализа комнаты
    
    Args:
        voice_transcription: Транскрибированный текст голосового запроса
        room_analysis: Анализ комнаты
    
    Returns:
        DesignBrief объект
    """
    logger.info("Создание дизайн-брифа...")
    
    # Загружаем промпт
    prompt_template = load_prompt("brief_creation.txt")
    
    # Формируем промпт с данными
    room_analysis_json = json.dumps(room_analysis.dict(), ensure_ascii=False, indent=2)
    
    prompt = prompt_template.replace("[ТЕКСТ ЗАПРОСА]", voice_transcription)
    prompt = prompt.replace("[JSON АНАЛИЗА]", room_analysis_json)
    
    # Вызываем GPT-4
    response = call_gpt4(prompt, max_tokens=2000)
    
    # Парсим JSON ответ
    try:
        # Извлекаем JSON из ответа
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
        brief_data = data.get("design_brief", data)
        
        # Преобразуем color_scheme в объект
        if "color_scheme" in brief_data and isinstance(brief_data["color_scheme"], dict):
            brief_data["color_scheme"] = ColorScheme(**brief_data["color_scheme"])
        
        return DesignBrief(**brief_data)
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        logger.error(f"Ошибка парсинга JSON: {e}")
        logger.error(f"Ответ модели: {response}")
        # Возвращаем дефолтный бриф
        return DesignBrief(
            style="современный",
            color_scheme=ColorScheme(
                primary="белый",
                accents="серый",
                inspiration="минимализм"
            ),
            budget="100,000 руб",
            functionality=["основное назначение комнаты"],
            constraints=[],
            mood="уютная"
        )

