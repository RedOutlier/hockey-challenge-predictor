
import requests
import json
import time
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor

BASE = "https://api-web.nhle.com/v1"

def get_data(path):
    for attempt in range(3):
        try:
            response = requests.get(
                BASE + path,
                timeout=30,
                headers={"User-Agent": "HockeyPredictor/1.0"}
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)

def get_season():
    now = datetime.now(timezone.utc)
    year = now.year if now.month >= 9 else now.year - 1
    return f"{year}{year + 1}"

def get_teams():
    data = get_data("/standings/now")
    return sorted({
        team["teamAbbrev"]["default"]
        for team in data["standings"]
    })

def get_roster(team):
    data = get_data(f"/roster/{team}/current")
    players = []

    for position in ["forwards", "defensemen"]:
        for player in data.get(position, []):
            players.append({
                "id": player["id"],
                "name": (
                    player["firstName"]["default"] + " " +
                    player["lastName"]["default"]
                ),
                "team": team,
                "position": player.get("positionCode", ""),
                "headshot": player.get("headshot", "")
            })

    return players

def get_game_log(player):
    season = get_season()

    data = get_data(
        f"/player/{player['id']}/game-log/{season}/2"
    )

    games = []

    for game in data.get("gameLog", []):
        games.append({
            "date": game["gameDate"],
            "opponent": game.get("opponentAbbrev", ""),
            "goals": game.get("goals", 0),
            "shots": game.get("shots", 0),
            "iceTime": game.get("toi", ""),
            "powerPlayGoals": game.get("powerPlayGoals", 0)
        })

    games.sort(key=lambda game: game["date"])

    if not games:
        return None

    scoring_games = sum(
        game["goals"] > 0 for game in games
    )

    recent = games[-10:]

    season_frequency = scoring_games / len(games)

    recent_frequency = sum(
        game["goals"] > 0 for game in recent
    ) / len(recent)

    player.update({
        "games": games,
        "gamesPlayed": len(games),
        "scoringGames": scoring_games,
        "totalGoals": sum(g["goals"] for g in games),
        "seasonFrequency": season_frequency,
        "recentFrequency": recent_frequency,
        "rankingScore": (
            season_frequency * 0.8 +
            recent_frequency * 0.2
        )
    })

    return player

def main():
    print("Retrieving NHL teams...")
    teams = get_teams()
    roster = {}

    for team in teams:
        print(f"Retrieving roster: {team}")
        for player in get_roster(team):
            roster[player["id"]] = player

    print(f"Retrieving {len(roster)} player game logs...")

    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(
            executor.map(get_game_log, roster.values())
        )

    players = [p for p in results if p is not None]

    if not players:
        raise RuntimeError("No player statistics retrieved.")

    players.sort(
        key=lambda p: p["rankingScore"],
        reverse=True
    )

    output = {
        "updated": datetime.now(timezone.utc).isoformat(),
        "season": get_season(),
        "playerCount": len(players),
        "players": players
    }

    with open("nhl-stats.json", "w", encoding="utf-8") as file:
        json.dump(output, file, ensure_ascii=False)

    print(f"Successfully saved {len(players)} players.")

if __name__ == "__main__":
    main()
