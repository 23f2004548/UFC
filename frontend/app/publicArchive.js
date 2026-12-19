const cache = new Map();
const origin = "https://raw.githubusercontent.com/23f2004548/UFC/";
const hosted = import.meta.env.VITE_CLOUD === "1";
let prefix = "/data/";
async function unpack(url, timeout = 10000) {
  const response = await fetch(url, { signal: AbortSignal.timeout(timeout) });
  if (!response.ok)
    throw new Error("Statistics unavailable. Reload to try again.");
  return new Response(
    response.body.pipeThrough(new DecompressionStream("gzip")),
  ).json();
}
// Select one immutable release per page load so every view uses the same archive.
async function chooseRelease() {
  if (!hosted) return;
  try {
    const r = await fetch(origin + "main/backend/archive/release.txt", {
      signal: AbortSignal.timeout(1800),
    });
    if (!r.ok) return;
    const sha = (await r.text()).trim();
    if (!/^[0-9a-f]{40}$/.test(sha) || sha === import.meta.env.VITE_BUNDLED_SHA)
      return;
    const data = await unpack(origin + sha + "/overview.bin", 4000);
    if (
      !data.events?.length ||
      !data.roster?.length ||
      data.coverage.bouts < 9048
    )
      return;
    prefix = origin + sha + "/";
    cache.set("overview", data);
  } catch {
    /* The validated bundled release is always available. */
  }
}
const ready = chooseRelease();
async function read(name) {
  await ready;
  if (cache.has(name)) return cache.get(name);
  const value = await unpack(prefix + name + ".bin");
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
let cloud = false;
let hidden = [];
export async function publicArchive(path, method, payload) {
  if (path === "editorial" || path.startsWith("admin/")) {
    if (!hosted) return { edits: {} };
    const response = await fetch("/api/" + path, {
      method,
      headers: { "Content-Type": "application/json", "X-Roundbook": "1" },
      body: payload ? JSON.stringify(payload) : undefined,
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Update failed.");
    return result;
  }
  if (
    hosted &&
    (path === "session" || (cloud && path.startsWith("favorites/")))
  ) {
    const r = await fetch("/api/" + path, {
      method,
      headers: { "X-Roundbook": "1" },
    });
    if (!r.ok) throw new Error("Account service unavailable. Please retry.");
    const state = await r.json();
    cloud = !!state.user;
    hidden = state.hidden;
    if (cloud) return state;
  }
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
    return {
      hidden,
      user: { username: "My fighters", signIn: hosted, local: true, favorites },
    };
  }
  const [uri, query] = path.split("?");
  const [, kind, id] = uri.split("/");
  if (
    ![
      "overview",
      "atlas",
      "explore",
      "leaders",
      "fight",
      "fighters",
      "events",
    ].includes(kind)
  )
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
