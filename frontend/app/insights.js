export function leaders(rows, titles) {
  const belts = new Map();
  for (const { winner, belt } of titles)
    if (winner && belt !== "BMF")
      belts.set(winner, (belts.get(winner) || 0) + 1);
  return rows
    .map((r) => {
      const crowns = belts.get(r.id) || 0;
      return { ...r, crowns, points: r.wins * 2 + r.ko + r.sub + crowns * 5 };
    })
    .sort(
      (a, b) =>
        b.points - a.points ||
        b.crowns - a.crowns ||
        a.name.localeCompare(b.name),
    );
}
export function neighbors(rows, id) {
  const pool = rows.filter((r) => r.measured >= 5 && r.bouts === r.measured);
  const target = pool.find((r) => r.id === id);
  if (!target) return [];
  const features = ["sig", "td", "kd", "ko", "sub"];
  const scales = features.map((k) => {
    const values = pool.map((r) => r[k] / r.bouts);
    const mean = values.reduce((a, b) => a + b, 0) / pool.length;
    return (
      Math.sqrt(
        values.reduce((s, x) => s + (x - mean) ** 2, 0) / pool.length,
      ) || 1
    );
  });
  return pool
    .filter((r) => r !== target)
    .map((r) => ({
      ...r,
      distance: Math.hypot(
        ...features.map(
          (k, i) => (r[k] / r.bouts - target[k] / target.bouts) / scales[i],
        ),
      ),
    }))
    .sort((a, b) => a.distance - b.distance)
    .slice(0, 8);
}
export function answer(question, rows) {
  const clean = (s) =>
    s
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9]+/g, " ")
      .trim();
  const q = " " + clean(question) + " ";
  const metric = [
    ["sub", "submissions?"],
    ["ko", "knockouts?|kos?"],
    ["td", "takedowns?"],
    ["sig", "strikes?"],
    ["crowns", "titles?"],
    ["bouts", "fights?|bouts?"],
    ["wins", "wins?"],
  ].find(([, re]) => new RegExp(" (" + re + ") ").test(q));
  const found = rows.filter((r) => q.includes(" " + clean(r.name) + " "));
  if (!metric || (!found.length && !q.includes(" most ")))
    return "Try “Who has the most submissions?” or “How many wins does Max Holloway have?”";
  const k = metric[0];
  const best = Math.max(...rows.map((r) => r[k]));
  return (found.length ? found : rows.filter((r) => r[k] === best))
    .map(
      (r) =>
        r.name +
        " · " +
        r[k] +
        " " +
        ({
          sub: "submission wins",
          ko: "KO/TKO wins",
          td: "recorded takedowns",
          sig: "recorded significant strikes",
          crowns: "title wins",
        }[k] || k),
    )
    .join(" / ");
}
