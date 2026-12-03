#!/usr/bin/env python3
"""Verifica vagas no BUK e avisa pelo Telegram quando aparece um horário novo."""
import json
import os
import sys
import urllib.request
from calendar import monthrange
from datetime import datetime
from zoneinfo import ZoneInfo

# --- Configuração -----------------------------------------------------------
STORE_ID = 2100          # Eleven Barbershop
SERVICE_ID = 11092       # Corte degrade ou simples
PROVIDER_ID = 36531       # Filipe Azevedo
MONTHS = os.environ.get("MONTHS", "2026-12").split(",")   # ex: "2026-12,2027-01"
BOOKING_URL = "https://buk.pt/eleven-barbershop"
STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")
TZ = ZoneInfo("Europe/Lisbon")
# ----------------------------------------------------------------------------

DIAS = {"mon": "seg", "tue": "ter", "wed": "qua", "thu": "qui", "fri": "sex", "sat": "sáb", "sun": "dom"}


def post_json(url, payload):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Origin": "https://buk.pt",
                 "User-Agent": "Mozilla/5.0 (vagas-checker)"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def free_slots(month):
    year, mon = map(int, month.split("-"))
    last = monthrange(year, mon)[1]
    data = post_json(f"https://api.buk.pt/stores/{STORE_ID}/availability", {
        "dateInit": f"{year:04d}-{mon:02d}-01T00:00:00Z",
        "dateEnd": f"{year:04d}-{mon:02d}-{last:02d}T23:59:59Z",
        "providers": [PROVIDER_ID],
        "services": [SERVICE_ID],
        "storeId": STORE_ID,
    })
    now = datetime.now(TZ).strftime("%Y-%m-%d %H:%M")
    slots = {}
    for day in data.get("data", []):
        for h in day.get("hours", []):
            if PROVIDER_ID in h.get("providers", [PROVIDER_ID]) and f"{day['day']} {h['start']}" > now:
                slots[f"{day['day']} {h['start']}"] = day.get("dayOfWeek", "")
    return slots


def telegram(text):
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        print("(Telegram não configurado)\n" + text)
        return
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=json.dumps({"chat_id": chat, "text": text, "disable_web_page_preview": True}).encode(),
        headers={"Content-Type": "application/json"},
    )
    urllib.request.urlopen(req, timeout=30).read()


def main():
    current = {}
    for m in MONTHS:
        current.update(free_slots(m.strip()))

    try:
        with open(STATE_FILE) as f:
            previous = set(json.load(f))
    except FileNotFoundError:
        previous = set()

    new = sorted(set(current) - previous)
    print(f"Vagas atuais: {len(current)} | novas: {len(new)}")
    for s in sorted(current):
        print("  ", s)

    if new:
        lines = []
        for s in new:
            d, t = s.split()
            dt = datetime.strptime(d, "%Y-%m-%d")
            lines.append(f"• {DIAS.get(current[s], '')} {dt:%d/%m} às {t}")
        telegram("💈 Vaga com o Filipe Azevedo!\n\n" + "\n".join(lines) + f"\n\nMarca já: {BOOKING_URL}")

    with open(STATE_FILE, "w") as f:
        json.dump(sorted(current), f, indent=1)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # não falhar em silêncio, mas também não spammar
        print("Erro:", e, file=sys.stderr)
        sys.exit(1)
