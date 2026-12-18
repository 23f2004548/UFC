export async function api(path, method = "GET", data, csrf) {
  const response = await fetch("/api/" + path, {
    method,
    headers: csrf
      ? { "Content-Type": "application/json", "X-CSRFToken": csrf }
      : {},
    body: data ? JSON.stringify(data) : undefined,
  });
  const value = await response.json().catch(() => null);
  if (!response.ok || !value)
    throw new Error(value?.error || "Service unavailable. Please try again.");
  return value;
}
export function record(r) {
  return (
    [r.wins, r.losses, r.draws].join("–") +
    (r.noContests ? " (" + r.noContests + " NC)" : "")
  );
}
export function filter(rows, term, division) {
  const q = term.trim().toLowerCase();
  return rows.filter(
    (f) =>
      (!division || division === f.division) &&
      [f.name, f.nickname, f.country].some((s) => s.toLowerCase().includes(q)),
  );
}
export function date(day) {
  return new Date(day + "T00:00:00Z").toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
}
export const metrics = [
  ["slpm", "Strikes landed / min", "", 8],
  ["accuracy", "Strike accuracy", "%", 100],
  ["defense", "Strike defense", "%", 100],
  ["takedownDefense", "Takedown defense", "%", 100],
  ["takedownAccuracy", "Takedown accuracy", "%", 100],
  ["pace", "Attempts / min", "", 15],
];
