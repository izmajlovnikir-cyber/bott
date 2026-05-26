import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
import os
from dotenv import load_dotenv
from db_handler import DatabaseHandler
from analyzer import Analyzer
import threading
import schedule
import time
from datetime import datetime

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("BOT_TOKEN не найден! Проверь файл .env")

bot = telebot.TeleBot(TOKEN)
db = DatabaseHandler()
analyzer = Analyzer(db)

# Хранение состояния диалога
user_states = {}

# ── Вспомогательные функции ──────────────────────────────────────────────────

def main_keyboard():
    kb = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    kb.add(
        KeyboardButton("➕ Записать день"),
        KeyboardButton("📊 Статистика"),
        KeyboardButton("📋 История"),
        KeyboardButton("⚙️ Настройки"),
        KeyboardButton("❓ Помощь")
    )
    return kb

def mood_keyboard():
    kb = InlineKeyboardMarkup(row_width=5)
    kb.add(
        InlineKeyboardButton("1 😞", callback_data="mood_1"),
        InlineKeyboardButton("2 😐", callback_data="mood_2"),
        InlineKeyboardButton("3 🙂", callback_data="mood_3"),
        InlineKeyboardButton("4 😊", callback_data="mood_4"),
        InlineKeyboardButton("5 🤩", callback_data="mood_5"),
    )
    return kb

def work_keyboard():
    kb = InlineKeyboardMarkup(row_width=5)
    kb.add(
        InlineKeyboardButton("0.5 ч", callback_data="work_0.5"),
        InlineKeyboardButton("1 ч",   callback_data="work_1"),
        InlineKeyboardButton("2 ч",   callback_data="work_2"),
        InlineKeyboardButton("4 ч",   callback_data="work_4"),
        InlineKeyboardButton("Другое…", callback_data="work_other"),
    )
    return kb

def sleep_keyboard():
    kb = InlineKeyboardMarkup(row_width=5)
    kb.add(
        InlineKeyboardButton("6 ч", callback_data="sleep_6"),
        InlineKeyboardButton("7 ч", callback_data="sleep_7"),
        InlineKeyboardButton("8 ч", callback_data="sleep_8"),
        InlineKeyboardButton("9 ч", callback_data="sleep_9"),
        InlineKeyboardButton("Другое…", callback_data="sleep_other"),
    )
    return kb

def stats_keyboard():
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        InlineKeyboardButton("📅 За неделю",  callback_data="stats_week"),
        InlineKeyboardButton("🗓 За месяц",   callback_data="stats_month"),
        InlineKeyboardButton("🔍 Мои инсайты", callback_data="stats_insights"),
        InlineKeyboardButton("📉 График",      callback_data="stats_chart"),
    )
    return kb

def skip_keyboard():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("Пропустить", callback_data="skip_comment"))
    return kb

# ── Команды ──────────────────────────────────────────────────────────────────

@bot.message_handler(commands=["start"])
def cmd_start(message):
    user = message.from_user
    db.get_or_create_user(user.id, user.username or user.first_name)
    bot.send_message(
        message.chat.id,
        f"👋 Привет, *{user.first_name}*!\n\n"
        "Я помогаю отслеживать твоё настроение, сон и продуктивность.\n\n"
        "📌 *Что я умею:*\n"
        "• Записывать ежедневные данные\n"
        "• Показывать статистику за неделю/месяц\n"
        "• Находить закономерности в твоих данных\n"
        "• Напоминать о записи каждый день\n\n"
        "Нажми *«➕ Записать день»* чтобы начать!",
        parse_mode="Markdown",
        reply_markup=main_keyboard()
    )

@bot.message_handler(commands=["help"])
@bot.message_handler(func=lambda m: m.text == "❓ Помощь")
def cmd_help(message):
    bot.send_message(
        message.chat.id,
        "📖 *Список команд:*\n\n"
        "➕ `/add` — записать данные за сегодня\n"
        "📊 `/stats` — статистика и инсайты\n"
        "📋 `/history` — история записей\n"
        "⚙️ `/settings` — настройка напоминаний\n"
        "🗑 `/clear` — очистить все данные\n"
        "❓ `/help` — эта справка",
        parse_mode="Markdown",
        reply_markup=main_keyboard()
    )

