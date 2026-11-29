import requests

URL = "https://www.timnhlassist.com/__data.json"

response = requests.get(URL, timeout=30)
response.raise_for_status()
data = response.json()

print("SUCCESS: Hockey data retrieved.")

for node in data.get("nodes", []):
    if not isinstance(node, dict):
        continue

    records = node.get("data", [])

    if not isinstance(records, list):
        continue

    for record in records:
        if not isinstance(record, dict):
            continue

        if "player_name" in record:
            print("PLAYER RECORD:", record)

            for key in [
                "player_name",
                "player_id",
                "team_id",
                "round_time",
                "pick_number"
            ]:
                index = record.get(key)

                if isinstance(index, int) and 0 <= index < len(records):
                    print(key, ":", records[index])

            print("--------------------")
