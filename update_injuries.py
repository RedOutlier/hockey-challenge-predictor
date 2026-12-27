
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

URL = "https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/injuries"

request = urllib.request.Request(
    URL,
    headers={"User-Agent": "Mozilla/5.0"}
)

with urllib.request.urlopen(request, timeout=30) as response:
    data = json.load(response)

if data.get("status") != "success":
    raise RuntimeError("ESPN injury feed unsuccessful")

teams = data.get("injuries")

if not isinstance(teams, list) or not teams:
    raise RuntimeError("Injury data missing or incomplete")

players = []

for team in teams:
    team_name = team.get("displayName", "")

    for injury in team.get("injuries", []):
        athlete = injury.get("athlete", {})
        name = athlete.get("displayName", "")

        if not name:
            continue

        players.append({
            "name": name,
            "team": team_name,
            "status": injury.get("status", "Unknown"),
            "date": injury.get("date", ""),
            "description": injury.get("shortComment", ""),
            "details": injury.get("longComment", "")
        })

if not players:
    raise RuntimeError("No valid injury records retrieved")

output = {
    "source": "ESPN",
    "updated": datetime.now(timezone.utc).isoformat(),
    "source_timestamp": data.get("timestamp"),
    "playerCount": len(players),
    "players": players
}

Path("nhl-injuries.json").write_text(
    json.dumps(output, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print(f"Successfully retrieved {len(players)} injury records.")