@bot.message_handler(commands=["add"])
@bot.message_handler(func=lambda m: m.text == "➕ Записать день")
def cmd_add(message):
    uid = message.from_user.id
    db.get_or_create_user(uid, message.from_user.username or message.from_user.first_name)

    today = datetime.now().strftime("%Y-%m-%d")
    if db.entry_exists(uid, today):
        bot.send_message(
            message.chat.id,
            "✅ Запись за сегодня уже существует.\nХочешь перезаписать?",
            reply_markup=InlineKeyboardMarkup().add(
                InlineKeyboardButton("Да, перезаписать", callback_data="overwrite_yes"),
                InlineKeyboardButton("Нет", callback_data="overwrite_no")
            )
        )
        return

    user_states[uid] = {"step": "mood"}
    bot.send_message(
        message.chat.id,
        "🎭 *Шаг 1 из 4*\n\nОцени своё настроение сегодня:\n_(1 — ужасно, 5 — отлично)_",
        parse_mode="Markdown",
        reply_markup=mood_keyboard()
    )

@bot.message_handler(commands=["stats"])
@bot.message_handler(func=lambda m: m.text == "📊 Статистика")
def cmd_stats(message):
    bot.send_message(
        message.chat.id,
        "📊 *Что хочешь узнать?*",
        parse_mode="Markdown",
        reply_markup=stats_keyboard()
    )

@bot.message_handler(commands=["history"])
@bot.message_handler(func=lambda m: m.text == "📋 История")
def cmd_history(message):
    uid = message.from_user.id
    entries = db.get_history(uid, limit=10)
    if not entries:
        bot.send_message(message.chat.id, "📭 Записей пока нет. Начни с /add", reply_markup=main_keyboard())
        return

    text = "📋 *Последние 10 записей:*\n\n"
    for e in entries:
        mood_emoji = ["😞","😐","🙂","😊","🤩"][e["mood"]-1]
        text += (
            f"📅 *{e['date']}*\n"
            f"  Настроение: {mood_emoji} {e['mood']}/5\n"
            f"  Работа/учёба: {e['work_hours']} ч\n"
            f"  Сон: {e['sleep_hours']} ч\n"
        )
        if e.get("comment"):
            text += f"  💬 _{e['comment']}_\n"
        text += "\n"

    bot.send_message(message.chat.id, text, parse_mode="Markdown", reply_markup=main_keyboard())

@bot.message_handler(commands=["settings"])
@bot.message_handler(func=lambda m: m.text == "⚙️ Настройки")
def cmd_settings(message):
    uid = message.from_user.id
    user = db.get_user(uid)
    remind = user["remind_time"] if user and user["remind_time"] else "не задано"
    bot.send_message(
        message.chat.id,
        f"⚙️ *Настройки*\n\nВремя напоминания: *{remind}*\n\nОтправь время в формате `ЧЧ:ММ` (например `20:00`), чтобы изменить.",
        parse_mode="Markdown",
        reply_markup=main_keyboard()
    )
    user_states[uid] = {"step": "set_remind"}

@bot.message_handler(commands=["clear"])
def cmd_clear(message):
    kb = InlineKeyboardMarkup()
    kb.add(
        InlineKeyboardButton("✅ Да, удалить всё", callback_data="clear_yes"),
        InlineKeyboardButton("❌ Отмена", callback_data="clear_no")
    )
    bot.send_message(
        message.chat.id,
        "⚠️ *Внимание!*\n\nЭто удалит *все* твои записи без возможности восстановления.\n\nТы уверен?",
        parse_mode="Markdown",
        reply_markup=kb
    )

# ── Callback обработчики ──────────────────────────────────────────────────────

@bot.callback_query_handler(func=lambda c: c.data.startswith("mood_"))
def cb_mood(call):
    uid = call.from_user.id
    mood = int(call.data.split("_")[1])
    if uid not in user_states:
        user_states[uid] = {}
    user_states[uid]["mood"] = mood
    user_states[uid]["step"] = "work"

    bot.edit_message_text(
        f"✅ Настроение: {['😞','😐','🙂','😊','🤩'][mood-1]} {mood}/5",
        call.message.chat.id, call.message.message_id
    )
    bot.send_message(
        call.message.chat.id,
        "💼 *Шаг 2 из 4*\n\nСколько часов ты потратил на учёбу/работу?",
        parse_mode="Markdown",
        reply_markup=work_keyboard()
    )

