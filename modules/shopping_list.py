"""
Модуль создания списка покупок для дизайна
"""
import json
from core.models import DesignBrief, RoomAnalysis, ShoppingList, ShoppingItem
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
    return """Ты — ассистент стилиста-шопера, создаешь список мебели и товаров для воплощения дизайна комнаты.

ВХОДНЫЕ ДАННЫЕ:
- Дизайн-бриф: [БРИФ]
- Размер и функциональность комнаты: [АНАЛИЗ]
- Бюджет: [СУММА]

ЗАДАЧА: Создать практический список покупок с реальными предложениями из популярных магазинов (IKEA, Маркет, Avito, дизайн-студии).

КАТЕГОРИИ ТОВАРОВ:
1. **Мебель крупная** (кровать, стол, шкаф)
2. **Мебель дополнительная** (полки, тумбочки, стеллажи)
3. **Текстиль** (постельное белье, шторы, подушки, ковёр)
4. **Декор и аксессуары** (зеркало, картины, горшки с растениями)
5. **Освещение** (люстра, бра, настольная лампа)

ФОРМАТ ОТВЕТА (JSON):
{
  "shopping_list": [
    {
      "category": "Мебель крупная",
      "item": "Двуспальная кровать",
      "description": "Каркас из натурального дерева, белый",
      "store": "IKEA",
      "price_range": "15,000 - 25,000 руб",
      "link": "ikea.com/..."
    }
  ],
  "total_budget": "95,000 руб",
  "budget_remaining": "5,000 руб"
}

Убедись, что общая сумма не превышает бюджет клиента."""


def create_shopping_list(design_brief: DesignBrief, room_analysis: RoomAnalysis) -> ShoppingList:
    """
    Создает список покупок для дизайна
    
    Args:
        design_brief: Дизайн-бриф
        room_analysis: Анализ комнаты
    
    Returns:
        ShoppingList объект
    """
    logger.info("Создание списка покупок...")
    
    # Загружаем промпт
    prompt_template = load_prompt("shopping_list.txt")
    
    # Формируем промпт с данными
    brief_json = json.dumps(design_brief.dict(), ensure_ascii=False, indent=2)
    analysis_json = json.dumps(room_analysis.dict(), ensure_ascii=False, indent=2)
    budget = design_brief.budget
    
    prompt = prompt_template.replace("[БРИФ]", brief_json)
    prompt = prompt.replace("[АНАЛИЗ]", analysis_json)
    prompt = prompt.replace("[СУММА]", budget)
    
    # Вызываем GPT-4
    response = call_gpt4(prompt, max_tokens=2500)
    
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
        
        # Преобразуем shopping_list в объекты ShoppingItem
        shopping_items = []
        for item_data in data.get("shopping_list", []):
            shopping_items.append(ShoppingItem(**item_data))
        
        return ShoppingList(
            shopping_list=shopping_items,
            total_budget=data.get("total_budget", "0 руб"),
            budget_remaining=data.get("budget_remaining", "0 руб")
        )
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        logger.error(f"Ошибка парсинга JSON: {e}")
        logger.error(f"Ответ модели: {response}")
        # Возвращаем пустой список
        return ShoppingList(
            shopping_list=[],
            total_budget="0 руб",
            budget_remaining=design_brief.budget
        )

