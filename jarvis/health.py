import json
from pathlib import Path

HEALTH_FILE = Path.home() / ".jarvis_health.json"

DEFAULT = {
    "steps":      {"value": 8432,  "goal": 10000, "unit": "Schritte", "color": "#0077cc"},
    "heart_rate": {"value": 72,    "goal": 100,   "unit": "bpm",      "color": "#cc2244"},
    "sleep":      {"value": 7.2,   "goal": 8.0,   "unit": "Std",      "color": "#6633cc"},
    "calories":   {"value": 1840,  "goal": 2200,  "unit": "kcal",     "color": "#cc6600"},
    "water":      {"value": 1.8,   "goal": 2.5,   "unit": "Liter",    "color": "#00aacc"},
    "weight":     {"value": 75.5,  "goal": 80.0,  "unit": "kg",       "color": "#226633"},
}

LABELS = {
    "steps": "Schritte",
    "heart_rate": "Herzrate",
    "sleep": "Schlaf",
    "calories": "Kalorien",
    "water": "Wasser",
    "weight": "Gewicht",
}


def load() -> dict:
    if HEALTH_FILE.exists():
        try:
            with open(HEALTH_FILE) as f:
                data = json.load(f)
                # Merge missing keys from DEFAULT
                for k, v in DEFAULT.items():
                    if k not in data:
                        data[k] = v
                return data
        except Exception:
            pass
    return {k: v.copy() for k, v in DEFAULT.items()}


def save(data: dict):
    with open(HEALTH_FILE, "w") as f:
        json.dump(data, f, indent=2)


def summary(data: dict) -> str:
    lines = ["Aktuelle Gesundheitsdaten:"]
    for key, meta in data.items():
        label = LABELS.get(key, key)
        val = meta.get("value", 0)
        goal = meta.get("goal", 0)
        unit = meta.get("unit", "")
        pct = int(val / goal * 100) if goal else 0
        lines.append(f"  {label}: {val} {unit} ({pct}% des Tagesziels)")
    return "\n".join(lines)
