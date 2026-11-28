
// Carey Lee's Hockey Challenge Predictor
// NHL Data Connection — Version 1.0
// Frequency Over Abundance

const NHLData = {
  async load() {
    const response = await fetch(
      "./nhl-stats.json?t=" + Date.now(),
      { cache: "no-store" }
    );

    if (!response.ok) {
      throw new Error("NHL statistics are not available yet.");
    }

    return await response.json();
  },

  scoringFrequency(games) {
    if (!games.length) return 0;

    return games.filter(
      game => Number(game.goals) > 0
    ).length / games.length;
  },

  analyze(player) {
    const games = player.games || [];
    const recent = games.slice(-10);

    const seasonFrequency =
      this.scoringFrequency(games);

    const recentFrequency =
      this.scoringFrequency(recent);

    return {
      name: player.name,
      team: player.team,
      gamesPlayed: games.length,
      scoringGames: games.filter(
        game => Number(game.goals) > 0
      ).length,
      seasonFrequency,
      recentFrequency,
      rankingScore:
        seasonFrequency * 0.8 +
        recentFrequency * 0.2,
      logs: games.map(game => Number(game.goals)),
      recentGames: recent
    };
  },

  async getPlayers() {
    const data = await this.load();

    return data.players
      .map(player => this.analyze(player))
      .sort((a, b) =>
        b.rankingScore - a.rankingScore
      );
  },

  async searchPlayer(name) {
    const players = await this.getPlayers();

    return players.filter(player =>
      player.name.toLowerCase()
        .includes(name.toLowerCase())
    );
  }
};

window.NHLData = NHLData;