@bot.callback_query_handler(func=lambda c: c.data.startswith("work_"))
def cb_work(call):
    uid = call.from_user.id
    val = call.data.split("_")[1]
    if val == "other":
        user_states[uid]["step"] = "work_input"
        bot.edit_message_text("💼 Введи количество часов числом (например: 3 или 1.5):", call.message.chat.id, call.message.message_id)
        return

    user_states[uid]["work"] = float(val)
    user_states[uid]["step"] = "sleep"
    bot.edit_message_text(f"✅ Работа/учёба: {val} ч", call.message.chat.id, call.message.message_id)
    bot.send_message(
        call.message.chat.id,
        "😴 *Шаг 3 из 4*\n\nСколько часов ты спал?",
        parse_mode="Markdown",
        reply_markup=sleep_keyboard()
    )

@bot.callback_query_handler(func=lambda c: c.data.startswith("sleep_"))
def cb_sleep(call):
    uid = call.from_user.id
    val = call.data.split("_")[1]
    if val == "other":
        user_states[uid]["step"] = "sleep_input"
        bot.edit_message_text("😴 Введи количество часов сна числом:", call.message.chat.id, call.message.message_id)
        return

    user_states[uid]["sleep"] = float(val)
    user_states[uid]["step"] = "comment"
    bot.edit_message_text(f"✅ Сон: {val} ч", call.message.chat.id, call.message.message_id)
    bot.send_message(
        call.message.chat.id,
        "💬 *Шаг 4 из 4*\n\nХочешь добавить комментарий к этому дню?",
        parse_mode="Markdown",
        reply_markup=skip_keyboard()
    )

@bot.callback_query_handler(func=lambda c: c.data == "skip_comment")
def cb_skip_comment(call):
    uid = call.from_user.id
    user_states[uid]["comment"] = None
    save_entry(call.message, uid)

@bot.callback_query_handler(func=lambda c: c.data.startswith("stats_"))
def cb_stats(call):
    uid = call.from_user.id
    action = call.data.split("_")[1]

    if action == "week":
        data = analyzer.get_period_stats(uid, days=7)
        text = analyzer.format_stats(data, "неделю")
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="Markdown")

    elif action == "month":
        data = analyzer.get_period_stats(uid, days=30)
        text = analyzer.format_stats(data, "месяц")
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="Markdown")

    elif action == "insights":
        text = analyzer.get_insights(uid)
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="Markdown")

    elif action == "chart":
        bot.answer_callback_query(call.id, "Строю график…")
        img = analyzer.generate_chart(uid)
        if img:
            bot.send_photo(call.message.chat.id, img, caption="📉 График за последние 30 дней")
        else:
            bot.send_message(call.message.chat.id, "📭 Недостаточно данных для графика (нужно минимум 3 записи).")

@bot.callback_query_handler(func=lambda c: c.data in ("clear_yes", "clear_no"))
def cb_clear(call):
    if call.data == "clear_yes":
        db.clear_user_data(call.from_user.id)
        bot.edit_message_text("🗑 Все данные удалены.", call.message.chat.id, call.message.message_id)
    else:
        bot.edit_message_text("❌ Отменено.", call.message.chat.id, call.message.message_id)

@bot.callback_query_handler(func=lambda c: c.data in ("overwrite_yes", "overwrite_no"))
def cb_overwrite(call):
    uid = call.from_user.id
    if call.data == "overwrite_yes":
        today = datetime.now().strftime("%Y-%m-%d")
        db.delete_entry(uid, today)
        user_states[uid] = {"step": "mood"}
        bot.edit_message_text("Хорошо, начнём заново!", call.message.chat.id, call.message.message_id)
        bot.send_message(
            call.message.chat.id,
            "🎭 *Шаг 1 из 4*\n\nОцени своё настроение сегодня:",
            parse_mode="Markdown",
            reply_markup=mood_keyboard()
        )
    else:
        bot.edit_message_text("Окей, оставляем как есть 👍", call.message.chat.id, call.message.message_id)

