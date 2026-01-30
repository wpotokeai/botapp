# LLM Telegram Assistant

🤖 Telegram-бот для взаимодействия с большой языковой моделью (LLM).

## 🚀 Возможности

- 💬 Обработка текстовых сообщений и генерация ответов с помощью AI
- 🔄 Сохранение контекста диалога
- 🌐 Поддержка нескольких LLM провайдеров (Anthropic Claude, OpenAI GPT)
- ⚡ Rate limiting для защиты от злоупотреблений
- 📝 Markdown форматирование ответов

## 📋 Команды

| Команда   | Описание                                       |
| --------- | ---------------------------------------------- |
| `/start`  | Запуск бота и приветствие                      |
| `/help`   | Показать справку                               |
| `/clear`  | Очистить историю диалога                       |
| `/prompt` | Показать системный промпт (только для админов) |

## 🛠️ Установка

### Требования

- Python 3.10+
- Telegram Bot Token ([получить у @BotFather](https://t.me/BotFather))
- API ключ Anthropic или OpenAI

### Шаги установки

1. **Клонировать репозиторий**

   ```bash
   git clone <repo_url>
   cd prob
   ```

2. **Создать виртуальное окружение**

   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # Linux/Mac
   source venv/bin/activate
   ```

3. **Установить зависимости**

   ```bash
   pip install -r requirements.txt
   ```

4. **Настроить переменные окружения**

   ```bash
   cp .env.example .env
   # Отредактировать .env файл
   ```

5. **Запустить бота**
   ```bash
   python -m src.main
   ```

## ⚙️ Конфигурация

Создайте файл `.env` на основе `.env.example`:

```env
# Telegram
TELEGRAM_BOT_TOKEN=your_telegram_bot_token

# LLM Provider (anthropic | openai | ollama)
LLM_PROVIDER=anthropic

# Anthropic
ANTHROPIC_API_KEY=your_anthropic_api_key
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022

# OpenAI (альтернатива)
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4o

# Bot Settings
MAX_HISTORY_LENGTH=10
MAX_TOKENS=4096
TEMPERATURE=0.7

# Admin
ADMIN_USER_IDS=123456789
```

## 🏗️ Структура проекта

```
prob/
├── src/
│   ├── __init__.py
│   ├── main.py              # Точка входа
│   ├── bot/
│   │   ├── __init__.py
│   │   ├── handlers.py      # Обработчики команд
│   │   ├── commands.py      # Определение команд
│   │   └── rate_limiter.py  # Rate limiting
│   ├── llm/
│   │   ├── __init__.py
│   │   ├── client.py        # LLM клиенты
│   │   └── prompts.py       # Системные промпты
│   ├── storage/
│   │   ├── __init__.py
│   │   └── memory.py        # Хранение истории
│   └── config/
│       ├── __init__.py
│       └── settings.py      # Конфигурация
├── tests/
│   ├── __init__.py
│   ├── test_handlers.py
│   └── test_llm_client.py
├── .env.example
├── .gitignore
├── requirements.txt
├── pyproject.toml
└── README.md
```

## 🧪 Тестирование

```bash
# Установить dev зависимости
pip install -e ".[dev]"

# Запустить тесты
pytest

# С покрытием кода
pytest --cov=src
```

## 🐳 Docker

```bash
# Собрать образ
docker build -t llm-telegram-bot .

# Запустить контейнер
docker run -d --env-file .env llm-telegram-bot
```

## 📄 Лицензия

MIT License

## 🤝 Вклад в проект

1. Fork репозитория
2. Создать ветку (`git checkout -b feature/amazing-feature`)
3. Commit изменений (`git commit -m 'Add amazing feature'`)
4. Push в ветку (`git push origin feature/amazing-feature`)
5. Открыть Pull Request
