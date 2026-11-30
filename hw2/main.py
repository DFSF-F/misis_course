# === ВАРИАНТ ===
# ДЗ2 · вариант для: DFSF-F
# Журнал трат из общего чата — как есть. Каждая трата делится поровну
# между её участниками. Компания («все») — все люди из ALIASES.
LOG = """
Полина заплатила 4090.50₽ за экскурсию, на всех
Полина заплатила 8 990.50 за прокат лодки, на всех
kolya — 1 135.91₽, караоке, все кроме Вани
иван заплатил 9 550 ₽ за бензин, на всех
Полина: продукты на рынке 3 257₽, на Юлю, Наташу и Колю
Лёша — 3 220.76, музей, все кроме Вани, Николая
Ваня: уголь и розжиг 5 862, на Полину, Лёшу, Наталью, Колю и Юлию
Леша заплатил 1 890.00 за баню, на всех
Леша: продукты 3791 р, на Юлию и полину
vanya — 3075.50₽, кино, все кроме Леши, вани
Алексей заплатил 1 890₽ за баню, на всех
"""

# Как человека могут написать в журнале (ключ — в нижнем регистре)
# → кто это на самом деле.
ALIASES = {
    "алексей": "Алексей", "лёша": "Алексей", "леша": "Алексей",
    "алексея": "Алексей", "лёшу": "Алексей", "лешу": "Алексей",
    "лёши": "Алексей", "леши": "Алексей", "lyosha": "Алексей",
    "иван": "Иван", "ваня": "Иван", "ивана": "Иван", "ваню": "Иван",
    "вани": "Иван", "vanya": "Иван",
    "наталья": "Наталья", "наташа": "Наталья", "наталью": "Наталья",
    "наташу": "Наталья", "натальи": "Наталья", "наташи": "Наталья",
    "natasha": "Наталья",
    "николай": "Николай", "коля": "Николай", "николая": "Николай",
    "колю": "Николай", "коли": "Николай", "kolya": "Николай",
    "полина": "Полина", "поля": "Полина", "полину": "Полина",
    "полю": "Полина", "полины": "Полина", "поли": "Полина", "polya": "Полина",
    "юлия": "Юлия", "юля": "Юлия", "юлию": "Юлия", "юлю": "Юлия",
    "юлии": "Юлия", "юли": "Юлия", "yulya": "Юлия",
}
# === КОНЕЦ ВАРИАНТА ===

everyone = set(ALIASES.values())


def people(text: str) -> set[str]:
    """Имена из строки журнала превращает в множество настоящих имён."""
    words = text.replace(" и ", ", ").split(", ")
    return {ALIASES[name.lower()] for name in words}


expenses = []
seen = set()
for line in LOG.strip().split("\n"):
    payer = ALIASES[line.split()[0].rstrip(":").lower()]
    digits = "".join(c for c in line if c.isdigit() or c == ".")
    amount = round(float(digits) * 100)
    if (payer, amount) in seen:
        continue
    seen.add((payer, amount))
    if line.endswith("на всех"):
        participants = everyone.copy()
    elif "все кроме" in line:
        participants = everyone - people(line.split("все кроме ")[1])
    else:
        participants = people(line.split(", на ")[1])
    expenses.append((payer, amount, participants))

balances = dict.fromkeys(everyone, 0)
for payer, amount, participants in expenses:
    balances[payer] += amount
    share, extra = divmod(amount, len(participants))
    for name in participants:
        balances[name] -= share
    for name in sorted(participants)[:extra]:
        balances[name] -= 1

print("Баланс каждого (заплатил минус доля):")
for name in sorted(balances):
    print(f"  {name}: {balances[name] / 100:+.2f}")

never_paid = everyone - {payer for payer, _, _ in expenses}
in_all = everyone
for payer, amount, participants in expenses:
    in_all = in_all & participants
print(f"Ни разу не платили: {', '.join(sorted(never_paid)) or 'никого'}")
print(f"Участвовали во всех тратах: {', '.join(sorted(in_all)) or 'никто'}")

print("Переводы:")
transfers = []
debtors = sorted(name for name in balances if balances[name] < 0)
creditors = sorted(name for name in balances if balances[name] > 0)
while debtors and creditors:
    debtor, creditor = debtors[0], creditors[0]
    amount = min(-balances[debtor], balances[creditor])
    transfers.append((debtor, creditor, amount))
    balances[debtor] += amount
    balances[creditor] -= amount
    if balances[debtor] == 0:
        debtors.pop(0)
    if balances[creditor] == 0:
        creditors.pop(0)
for debtor, creditor, amount in transfers:
    print(f"  {debtor} → {creditor}: {amount / 100:.2f}")
print(f"Всего переводов: {len(transfers)}")
