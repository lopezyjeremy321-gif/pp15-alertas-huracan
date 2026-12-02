// PP15 · service worker del tablero: guarda la página y sus recursos para abrirla sin conexión.
// HTML: primero la red y, si falla, la copia guardada. Recursos: primero la copia guardada. La lista la escribe build_site.py.
"use strict";
const VERSION = "pp15-01bcfa545ffe";
const PRECARGA = ["/", "/hurricane-alerts/", "/es/", "/es/alertas-huracan/", "/site.css", "/alerta.js", "/favicon.svg", "/manifest.webmanifest", "/fonts/Mulish-400.woff2", "/fonts/Mulish-700.woff2", "/fonts/SairaCondensed-700.woff2", "/fonts/SplineSansMono-400.woff2"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(VERSION).then((c) => c.addAll(PRECARGA)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== VERSION).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== self.location.origin) return;
  if (req.mode === "navigate") {
    e.respondWith(fetch(req).then((r) => { const copia = r.clone(); caches.open(VERSION).then((c) => c.put(req, copia)); return r; })
      .catch(() => caches.match(req).then((r) => r || caches.match("/"))));
    return;
  }
  e.respondWith(caches.match(req).then((r) => r || fetch(req)));
});
