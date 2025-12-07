"""
Главная точка входа для INTERIOR VISION ASSISTANT
"""
from bot.bot import run_bot
from utils.logger import setup_logger

logger = setup_logger(__name__)


def main():
    """Главная функция запуска приложения"""
    logger.info("🚀 Запуск INTERIOR VISION ASSISTANT")
    run_bot()


if __name__ == "__main__":
    main()

