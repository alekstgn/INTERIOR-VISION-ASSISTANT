# 🎨 ARCHITECTURE: INTERIOR VISION ASSISTANT

## Обзор

INTERIOR VISION ASSISTANT — это MVP система для автоматизации создания дизайн-концепций интерьера. Система принимает фотографию комнаты и голосовое описание требований, а затем генерирует полную дизайн-концепцию с визуализацией, списком покупок и описанием.

## Архитектура

### Структура проекта

```
INTERIOR_VISION_MVP/
├── main.py                      # Точка входа
├── config.py                    # Конфигурация и переменные окружения
├── bot/                         # Telegram бот
│   ├── __init__.py
│   └── bot.py
├── requirements.txt             # Зависимости
├── env_example.txt             # Пример .env файла
│
├── core/                        # Основная логика
│   ├── __init__.py
│   ├── pipeline.py              # Главный пайплайн обработки (4 блока)
│   └── models.py                # Модели данных (Pydantic)
│
├── modules/                     # Отдельные модули по функциям
│   ├── __init__.py
│   ├── vision.py                # Анализ фото (GPT-4 Vision)
│   ├── transcription.py         # Транскрибирование голоса (Whisper)
│   ├── brief_builder.py         # Создание дизайн-брифа
│   ├── visualization.py         # Генерация визуализации (DALL-E 3)
│   ├── shopping_list.py         # Создание списка покупок
│   └── text_generator.py        # Текстовое описание (Claude/GPT-4)
│
├── utils/                       # Утилиты и помощники
│   ├── __init__.py
│   ├── logger.py                # Логирование (INFO уровень)
│   ├── validators.py            # Валидация данных
│   ├── file_handler.py          # Работа с файлами
│   └── api_handler.py           # Работа с API
│
├── prompts/                     # Все промпты отдельно
│   ├── __init__.py
│   ├── vision_analysis.txt
│   ├── brief_creation.txt
│   ├── dalle_generation.txt
│   ├── shopping_list.txt
│   └── text_description.txt
│
├── examples/                    # Примеры для тестирования
│   ├── __init__.py
│   ├── test_requests.py         # Примеры запросов
│   └── sample_data.py           # Примерные данные
│
├── tests/                       # Unit-тесты
│   ├── __init__.py
│   ├── test_vision.py
│   ├── test_transcription.py
│   └── test_pipeline.py
│
└── ARCHITECTURE.md              # Документация архитектуры
```

## Пайплайн обработки (4 блока)

### БЛОК 1: ВВОД ДАННЫХ
- Загрузка изображения в base64
- Транскрибирование голоса (Whisper STT)
- Сохранение в структурированный формат

**Модули:** `utils/file_handler.py`, `modules/transcription.py`

### БЛОК 2: ОБРАБОТКА И АНАЛИЗ
- DEFAULT_MODEL анализирует изображение (освещение, размер)
- DEFAULT_MODEL анализирует голосовый запрос (стиль, бюджет)
- Комбинирует данные в структурированный brief

**Модули:** `modules/vision.py`, `modules/brief_builder.py`

### БЛОК 3: ПОСТ-ОБРАБОТКА И ГЕНЕРАЦИЯ
- DALL-E 3 генерирует визуализацию комнаты
- DEFAULT_MODEL формирует список мебели с ценами
- DEFAULT_MODEL генерирует текстовое описание дизайна
- Структурирует цветовую палитру

**Модули:** `modules/visualization.py`, `modules/shopping_list.py`, `modules/text_generator.py`

### БЛОК 4: ВЫВОД
- Сохранение визуализации
- Сохранение описания
- Сохранение списка покупок
- Сохранение полного результата в JSON

**Модуль:** `core/pipeline.py`

## Используемые модели (через ProxyAPI)

1. **DEFAULT_MODEL** (`gpt-4.1`) — анализ изображений и текстовый анализ/генерация
2. **WHISPER_MODEL** (`whisper-1`) — транскрибирование голоса
3. **DALLE_MODEL** (`dall-e-3`) — генерация визуализации

## API Configuration

Все запросы идут через единый ProxyAPI сервис:
- `PROXY_API_BASE_URL=https://api.proxyapi.ru/openai/v1`
- `PROXY_API_KEY` — единый ключ для всех моделей

## Модели данных (Pydantic)

- `RoomAnalysis` — анализ комнаты
- `DesignBrief` — дизайн-бриф
- `ColorScheme` — цветовая схема
- `ShoppingList` — список покупок
- `ShoppingItem` — элемент списка покупок
- `DesignResult` — итоговый результат

## Зависимости

- `openai` — для работы с ProxyAPI (GPT-4, Whisper, DALL-E)
- `python-dotenv` — для переменных окружения
- `Pillow` — для работы с изображениями
- `requests` — для HTTP запросов
- `pydantic` — для валидации данных
- `python-telegram-bot` — для Telegram бота

## Использование

### Установка

```bash
pip install -r requirements.txt
cp env_example.txt .env
# Отредактируйте .env и добавьте API ключи
```

### Запуск

```bash
python main.py
```

После запуска найдите вашего бота в Telegram и отправьте команду `/start`.
Бот будет запрашивать:
1. Фотографию комнаты
2. Голосовое сообщение с описанием ваших пожеланий

Результаты обработки будут отправлены пользователю через Telegram.

## Расширяемость

Система спроектирована модульно, что позволяет легко:
- Добавлять новые модули обработки
- Заменять модели (например, использовать другие LLM)
- Добавлять новые форматы вывода
- Интегрировать с внешними API (магазины, базы данных)

## Логирование

Все модули используют централизованное логирование через `utils/logger.py`. Уровень логирования настраивается через переменную окружения `LOG_LEVEL`.

## Обработка ошибок

- Валидация входных данных через `utils/validators.py`
- Обработка ошибок API с fallback на дефолтные значения
- Логирование всех ошибок для отладки

