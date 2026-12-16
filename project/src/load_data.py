import csv
from datetime import datetime
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
ACTIVITIES = ["Running", "Chasing", "Climbing", "Eating", "Foraging"]


def load_data():
    rows = []
    with (PROJECT / "data/source.csv").open(encoding="utf-8-sig", newline="") as file:
        for record in csv.DictReader(file):
            height = record["Above Ground Sighter Measurement"].strip()
            if height.isdigit():
                height = int(height)
            else:
                height = None

            eating = record["Eating"].lower() == "true"
            foraging = record["Foraging"].lower() == "true"
            row = {
                "date": datetime.strptime(record["Date"], "%m%d%Y").date(),
                "shift": record["Shift"],
                "color": record["Primary Fur Color"] or "Не указан",
                "x": float(record["X"]),
                "y": float(record["Y"]),
                "height": height,
                "indifferent": record["Indifferent"].lower() == "true",
                "food": eating or foraging,
                "activities": 0,
            }
            for activity in ACTIVITIES:
                if record[activity].lower() == "true":
                    row["activities"] += 1
            rows.append(row)
    return rows
