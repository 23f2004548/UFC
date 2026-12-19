const cache = new Map();
async function read(name) {
  if (cache.has(name)) return cache.get(name);
  const response = await fetch("/data/" + name + ".bin");
  if (!response.ok)
    throw new Error("Statistics unavailable. Reload to try again.");
  const value = await new Response(
    response.body.pipeThrough(new DecompressionStream("gzip")),
  ).json();
  if (cache.size > 7) cache.delete(cache.keys().next().value);
  cache.set(name, value);
  return value;
}
const normalize = (s) =>
  s
    .normalize("NFKD")
    .toLowerCase()
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, " ")
    .trim();
let favorites = [];
try {
  favorites = JSON.parse(localStorage.getItem("roundbook-stars") || "[]");
} catch {}
export async function publicArchive(path, method) {
  if(path === "editorial")return {edits:{}};
  if (path === "session" || path.startsWith("favorites/")) {
    const id = path.split("/")[1];
    if (id) {
      favorites =
        method === "PUT"
          ? [...new Set([...favorites, id])]
          : favorites.filter((f) => f !== id);
      try {
        localStorage.setItem("roundbook-stars", JSON.stringify(favorites));
      } catch {}
    }
    return { user: { username: "My fighters", local: true, favorites } };
  }
  const [uri, query] = path.split("?");
  const [, kind, id] = uri.split("/");
  if (!["atlas", "overview", "leaders", "fight", "fighters", "events"].includes(kind))
    throw new Error("Unavailable in this edition");
  if (id) {
    const bucket = [...id].reduce((a, c) => a + c.charCodeAt(0), 0) % 32;
    const group = await read(kind + "-" + bucket);
    if (!Object.hasOwn(group, id)) throw new Error("Archive entry not found");
    return group[id];
  }
  const data = await read(kind);
  if (!data.items) return data;
  const params = new URLSearchParams(query),
    term = normalize(params.get("q") || ""),
    year = params.get("year"),
    weight = params.get("division"),
    page = Number(params.get("page") || 1);
  const hits = data.items.filter(
    (f) =>
      normalize(
        [f.name, f.location, f.bio?.nickname, f.names].join(" "),
      ).includes(term) &&
      f.filters.some(
        ([y, d]) => (!year || y === year) && (!weight || weight === d),
      ),
  );
  return {
    coverage: data.coverage,
    total: hits.length,
    page,
    items: hits.slice((page - 1) * 20, page * 20),
  };
}
