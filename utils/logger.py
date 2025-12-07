"""
Настройка логирования
"""
import logging
import sys
from config import LOG_LEVEL, LOG_FORMAT


def setup_logger(name: str, level: str = None) -> logging.Logger:
    """
    Настройка логгера
    
    Args:
        name: Имя логгера
        level: Уровень логирования (по умолчанию из config)
    
    Returns:
        Настроенный логгер
    """
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(LOG_FORMAT))
        logger.addHandler(handler)
    
    logger.setLevel(getattr(logging, level or LOG_LEVEL, logging.INFO))
    logger.propagate = False
    
    return logger

