"""
Модели данных для INTERIOR VISION ASSISTANT
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class RoomAnalysis(BaseModel):
    """Анализ комнаты из изображения"""
    dimensions: str
    lighting: str
    existing_elements: List[str]
    problems: List[str]
    potential: str


class ColorScheme(BaseModel):
    """Цветовая схема"""
    primary: str
    accents: str
    inspiration: str


class DesignBrief(BaseModel):
    """Дизайн-бриф"""
    style: str
    color_scheme: ColorScheme
    budget: str
    functionality: List[str]
    constraints: List[str]
    mood: str


class ShoppingItem(BaseModel):
    """Элемент списка покупок"""
    category: str
    item: str
    description: str
    store: str
    price_range: str
    link: str


class ShoppingList(BaseModel):
    """Список покупок"""
    shopping_list: List[ShoppingItem]
    total_budget: str
    budget_remaining: str


class DesignResult(BaseModel):
    """Итоговый результат дизайна"""
    visualization_url: Optional[str] = None
    visualization_path: Optional[str] = None
    description: str
    shopping_list: ShoppingList
    color_palette: Dict[str, str]
    design_brief: DesignBrief
    room_analysis: RoomAnalysis

