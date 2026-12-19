const cacheName = "roundbook-v2";
self.addEventListener("install", (e) =>
  e.waitUntil(
    caches
      .open(cacheName)
      .then((c) => c.addAll(["/", "/icon-192.png", "/manifest.webmanifest"])),
  ),
);
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (
    e.request.method !== "GET" ||
    u.origin !== self.location.origin ||
    !(
      u.pathname === "/" ||
      /^\/(assets|data|portraits)\//.test(u.pathname) ||
      u.pathname === "/arena.webp"
    )
  )
    return;
  e.respondWith(
    (async () => {
      const cache = await caches.open(cacheName);
      try {
        const res = await fetch(e.request);
        if (
          res.ok &&
          res.type === "basic" &&
          !res.redirected &&
          !res.headers.get("cache-control")?.includes("no-store")
        )
          await cache.put(e.request, res.clone()).catch(() => {});
        return res;
      } catch {
        return (await cache.match(e.request)) || Response.error();
      }
    })(),
  );
});
