# === ВАРИАНТ ===
# ДЗ1 · вариант для: DFSF-F
# Календарь вашей планеты. Годы считаются с нулевого.
#
# Високосность: год високосный, если делится на LEAP_A, кроме тех,
# что делятся на LEAP_B, но делящиеся на LEAP_C — снова високосные.
LEAP_A = 6
LEAP_B = 138
LEAP_C = 690

# Месяцы по порядку: (название, дней в обычный год, дней в високосный год).
# Пользователь вводит номер месяца, первый месяц — номер 1.
MONTHS = [
    ("Пуний", 20, 22),
    ("БИВЕРА", 35, 35),
    ("Дозолер", 32, 32),
    ("Новогезора", 37, 37),
    ("сируй", 26, 26),
    ("  Мисирь  ", 35, 35),
    ("Кежун", 23, 23),
    ("Генуна", 37, 37),
    ("Тожипора", 23, 23),
    ("Куралар", 26, 26),
    ("Думошонь", 21, 21),
    ("Шузидарь", 37, 37),
    ("Мевударь", 36, 36),
]

# Дни недели по порядку. Сколько названий — столько дней в неделе.
WEEKDAYS = [
    "Ророла", "Гоник", "Зилоник", "Зулод", "Зукож",
]

# Каким днём недели было 1-е число первого месяца года 0:
# индекс в списке WEEKDAYS (считая с нуля).
FIRST_WEEKDAY = 0

# Проверьте себя:
#   год 2070 — високосный, в нём 390 дней;
#   год 1656 — не високосный, в нём 388 дней;
#   1-е число месяца №7 в 2054 году — Зукож.
# === КОНЕЦ ВАРИАНТА ===

year = int(input("Введите год: "))
if year < 0:
    print("Такого года нет: на этой планете годы считаются с нулевого.")
else:
    is_leap = year % LEAP_A == 0 and (year % LEAP_B != 0 or year % LEAP_C == 0)

    days_in_year = 0
    for name, days, leap_days in MONTHS:
        days_in_year += leap_days if is_leap else days

    if is_leap:
        print(f"Год {year} високосный, дней в году {days_in_year}.")
    else:
        print(f"Год {year} не високосный, дней в году {days_in_year}.")

    month_number = int(input("Введите номер месяца: "))
    if month_number < 1 or month_number > len(MONTHS):
        print("Такого месяца нет.")
    else:
        days_before = 0
        for past_year in range(year):
            past_leap = past_year % LEAP_A == 0 and (
                past_year % LEAP_B != 0 or past_year % LEAP_C == 0
            )
            for name, days, leap_days in MONTHS:
                days_before += leap_days if past_leap else days
        for name, days, leap_days in MONTHS[: month_number - 1]:
            days_before += leap_days if is_leap else days

        name, days, leap_days = MONTHS[month_number - 1]
        days_in_month = leap_days if is_leap else days
        first_weekday = (FIRST_WEEKDAY + days_before) % len(WEEKDAYS)

        title = f"{name.strip().capitalize()} {year}"
        print(title.center(len(WEEKDAYS) * 4 - 1).rstrip())
        print(" ".join(weekday[:3] for weekday in WEEKDAYS))
        cells = [""] * first_weekday
        cells += list(range(1, days_in_month + 1))
        for start in range(0, len(cells), len(WEEKDAYS)):
            week = cells[start : start + len(WEEKDAYS)]
            print(" ".join(f"{cell:>3}" for cell in week))
