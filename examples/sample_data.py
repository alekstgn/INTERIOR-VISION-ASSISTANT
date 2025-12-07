"""
Примерные данные для тестирования без реальных API вызовов
"""
from core.models import (
    RoomAnalysis,
    DesignBrief,
    ColorScheme,
    ShoppingList,
    ShoppingItem
)

# Пример анализа комнаты
SAMPLE_ROOM_ANALYSIS = RoomAnalysis(
    dimensions="Маленькая комната примерно 3x4 метра, прямоугольная форма",
    lighting="Одно окно среднего размера на северной стороне, маленькая люстра в центре",
    existing_elements=["Старые обои", "Паркетный пол", "Красная акцентная стена", "Дверной проём"],
    problems=["Маленькое пространство", "Недостаточное освещение", "Старая отделка"],
    potential="Можно сохранить паркет и красную стену, улучшить освещение, использовать светлые цвета для визуального расширения"
)

# Пример дизайн-брифа
SAMPLE_DESIGN_BRIEF = DesignBrief(
    style="скандинавский минимализм",
    color_scheme=ColorScheme(
        primary="белый, светлый серый",
        accents="натуральное дерево, зелень растений, красный акцент",
        inspiration="свежесть природы, минимализм"
    ),
    budget="100,000 - 150,000 руб",
    functionality=["спальня", "место для чтения", "хранение вещей"],
    constraints=["красная стена сохранить", "маленькое помещение"],
    mood="спокойная, минимальная, воздушная"
)

# Пример списка покупок
SAMPLE_SHOPPING_LIST = ShoppingList(
    shopping_list=[
        ShoppingItem(
            category="Мебель крупная",
            item="Двуспальная кровать",
            description="Каркас из натурального дерева, белый, минималистичный дизайн",
            store="IKEA",
            price_range="15,000 - 25,000 руб",
            link="ikea.com/ru/ru/p/malm-krovat-190x200-svetlyy-bezhevyj-00360250/"
        ),
        ShoppingItem(
            category="Текстиль",
            item="Постельное белье",
            description="Белое постельное белье из хлопка, скандинавский стиль",
            store="IKEA",
            price_range="3,000 - 5,000 руб",
            link="ikea.com/ru/ru/cat/postelnoe-bele-20672/"
        ),
        ShoppingItem(
            category="Мебель дополнительная",
            item="Деревянные полки",
            description="Настенные полки из натурального дерева",
            store="IKEA",
            price_range="2,000 - 4,000 руб",
            link="ikea.com/ru/ru/cat/polki-20673/"
        ),
        ShoppingItem(
            category="Освещение",
            item="Настенное бра",
            description="Минималистичное бра белого цвета",
            store="IKEA",
            price_range="1,500 - 3,000 руб",
            link="ikea.com/ru/ru/cat/nastennoe-osveshchenie-20674/"
        ),
        ShoppingItem(
            category="Декор и аксессуары",
            item="Растения в горшках",
            description="Небольшие комнатные растения в белых керамических горшках",
            store="OBI",
            price_range="2,000 - 4,000 руб",
            link="obi.ru/ru/rasteniya/"
        )
    ],
    total_budget="95,000 руб",
    budget_remaining="5,000 руб"
)

