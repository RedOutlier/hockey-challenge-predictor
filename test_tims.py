import requests
import json
from datetime import datetime
from zoneinfo import ZoneInfo

URL = "https://www.timnhlassist.com/__data.json"

response = requests.get(URL, timeout=30)
response.raise_for_status()
data = response.json()

today = datetime.now(ZoneInfo("America/Toronto")).date().isoformat()

picks = {"1": [], "2": [], "3": []}
seen = set()

for node in data.get("nodes", []):
    if not isinstance(node, dict):
        continue

    records = node.get("data", [])

    if not isinstance(records, list):
        continue

    for record in records:
        if not isinstance(record, dict):
            continue

        if "player_name" not in record:
            continue

        def get_value(key):
            index = record.get(key)
            if type(index) is int and 0 <= index < len(records):
                return records[index]
            return None

        name = get_value("player_name")
        player_id = get_value("player_id")
        team = get_value("tri_code")
        category = str(get_value("pick_number"))
        round_time = get_value("round_time")

        if isinstance(round_time, list) and len(round_time) > 1:
            round_time = round_time[1]

        if not isinstance(round_time, str):
            continue

        try:
            round_date = datetime.fromisoformat(
                round_time.replace("Z", "+00:00")
            ).astimezone(
                ZoneInfo("America/Toronto")
            ).date().isoformat()
        except ValueError:
            continue

        if round_date != today:
            continue

        if category not in picks or not name or not player_id:
            continue

        key = (category, player_id)

        if key in seen:
            continue

        seen.add(key)

        picks[category].append({
            "name": name,
            "player_id": player_id,
            "team": team,
            "round_time": round_time
        })

for category, players in picks.items():
    print(f"Pick #{category}: {len(players)} players")
    for player in players:
        print(player["name"])
print("\n--- DIAGNOSTICS ---")
print("Today's date:", today)
print("Total nodes:", len(data.get("nodes", [])))
print("Pick counts:", {k: len(v) for k, v in picks.items()})
if not all(picks.values()):
    raise RuntimeError("Today's three categories are not fully available.")

output = {
    "date": today,
    "picks": picks
}

with open("daily-picks.json", "w", encoding="utf-8") as file:
    json.dump(output, file, indent=2, ensure_ascii=False)

print("SUCCESS: Daily selections saved.")
