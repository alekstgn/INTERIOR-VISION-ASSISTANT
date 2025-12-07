"""
Тесты для модуля анализа изображений
"""
import unittest
from pathlib import Path
from core.models import RoomAnalysis
from modules.vision import analyze_room_image


class TestVision(unittest.TestCase):
    """Тесты для модуля vision"""
    
    def test_room_analysis_structure(self):
        """Проверяет структуру анализа комнаты"""
        # Это интеграционный тест, требует реального API
        # Для unit-теста можно использовать моки
        pass
    
    def test_prompt_loading(self):
        """Проверяет загрузку промпта"""
        from modules.vision import load_prompt
        prompt = load_prompt("vision_analysis.txt")
        self.assertIsInstance(prompt, str)
        self.assertGreater(len(prompt), 0)


if __name__ == "__main__":
    unittest.main()

