# 📊 Трекер настроения и продуктивности

Telegram-бот для ежедневного отслеживания настроения, сна и продуктивности с аналитикой и графиками.

## 🚀 Быстрый старт

### 1. Клонировать репозиторий
```bash
git clone https://github.com/YOUR_USERNAME/mood-tracker-bot.git
cd mood-tracker-bot
```

### 2. Создать виртуальное окружение
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Установить зависимости
```bash
pip install -r requirements.txt
```

### 4. Настроить токен бота
```bash
# Скопируй .env.example в .env
cp .env.example .env
```
Открой `.env` и вставь свой токен от [@BotFather](https://t.me/BotFather):
```
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
```

### 5. Запустить бота
```bash
python bot.py
```

---

## 📁 Структура проекта

```
mood-tracker-bot/
├── bot.py           # Основной файл бота, обработчики команд
├── db_handler.py    # Работа с базой данных SQLite
├── analyzer.py      # SQL-аналитика и генерация графиков
├── schema.sql       # SQL-схема базы данных
├── test_data.sql    # Тестовые данные (15 записей)
├── requirements.txt # Список зависимостей
├── .env.example     # Пример файла с переменными окружения
├── .gitignore       # Игнорируемые файлы
└── README.md        # Этот файл
```

## 🤖 Команды бота

| Команда | Описание |
|---------|----------|
| `/start` | Приветствие и запуск |
| `/add` | Записать данные за сегодня |
| `/stats` | Статистика и инсайты |
| `/history` | История последних 10 записей |
| `/settings` | Настройка времени напоминания |
| `/clear` | Удалить все данные (с подтверждением) |
| `/help` | Справка |

## 🗄️ База данных

Схема БД — в файле `schema.sql`. Две таблицы:

- **users** — пользователи (telegram_id, имя, время напоминания)
- **entries** — ежедневные записи (настроение 1–5, часы работы, часы сна, комментарий)

Загрузить тестовые данные:
```bash
sqlite3 mood_tracker.db < schema.sql
sqlite3 mood_tracker.db < test_data.sql
```

## 🛠️ Технологии

- **Python 3.10+**
- **pyTelegramBotAPI** — работа с Telegram Bot API
- **SQLite3** — хранение данных
- **matplotlib** — графики
- **schedule** — планировщик напоминаний
- **python-dotenv** — переменные окружения
