"""
Главный пайплайн обработки INTERIOR VISION ASSISTANT
Реализует 4 блока: ввод → обработка → пост-обработка → вывод
"""
import json
from pathlib import Path
from typing import Dict, Any
from core.models import DesignResult, RoomAnalysis, DesignBrief, ShoppingList
from modules.vision import analyze_room_image
from modules.transcription import transcribe_voice
from modules.brief_builder import create_design_brief
from modules.visualization import generate_room_visualization
from modules.shopping_list import create_shopping_list
from modules.text_generator import generate_design_description
from utils.logger import setup_logger
from utils.file_handler import image_to_base64, read_audio_file

logger = setup_logger(__name__)


class InteriorDesignPipeline:
    """Главный пайплайн обработки дизайна интерьера"""
    
    def __init__(self, output_dir: str = "output"):
        """
        Инициализация пайплайна
        
        Args:
            output_dir: Директория для сохранения результатов
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        logger.info(f"Пайплайн инициализирован. Выходная директория: {self.output_dir}")
    
    def process(
        self,
        image_path: Path,
        audio_path: Path,
        save_intermediate: bool = False
    ) -> Dict[str, Any]:
        """
        Обрабатывает запрос дизайна интерьера
        
        Args:
            image_path: Путь к изображению комнаты
            audio_path: Путь к аудио файлу с описанием
            save_intermediate: Сохранять ли промежуточные результаты
        
        Returns:
            Словарь с результатами обработки
        """
        logger.info("="*60)
        logger.info("НАЧАЛО ОБРАБОТКИ")
        logger.info("="*60)
        
        # ============================================================
        # БЛОК 1: ВВОД ДАННЫХ
        # ============================================================
        logger.info("\n📥 БЛОК 1: ВВОД ДАННЫХ")
        logger.info("-" * 60)
        
        # Загрузка изображения в base64
        logger.info("Загрузка изображения...")
        image_base64 = image_to_base64(image_path)
        logger.info("✓ Изображение загружено")
        
        # Транскрибирование голоса
        logger.info("Транскрибирование голоса...")
        audio_data = read_audio_file(audio_path)
        voice_transcription = transcribe_voice(audio_data, audio_path.name)
        logger.info(f"✓ Голос транскрибирован: {voice_transcription[:100]}...")
        
        if save_intermediate:
            intermediate_dir = self.output_dir / "intermediate"
            intermediate_dir.mkdir(exist_ok=True)
            (intermediate_dir / "voice_transcription.txt").write_text(voice_transcription, encoding="utf-8")
        
        # ============================================================
        # БЛОК 2: ОБРАБОТКА И АНАЛИЗ
        # ============================================================
        logger.info("\n🔍 БЛОК 2: ОБРАБОТКА И АНАЛИЗ")
        logger.info("-" * 60)
        
        # Анализ изображения
        logger.info("Анализ изображения комнаты...")
        room_analysis = analyze_room_image(image_base64)
        logger.info("✓ Анализ комнаты завершен")
        
        if save_intermediate:
            (intermediate_dir / "room_analysis.json").write_text(
                json.dumps(room_analysis.dict(), ensure_ascii=False, indent=2),
                encoding="utf-8"
            )
        
        # Создание дизайн-брифа
        logger.info("Создание дизайн-брифа...")
        design_brief = create_design_brief(voice_transcription, room_analysis)
        logger.info("✓ Дизайн-бриф создан")
        
        if save_intermediate:
            (intermediate_dir / "design_brief.json").write_text(
                json.dumps(design_brief.dict(), ensure_ascii=False, indent=2),
                encoding="utf-8"
            )
        
        # ============================================================
        # БЛОК 3: ПОСТ-ОБРАБОТКА И ГЕНЕРАЦИЯ
        # ============================================================
        logger.info("\n🎨 БЛОК 3: ПОСТ-ОБРАБОТКА И ГЕНЕРАЦИЯ")
        logger.info("-" * 60)
        
        # Создание списка покупок (СНАЧАЛА, чтобы визуализация соответствовала списку)
        logger.info("Создание списка покупок...")
        shopping_list = create_shopping_list(design_brief, room_analysis)
        logger.info("✓ Список покупок создан")
        
        # Генерация визуализации (ПОСЛЕ списка, чтобы точно соответствовать товарам)
        logger.info("Генерация визуализации комнаты...")
        visualization_url = generate_room_visualization(design_brief, room_analysis, shopping_list)
        logger.info(f"✓ Визуализация сгенерирована: {visualization_url}")
        
        # Генерация текстового описания
        logger.info("Генерация текстового описания...")
        description = generate_design_description(design_brief, shopping_list, room_analysis)
        logger.info("✓ Описание сгенерировано")
        
        # Извлечение цветовой палитры
        color_palette = {
            "primary": design_brief.color_scheme.primary,
            "accents": design_brief.color_scheme.accents,
            "inspiration": design_brief.color_scheme.inspiration
        }
        
        # ============================================================
        # БЛОК 4: ВЫВОД
        # ============================================================
        logger.info("\n💾 БЛОК 4: ВЫВОД")
        logger.info("-" * 60)
        
        # Сохранение визуализации
        visualization_path = None
        if visualization_url:
            try:
                import requests
                response = requests.get(visualization_url)
                visualization_path = self.output_dir / "visualization.png"
                visualization_path.write_bytes(response.content)
                logger.info(f"✓ Визуализация сохранена: {visualization_path}")
            except Exception as e:
                logger.warning(f"Не удалось сохранить визуализацию: {e}")
        
        # Сохранение описания
        description_path = self.output_dir / "description.txt"
        description_path.write_text(description, encoding="utf-8")
        logger.info(f"✓ Описание сохранено: {description_path}")
        
        # Сохранение списка покупок
        shopping_list_path = self.output_dir / "shopping_list.json"
        shopping_list_path.write_text(
            json.dumps(shopping_list.dict(), ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        logger.info(f"✓ Список покупок сохранен: {shopping_list_path}")
        
        # Сохранение полного результата
        result = DesignResult(
            visualization_url=visualization_url,
            visualization_path=str(visualization_path) if visualization_path else None,
            description=description,
            shopping_list=shopping_list,
            color_palette=color_palette,
            design_brief=design_brief,
            room_analysis=room_analysis
        )
        
        result_path = self.output_dir / "result.json"
        result_path.write_text(
            json.dumps(result.dict(), ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        logger.info(f"✓ Полный результат сохранен: {result_path}")
        
        logger.info("\n" + "="*60)
        logger.info("ОБРАБОТКА ЗАВЕРШЕНА УСПЕШНО")
        logger.info("="*60)
        
        return {
            "output_dir": str(self.output_dir),
            "visualization_path": str(visualization_path) if visualization_path else None,
            "description_path": str(description_path),
            "shopping_list_path": str(shopping_list_path),
            "result_path": str(result_path),
            "color_palette": color_palette,
            "design_brief": design_brief.dict(),
            "room_analysis": room_analysis.dict(),
            "voice_transcription": voice_transcription,
            "shopping_list": shopping_list.dict()
        }

