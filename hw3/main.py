# === ВАРИАНТ ===
# ДЗ3 · вариант для: DFSF-F
# Логи — в папке hw3/logs/ (их создал hw_variant.py). Файл <сервер>.log пишет сервер <сервер>.
# SERVER_TIMEZONES: сервер -> часовой пояс, где он стоит (имя для zoneinfo.ZoneInfo).
# Время в строке без пояса (без Z и без +03:00) — местное время сервера в этом поясе.
SERVER_TIMEZONES = {
    "billing": "Asia/Tokyo",
    "cache": "Europe/Paris",
    "metrics": "Europe/Athens",
    "notify": "Europe/Lisbon",
    "payments": "Europe/Berlin",
}
# === КОНЕЦ ВАРИАНТА ===

import json
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

script_folder = Path(__file__).resolve().parent
known_levels = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
moscow = ZoneInfo("Europe/Moscow")


def read_log(path: Path) -> str:
    """Читает файл лога: с BOM, в utf-8 или в cp1251."""
    data = path.read_bytes()
    if data.startswith(b"\xef\xbb\xbf"):
        return data.decode("utf-8-sig")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("cp1251")


def parse_line(line: str) -> tuple[datetime, str, str]:
    """Разбирает строку 'время | уровень | сообщение'."""
    parts = line.strip().split(" | ", maxsplit=2)
    if len(parts) != 3:
        raise ValueError(f"ожидал 3 части через ' | ', а тут {len(parts)}")
    moment_text, level, message = parts
    if level not in known_levels:
        raise ValueError(f"неизвестный уровень {level!r}")
    moment = datetime.fromisoformat(moment_text)
    if not message:
        raise ValueError("нет сообщения")
    return moment, level, message


records = []
bad_lines = []
for path in sorted((script_folder / "logs").glob("*.log")):
    zone = ZoneInfo(SERVER_TIMEZONES[path.stem])
    previous = None
    fold = 0
    for number, line in enumerate(read_log(path).splitlines(), start=1):
        if not line.strip():
            continue
        try:
            moment, level, message = parse_line(line)
        except ValueError as e:
            bad_lines.append(
                {"file": path.name, "line_no": number, "reason": str(e)}
            )
            continue
        if moment.tzinfo is None:
            if previous is not None and moment < previous:
                fold = 1
            previous = moment
            moment = moment.replace(fold=fold, tzinfo=zone)
        records.append((moment.astimezone(UTC), level, message))

records.sort()

levels = dict.fromkeys(known_levels, 0)
hours = {f"{hour:02d}": 0 for hour in range(24)}
templates = {}
for moment, level, message in records:
    levels[level] += 1
    if level == "ERROR":
        hour = moment.astimezone(moscow).hour
        hours[f"{hour:02d}"] += 1
        template = re.sub(r"\d+", "<N>", message)
        templates[template] = templates.get(template, 0) + 1

top_errors = sorted(templates.items(), key=lambda pair: (-pair[1], pair[0]))[
    :5
]

moments = [record[0] for record in records]
gap_start = gap_end = moments[0]
gap_seconds = 0
for earlier, later in zip(moments, moments[1:]):
    seconds = int((later - earlier).total_seconds())
    if seconds > gap_seconds:
        gap_start, gap_end, gap_seconds = earlier, later, seconds

report = {
    "levels": levels,
    "errors_by_hour_msk": hours,
    "top_errors": [[template, count] for template, count in top_errors],
    "longest_gap": {
        "start": gap_start.astimezone(moscow).isoformat(),
        "end": gap_end.astimezone(moscow).isoformat(),
        "seconds": gap_seconds,
    },
    "bad_lines": bad_lines,
}
with open(script_folder / "report.json", "w", encoding="utf-8") as file:
    json.dump(report, file, ensure_ascii=False, indent=2)

pattern = "%d.%m.%Y %H:%M:%S"
start = gap_start.astimezone(moscow).strftime(pattern)
end = gap_end.astimezone(moscow).strftime(pattern)
duration = timedelta(seconds=gap_seconds)
text = [
    "ЧТО СЛУЧИЛОСЬ",
    f"С {start} по {end} (московское время) "
    "ни один сервер не написал ни строчки.",
    f"Это самый длинный простой: {duration} ({gap_seconds} с).",
    "Скорее всего, в это время сервис лежал.",
]
if top_errors:
    template, count = top_errors[0]
    text.append(f"Самая частая ошибка: {template}. Таких ошибок: {count}.")

text += ["", "УРОВНИ"]
for level in known_levels:
    text.append(f"  {level:<10}{levels[level]}")

text += ["", "ОШИБКИ (ERROR) ПО ЧАСАМ ПО МОСКВЕ"]
for hour, count in hours.items():
    if count:
        text.append(f"  {hour}:00-{hour}:59  {count}")

text += ["", "ТОП ОШИБОК (числа в сообщениях заменены на <N>)"]
for template, count in top_errors:
    text.append(f"  {count:>4}  {template}")

text += ["", "БИТЫЕ СТРОКИ"]
for bad_line in bad_lines:
    text.append(
        f"  {bad_line['file']}:{bad_line['line_no']}: {bad_line['reason']}"
    )

(script_folder / "report.txt").write_text(
    "\n".join(text) + "\n", encoding="utf-8"
)
print(f"Разобрано строк: {len(records)}, битых: {len(bad_lines)}")
