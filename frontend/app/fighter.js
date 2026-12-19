export async function api(path, method = "GET", data, csrf) {
  if (import.meta.env.VITE_PUBLIC_ARCHIVE === "1")
    return (await import("./publicArchive")).publicArchive(path, method, data);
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
export function date(day) {
  return new Date(day + "T00:00:00Z").toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
}
export function score(f) {
  return [f.W, f.L, f.D].join("–") + (f.NC ? " · " + f.NC + " NC" : "");
}
export function duration(t) {
  return t == null
    ? "—"
    : Math.floor(t / 60) + ":" + String(t % 60).padStart(2, "0");
}
export function winner(b) {
  const i = b.outcomes.indexOf("W");
  return i < 0 ? (b.outcomes[0] === "D" ? "Draw" : "No contest") : b.names[i];
}
export const divisions = [
  "Heavyweight",
  "Light Heavyweight",
  "Middleweight",
  "Welterweight",
  "Lightweight",
  "Featherweight",
  "Bantamweight",
  "Flyweight",
  "Women's Featherweight",
  "Women's Bantamweight",
  "Women's Flyweight",
  "Women's Strawweight",
  "Open Weight",
  "Catch Weight",
];
export const rates = {
  accuracy: "Strike accuracy",
  defense: "Strike defense",
  tdAccuracy: "Takedown accuracy",
  tdDefense: "Takedown defense",
};
