"""
Тесты для главного пайплайна
"""
import unittest
from pathlib import Path
from core.pipeline import InteriorDesignPipeline


class TestPipeline(unittest.TestCase):
    """Тесты для пайплайна"""
    
    def test_pipeline_initialization(self):
        """Проверяет инициализацию пайплайна"""
        pipeline = InteriorDesignPipeline(output_dir="test_output")
        self.assertIsNotNone(pipeline)
        self.assertEqual(pipeline.output_dir, Path("test_output"))
    
    def test_output_dir_creation(self):
        """Проверяет создание выходной директории"""
        test_dir = Path("test_output_dir")
        if test_dir.exists():
            import shutil
            shutil.rmtree(test_dir)
        
        pipeline = InteriorDesignPipeline(output_dir=str(test_dir))
        self.assertTrue(test_dir.exists())
        
        # Очистка
        import shutil
        shutil.rmtree(test_dir)


if __name__ == "__main__":
    unittest.main()

