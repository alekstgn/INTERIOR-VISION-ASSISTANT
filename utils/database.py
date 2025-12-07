"""
Модуль для работы с базой данных SQLite3
Хранит контекст последних 12 диалогов с каждым пользователем
"""
import sqlite3
import json
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
from utils.logger import setup_logger
from config import BASE_DIR

logger = setup_logger(__name__)

# Путь к базе данных
DB_PATH = BASE_DIR / "interior_assistant.db"


class Database:
    """Класс для работы с базой данных"""
    
    def __init__(self, db_path: Path = DB_PATH):
        """
        Инициализация базы данных
        
        Args:
            db_path: Путь к файлу базы данных
        """
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self) -> sqlite3.Connection:
        """Получает соединение с базой данных"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Для доступа к колонкам по имени
        return conn
    
    def init_database(self):
        """Инициализирует базу данных и создает таблицы"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Таблица пользователей
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Таблица диалогов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                image_path TEXT,
                audio_path TEXT,
                voice_transcription TEXT,
                room_analysis TEXT,
                design_brief TEXT,
                visualization_path TEXT,
                description TEXT,
                shopping_list TEXT,
                color_palette TEXT,
                result_json TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        
        # Индекс для быстрого поиска диалогов пользователя
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_conversations_user_id 
            ON conversations(user_id, created_at DESC)
        """)
        
        conn.commit()
        conn.close()
        logger.info(f"База данных инициализирована: {self.db_path}")
    
    def add_or_update_user(
        self,
        user_id: int,
        username: Optional[str] = None,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None
    ):
        """
        Добавляет или обновляет информацию о пользователе
        
        Args:
            user_id: ID пользователя Telegram
            username: Имя пользователя
            first_name: Имя
            last_name: Фамилия
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO users (user_id, username, first_name, last_name, updated_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (user_id, username, first_name, last_name))
        
        conn.commit()
        conn.close()
        logger.debug(f"Пользователь {user_id} добавлен/обновлен в БД")
    
    def save_conversation(
        self,
        user_id: int,
        image_path: Optional[str] = None,
        audio_path: Optional[str] = None,
        voice_transcription: Optional[str] = None,
        room_analysis: Optional[Dict] = None,
        design_brief: Optional[Dict] = None,
        visualization_path: Optional[str] = None,
        description: Optional[str] = None,
        shopping_list: Optional[Dict] = None,
        color_palette: Optional[Dict] = None,
        result_json: Optional[Dict] = None
    ) -> int:
        """
        Сохраняет диалог в базу данных
        
        Args:
            user_id: ID пользователя
            image_path: Путь к изображению
            audio_path: Путь к аудио файлу
            voice_transcription: Транскрипция голоса
            room_analysis: Анализ комнаты
            design_brief: Дизайн-бриф
            visualization_path: Путь к визуализации
            description: Текстовое описание
            shopping_list: Список покупок
            color_palette: Цветовая палитра
            result_json: Полный результат в JSON
        
        Returns:
            ID сохраненного диалога
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Конвертируем словари в JSON строки
        room_analysis_json = json.dumps(room_analysis, ensure_ascii=False) if room_analysis else None
        design_brief_json = json.dumps(design_brief, ensure_ascii=False) if design_brief else None
        shopping_list_json = json.dumps(shopping_list, ensure_ascii=False) if shopping_list else None
        color_palette_json = json.dumps(color_palette, ensure_ascii=False) if color_palette else None
        result_json_str = json.dumps(result_json, ensure_ascii=False) if result_json else None
        
        cursor.execute("""
            INSERT INTO conversations (
                user_id, image_path, audio_path, voice_transcription,
                room_analysis, design_brief, visualization_path,
                description, shopping_list, color_palette, result_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id, image_path, audio_path, voice_transcription,
            room_analysis_json, design_brief_json, visualization_path,
            description, shopping_list_json, color_palette_json, result_json_str
        ))
        
        conversation_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        logger.info(f"Диалог {conversation_id} сохранен для пользователя {user_id}")
        
        # Удаляем старые диалоги (оставляем только последние 12)
        self.cleanup_old_conversations(user_id)
        
        return conversation_id
    
    def get_user_conversations(self, user_id: int, limit: int = 12) -> List[Dict]:
        """
        Получает последние диалоги пользователя
        
        Args:
            user_id: ID пользователя
            limit: Количество диалогов (по умолчанию 12)
        
        Returns:
            Список диалогов
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM conversations
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (user_id, limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        conversations = []
        for row in rows:
            conv = dict(row)
            # Парсим JSON поля
            for key in ['room_analysis', 'design_brief', 'shopping_list', 'color_palette', 'result_json']:
                if conv.get(key):
                    try:
                        conv[key] = json.loads(conv[key])
                    except (json.JSONDecodeError, TypeError):
                        pass
            conversations.append(conv)
        
        logger.debug(f"Получено {len(conversations)} диалогов для пользователя {user_id}")
        return conversations
    
    def get_conversation_by_id(self, conversation_id: int) -> Optional[Dict]:
        """
        Получает диалог по ID
        
        Args:
            conversation_id: ID диалога
        
        Returns:
            Словарь с данными диалога или None
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM conversations
            WHERE id = ?
        """, (conversation_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            conv = dict(row)
            # Парсим JSON поля
            for key in ['room_analysis', 'design_brief', 'shopping_list', 'color_palette', 'result_json']:
                if conv.get(key):
                    try:
                        conv[key] = json.loads(conv[key])
                    except (json.JSONDecodeError, TypeError):
                        pass
            return conv
        
        return None
    
    def cleanup_old_conversations(self, user_id: int, keep_count: int = 12):
        """
        Удаляет старые диалоги пользователя, оставляя только последние N
        
        Args:
            user_id: ID пользователя
            keep_count: Количество диалогов для сохранения
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Получаем ID диалогов, которые нужно сохранить
        cursor.execute("""
            SELECT id FROM conversations
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (user_id, keep_count))
        
        keep_ids = [row[0] for row in cursor.fetchall()]
        
        if keep_ids:
            # Удаляем все остальные
            placeholders = ','.join('?' * len(keep_ids))
            cursor.execute(f"""
                DELETE FROM conversations
                WHERE user_id = ? AND id NOT IN ({placeholders})
            """, (user_id, *keep_ids))
            
            deleted_count = cursor.rowcount
            if deleted_count > 0:
                logger.info(f"Удалено {deleted_count} старых диалогов для пользователя {user_id}")
        
        conn.commit()
        conn.close()
    
    def get_user_stats(self, user_id: int) -> Dict:
        """
        Получает статистику пользователя
        
        Args:
            user_id: ID пользователя
        
        Returns:
            Словарь со статистикой
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                COUNT(*) as total_conversations,
                MIN(created_at) as first_conversation,
                MAX(created_at) as last_conversation
            FROM conversations
            WHERE user_id = ?
        """, (user_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return {
            'total_conversations': 0,
            'first_conversation': None,
            'last_conversation': None
        }


# Глобальный экземпляр базы данных
db = Database()

