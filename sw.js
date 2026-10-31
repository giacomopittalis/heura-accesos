// Service worker de Heura Accesos: guarda los ficheros de la app para que funcione sin conexión.
// No guarda datos personales: esos están cifrados en IndexedDB.
// IMPORTANTE: al publicar cambios en index.html, sube el número de VERSION para que las tablets se actualicen.
const VERSION = 'heura-accesos-v1.2.0';
const FICHEROS = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FICHEROS.map(u => new Request(u, { cache: 'reload' })))));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// La app pide activar la versión nueva cuando el usuario pulsa "Actualizar".
self.addEventListener('message', e => { if (e.data === 'activar') self.skipWaiting(); });

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) return;
  e.respondWith((async () => {
    const enCache = await caches.match(req, { ignoreSearch: true });
    if (enCache) return enCache;
    if (req.mode === 'navigate') {
      const inicio = await caches.match('./index.html');
      if (inicio) return inicio;
    }
    return fetch(req);
  })());
});
