const cacheName = "roundbook-offline-v1";
self.addEventListener("install", (event) =>
  event.waitUntil(
    caches
      .open(cacheName)
      .then((c) => c.addAll(["/offline.html", "/icon192.png"])),
  ),
);
self.addEventListener("fetch", (event) => {
  const r = event.request;
  if (
    r.mode === "navigate" &&
    r.method === "GET" &&
    !new URL(r.url).pathname.startsWith("/api/")
  )
    event.respondWith(fetch(r).catch(() => caches.match("/offline.html")));
});