# ── Текстовый ввод (числа для "Другое" и время напоминания) ──────────────────

@bot.message_handler(func=lambda m: m.from_user.id in user_states and
                     user_states[m.from_user.id].get("step") in ("work_input", "sleep_input", "comment", "set_remind"))
def handle_text_input(message):
    uid = message.from_user.id
    step = user_states[uid].get("step")

    if step == "work_input":
        try:
            val = float(message.text.replace(",", "."))
            user_states[uid]["work"] = val
            user_states[uid]["step"] = "sleep"
            bot.send_message(message.chat.id, f"✅ Работа/учёба: {val} ч")
            bot.send_message(
                message.chat.id,
                "😴 *Шаг 3 из 4*\n\nСколько часов ты спал?",
                parse_mode="Markdown",
                reply_markup=sleep_keyboard()
            )
        except ValueError:
            bot.send_message(message.chat.id, "⚠️ Введи число, например: 3 или 1.5")

    elif step == "sleep_input":
        try:
            val = float(message.text.replace(",", "."))
            user_states[uid]["sleep"] = val
            user_states[uid]["step"] = "comment"
            bot.send_message(message.chat.id, f"✅ Сон: {val} ч")
            bot.send_message(
                message.chat.id,
                "💬 *Шаг 4 из 4*\n\nХочешь добавить комментарий?",
                parse_mode="Markdown",
                reply_markup=skip_keyboard()
            )
        except ValueError:
            bot.send_message(message.chat.id, "⚠️ Введи число, например: 7 или 6.5")

    elif step == "comment":
        user_states[uid]["comment"] = message.text
        save_entry(message, uid)

    elif step == "set_remind":
        try:
            t = datetime.strptime(message.text.strip(), "%H:%M")
            db.set_remind_time(uid, message.text.strip())
            user_states.pop(uid, None)
            bot.send_message(message.chat.id, f"⏰ Напоминание установлено на *{message.text.strip()}*", parse_mode="Markdown", reply_markup=main_keyboard())
        except ValueError:
            bot.send_message(message.chat.id, "⚠️ Неверный формат. Используй ЧЧ:ММ, например: 20:00")

def save_entry(message, uid):
    state = user_states.get(uid, {})
    today = datetime.now().strftime("%Y-%m-%d")
    db.save_entry(
        user_id=uid,
        date=today,
        mood=state.get("mood", 3),
        work_hours=state.get("work", 0),
        sleep_hours=state.get("sleep", 0),
        comment=state.get("comment")
    )
    user_states.pop(uid, None)

    mood = state.get("mood", 3)
    mood_emoji = ["😞","😐","🙂","😊","🤩"][mood-1]
    bot.send_message(
        message.chat.id,
        f"✅ *Запись сохранена!*\n\n"
        f"📅 Дата: {today}\n"
        f"🎭 Настроение: {mood_emoji} {mood}/5\n"
        f"💼 Работа/учёба: {state.get('work', 0)} ч\n"
        f"😴 Сон: {state.get('sleep', 0)} ч\n"
        + (f"💬 Комментарий: _{state.get('comment')}_\n" if state.get("comment") else "") +
        "\nХорошего дня! 🌟",
        parse_mode="Markdown",
        reply_markup=main_keyboard()
    )

# ── Планировщик напоминаний ───────────────────────────────────────────────────

def send_reminders():
    now = datetime.now().strftime("%H:%M")
    users = db.get_users_with_remind(now)
    for user in users:
        try:
            bot.send_message(
                user["telegram_id"],
                "⏰ Привет! Не забудь записать данные за сегодня.\nНажми /add или кнопку «➕ Записать день»",
                reply_markup=main_keyboard()
            )
        except Exception:
            pass

def run_scheduler():
    schedule.every().minute.do(send_reminders)
    while True:
        schedule.run_pending()
        time.sleep(30)

if __name__ == "__main__":
    print("🤖 Бот запускается...")
    db.init_db()
    t = threading.Thread(target=run_scheduler, daemon=True)
    t.start()
    print("✅ Бот запущен!")
    bot.infinity_polling()
