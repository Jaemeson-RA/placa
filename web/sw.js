// Caché sin conexión. Subir VERSION en cada publicación.
const VERSION = 'placa-22';
const SHELL = ['./', 'index.html', 'css/app.css', 'manifest.webmanifest',
  'js/app.js', 'js/core.js', 'js/icons.js', 'js/viewer.js', 'js/atlas.js', 'js/atlasview.js', 'js/practice.js', 'js/tools.js', 'js/slices.js', 'js/extras.js', 'js/i18n.js', 'js/drills.js',
  'vendor/three.module.min.js', 'vendor/OrbitControls.js', 'icons/icon.svg', 'icons/icon-180.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => Promise.allSettled(SHELL.map(u => c.add(u)))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  const heavy = /\/(model|img|fonts|vendor)\/|\.vol$/.test(req.url);
  e.respondWith((async () => {
    const cache = await caches.open(VERSION);
    const hit = await cache.match(req, { ignoreSearch: true });
    if (heavy && hit) return hit;                       // archivos que no cambian: caché primero
    try {
      const res = await fetch(req);
      if (res.ok) cache.put(req, res.clone());
      return res;
    } catch (err) {
      if (hit) return hit;
      if (req.mode === 'navigate') return cache.match('index.html');
      throw err;
    }
  })());
});
