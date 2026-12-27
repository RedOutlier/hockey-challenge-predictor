
const InjuryData = (() => {
  let records = new Map();
  let updated = null;
  let available = false;

  function normalize(name) {
    return String(name || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .replace(/[^a-z0-9]/g, "");
  }

  async function load() {
    available = false;

    try {
      const response = await fetch(
        "./nhl-injuries.json?t=" + Date.now(),
        { cache: "no-store" }
      );

      if (!response.ok) {
        throw new Error("Injury data unavailable");
      }

      const data = await response.json();

      if (!Array.isArray(data.players)) {
        throw new Error("Invalid injury data");
      }

      records = new Map();
      updated = data.updated;

      for (const player of data.players) {
        records.set(normalize(player.name), player);
      }

      const age = Date.now() - Date.parse(updated);

      available = Number.isFinite(age) &&
        age >= 0 && age <= 16 * 60 * 60 * 1000;

      return available;

    } catch (error) {
      console.warn("Injury update:", error.message);
      return false;
    }
  }

  function check(name) {
    const record = records.get(normalize(name));

    if (!available) {
      return {
        level: "unknown",
        label: "⚪ Availability unverified",
        description: "Current injury data unavailable or outdated."
      };
    }

    if (!record) {
      return {
        level: "clear",
        label: "🟢 No reported injury",
        description: "Not listed on the current ESPN injury report."
      };
    }

    const status = String(record.status || "")
      .toLowerCase().trim();

    const out = [
      "out",
      "injured reserve",
      "ir",
      "long-term injured reserve",
      "ltir",
      "out for season",
      "suspended"
    ].includes(status);

    return {
      level: out ? "out" : "warning",
      label: out
        ? "🔴 OUT — Do not select"
        : "🟡 " + (record.status || "Injury concern"),
      description: record.description ||
        record.details || ""
    };
  }

  return {
    load,
    check,
    getUpdated: () => updated,
    isAvailable: () => available
  };
})();
