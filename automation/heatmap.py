"""Private, plain-text Telegram heatmap. No upload or remote data source."""
from datetime import date

_CELLS = ("▫️", "🟢", "🟩", "✅")
_OUTSIDE_WINDOW = "◻️"
_WEEKS_PER_PANEL = 14
_WEEKDAYS = ("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su")


def _mark(count):
    return _CELLS[0 if count == 0 else 1 if count == 1 else 2 if count <= 3 else 3]


def format_heatmap(activity, lang="en"):
    """Render aligned calendar-week panels sized for a mobile Telegram chat."""
    days = list(activity["days"].items())
    first, last = (date.fromisoformat(days[i][0]) for i in (0, -1))
    cells = [
        *([None] * first.weekday()),
        *days,
        *([None] * (6 - last.weekday())),
    ]
    weeks = [cells[i:i + 7] for i in range(0, len(cells), 7)]
    active = sum(count > 0 for _, count in days)
    modules = activity["modules"]
    completed = sum(row["completed"] for row in modules.values())
    total = sum(row["total"] for row in modules.values())
    bn = lang == "bn"
    lines = [
        "পড়াশোনার heatmap · ব্যক্তিগত" if bn else "Learning heatmap · Private",
        f"{first:%d %b %Y} – {last:%d %b %Y} · Asia/Dhaka",
        f"পড়ার রেকর্ড থাকা দিন: {active}" if bn else f"Days with recorded activity: {active}",
        "▫️ 0   🟢 1   🟩 2–3   ✅ 4+   ◻️ সময়সীমার বাইরে" if bn else "▫️ 0   🟢 1   🟩 2–3   ✅ 4+   ◻️ outside the window",
    ]
    for offset in range(0, len(weeks), _WEEKS_PER_PANEL):
        panel = weeks[offset:offset + _WEEKS_PER_PANEL]
        dates = [date.fromisoformat(cell[0]) for week in panel for cell in week if cell]
        lines.extend(("", f"{dates[0]:%d %b} – {dates[-1]:%d %b} {dates[-1]:%Y}"))
        lines.extend(
            label + " " + "".join(
                _OUTSIDE_WINDOW if week[i] is None else _mark(week[i][1])
                for week in panel
            )
            for i, label in enumerate(_WEEKDAYS)
        )
    lines.extend(("", f"সম্পন্ন টপিক: {completed}/{total}" if bn else f"Topics completed: {completed}/{total}"))
    lines.extend(
        f"• {module.replace('-', ' ').title()}: {row['completed']}/{row['total']}"
        for module, row in modules.items()
    )
    lines.extend(("", "পড়েছ? রেকর্ড করতে /heatmap log বা /heatmap log TOPIC লিখো।" if bn else "Studied? Use /heatmap log (or /heatmap log TOPIC) to record it."))
    return "\n".join(lines)
