import io
from typing import Optional
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime

class Analyzer:
    def __init__(self, db):
        self.db = db

    # ── Статистика за период ─────────────────────────────────────────────────

    def get_period_stats(self, telegram_id: int, days: int) -> dict:
        entries = self.db.get_entries_for_period(telegram_id, days)
        if not entries:
            return {"count": 0}

        moods = [e["mood"] for e in entries]
        works = [e["work_hours"] for e in entries]
        sleeps = [e["sleep_hours"] for e in entries]

        return {
            "count":         len(entries),
            "avg_mood":      round(sum(moods) / len(moods), 2),
            "max_mood":      max(moods),
            "min_mood":      min(moods),
            "avg_work":      round(sum(works) / len(works), 2),
            "avg_sleep":     round(sum(sleeps) / len(sleeps), 2),
            "best_day":      max(entries, key=lambda e: e["mood"])["date"],
            "worst_day":     min(entries, key=lambda e: e["mood"])["date"],
            "entries":       entries,
        }

    def format_stats(self, data: dict, period_name: str) -> str:
        if data.get("count", 0) == 0:
            return f"📭 За {period_name} нет записей.\n\nДобавь первую запись через /add"

        mood_bar = self._mood_bar(data["avg_mood"])
        best = datetime.strptime(data["best_day"], "%Y-%m-%d").strftime("%d.%m")
        worst = datetime.strptime(data["worst_day"], "%Y-%m-%d").strftime("%d.%m")

        return (
            f"📊 *Статистика за {period_name}*\n\n"
            f"📝 Записей: {data['count']}\n\n"
            f"🎭 *Настроение:*\n"
            f"  Среднее: {mood_bar} {data['avg_mood']}/5\n"
            f"  Лучший день: {best} ({data['max_mood']}/5)\n"
            f"  Худший день: {worst} ({data['min_mood']}/5)\n\n"
            f"💼 *Работа/учёба:*\n"
            f"  В среднем: {data['avg_work']} ч/день\n\n"
            f"😴 *Сон:*\n"
            f"  В среднем: {data['avg_sleep']} ч/ночь\n"
        )

    # ── Инсайты ──────────────────────────────────────────────────────────────

    def get_insights(self, telegram_id: int) -> str:
        entries = self.db.get_entries_for_period(telegram_id, 30)
        if len(entries) < 5:
            return "🔍 *Инсайты*\n\nНедостаточно данных (нужно минимум 5 записей за 30 дней).\n\nПродолжай записывать — и я найду закономерности!"

        insights = ["🔍 *Мои инсайты за 30 дней:*\n"]

        # Связь сна и настроения
        sleep_mood = self._correlate(entries, "sleep_hours", "mood")
        if sleep_mood > 0.3:
            insights.append("😴➡️🙂 *Больше сна = лучше настроение.*\nКогда ты спишь дольше, твоё настроение заметно выше.")
        elif sleep_mood < -0.3:
            insights.append("😴➡️😐 *Интересно:* у тебя нет чёткой связи между сном и настроением.")

        # Связь работы и настроения
        work_mood = self._correlate(entries, "work_hours", "mood")
        if work_mood > 0.3:
            insights.append("💼➡️😊 *Активные дни поднимают настроение.*\nКогда ты больше работаешь/учишься, настроение лучше.")
        elif work_mood < -0.3:
            insights.append("💼➡️😞 *Много работы утомляет.*\nВ дни с долгой учёбой/работой настроение ниже. Помни об отдыхе!")

        # Лучший день недели
        weekday_moods: dict = {}
        weekday_names = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        for e in entries:
            wd = datetime.strptime(e["date"], "%Y-%m-%d").weekday()
            weekday_moods.setdefault(wd, []).append(e["mood"])

        if weekday_moods:
            best_wd = max(weekday_moods, key=lambda d: sum(weekday_moods[d]) / len(weekday_moods[d]))
            best_avg = round(sum(weekday_moods[best_wd]) / len(weekday_moods[best_wd]), 1)
            insights.append(f"📅 *Лучший день недели — {weekday_names[best_wd]}!*\nСреднее настроение в этот день: {best_avg}/5")

        # Сравнение сна с нормой (8 часов)
        avg_sleep = sum(e["sleep_hours"] for e in entries) / len(entries)
        if avg_sleep < 6.5:
            insights.append(f"⚠️ *Ты мало спишь!*\nСреднее за месяц: {round(avg_sleep, 1)} ч. Норма — 7–9 часов.")
        elif avg_sleep > 9:
            insights.append(f"💤 *Ты много спишь.*\nСреднее: {round(avg_sleep, 1)} ч. Возможно, стоит скорректировать режим.")

        if len(insights) == 1:
            insights.append("Пока данных маловато для глубоких выводов. Продолжай записывать каждый день!")

        return "\n\n".join(insights)

    # ── График ───────────────────────────────────────────────────────────────

    def generate_chart(self, telegram_id: int) -> Optional[io.BytesIO]:
        entries = self.db.get_entries_for_period(telegram_id, 30)
        if len(entries) < 3:
            return None

        dates = [datetime.strptime(e["date"], "%Y-%m-%d") for e in entries]
        moods = [e["mood"] for e in entries]
        sleeps = [e["sleep_hours"] for e in entries]
        works = [e["work_hours"] for e in entries]

        fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
        fig.patch.set_facecolor("#F8F9FA")

        colors = {"mood": "#1D9E75", "sleep": "#185FA5", "work": "#E8593C"}

        # Настроение
        axes[0].plot(dates, moods, color=colors["mood"], linewidth=2, marker="o", markersize=5)
        axes[0].fill_between(dates, moods, alpha=0.15, color=colors["mood"])
        axes[0].set_ylabel("Настроение", fontsize=10)
        axes[0].set_ylim(0.5, 5.5)
        axes[0].set_yticks([1, 2, 3, 4, 5])
        axes[0].set_yticklabels(["😞", "😐", "🙂", "😊", "🤩"])
        axes[0].grid(axis="y", alpha=0.3)
        axes[0].set_facecolor("#FFFFFF")
        axes[0].spines["top"].set_visible(False)
        axes[0].spines["right"].set_visible(False)

        # Сон
        axes[1].bar(dates, sleeps, color=colors["sleep"], alpha=0.7, width=0.6)
        axes[1].axhline(y=8, color=colors["sleep"], linestyle="--", alpha=0.5, linewidth=1, label="Норма 8 ч")
        axes[1].set_ylabel("Сон (ч)", fontsize=10)
        axes[1].grid(axis="y", alpha=0.3)
        axes[1].set_facecolor("#FFFFFF")
        axes[1].spines["top"].set_visible(False)
        axes[1].spines["right"].set_visible(False)
        axes[1].legend(fontsize=8, framealpha=0.5)

        # Работа/учёба
        axes[2].bar(dates, works, color=colors["work"], alpha=0.7, width=0.6)
        axes[2].set_ylabel("Работа (ч)", fontsize=10)
        axes[2].grid(axis="y", alpha=0.3)
        axes[2].set_facecolor("#FFFFFF")
        axes[2].spines["top"].set_visible(False)
        axes[2].spines["right"].set_visible(False)

        axes[2].xaxis.set_major_formatter(mdates.DateFormatter("%d.%m"))
        axes[2].xaxis.set_major_locator(mdates.WeekdayLocator(interval=1))
        fig.autofmt_xdate(rotation=30)

        fig.suptitle("Дневник продуктивности — последние 30 дней",
                     fontsize=13, fontweight="bold", y=1.01)
        plt.tight_layout()

        buf = io.BytesIO()
        plt.savefig(buf, format="png", dpi=130, bbox_inches="tight",
                    facecolor=fig.get_facecolor())
        buf.seek(0)
        plt.close(fig)
        return buf

    # ── Вспомогательные ──────────────────────────────────────────────────────

    @staticmethod
    def _correlate(entries: list, key1: str, key2: str) -> float:
        """Простой коэффициент корреляции Пирсона."""
        n = len(entries)
        if n < 3:
            return 0.0
        xs = [e[key1] for e in entries]
        ys = [e[key2] for e in entries]
        mx = sum(xs) / n
        my = sum(ys) / n
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        den = (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
        return num / den if den else 0.0

    @staticmethod
    def _mood_bar(avg: float) -> str:
        filled = round(avg)
        return "⬛" * filled + "⬜" * (5 - filled)
