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

from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

script_folder = Path(__file__).resolve().parent
known_levels = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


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

print(f"Разобрано строк: {len(records)}, битых: {len(bad_lines)}")
for bad_line in bad_lines:
    print(f"  {bad_line['file']}:{bad_line['line_no']}: {bad_line['reason']}")
