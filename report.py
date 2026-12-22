import argparse
import json
import sqlite3
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MOSCOW = timezone(timedelta(hours=3))
SCHEMA = (ROOT / "schema.sql").read_text(encoding="utf-8")
DAILY = (ROOT / "daily.sql").read_text(encoding="utf-8")
INSERT = {
    "lead": "INSERT INTO leads VALUES (:source, :id, :at, :visit)",
    "visit": "INSERT INTO visits VALUES (:id, :at)",
    "booking": "INSERT INTO bookings VALUES (:id, :source, :lead, :nights, :at)",
    "payment": "INSERT INTO payments VALUES (:id, :booking, :at)",
    "cancel": "INSERT INTO cancellations VALUES (:booking, :at)",
}


def load(db, events):
    db.executescript(SCHEMA)
    with db:
        for event in events:
            at = datetime.fromisoformat(event["at"])
            if at.tzinfo is None:
                raise ValueError("Укажите часовой пояс события")
            row = {"visit": None, **event, "at": at.astimezone(MOSCOW).isoformat()}
            db.execute(INSERT[event["type"]] + " ON CONFLICT DO NOTHING", row)


def summary(db, day):
    return db.execute(DAILY, {"day": day}).fetchone()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("day", type=date.fromisoformat)
    parser.add_argument("--file", type=Path, default=ROOT / "events.json")
    parser.add_argument("--db", default="glamping.db")
    args = parser.parse_args()
    with closing(sqlite3.connect(args.db)) as db:
        load(db, json.loads(args.file.read_text(encoding="utf-8")))
        leads, payments, nights = summary(db, args.day.isoformat())
        print(f"{args.day} МСК")
        print(f"Уникальных заявок: {leads}")
        print(f"Первых предоплат: {payments}")
        print(f"Продано домо-ночей: {nights}")


if __name__ == "__main__":
    main()
