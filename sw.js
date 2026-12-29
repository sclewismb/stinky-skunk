// Lets the game open with no internet after the first visit.
// CHANGE THE NUMBER every time the game is published: that is how an
// already-open game notices there is a new version.
const CACHE = 'stinky-skunk-v17';
// The big camera files are saved the first time the camera is used, and kept between versions. Change this number only if they change.
const CAMERA = 'stinky-skunk-camera-1';
const FILES = ['./', 'manifest.webmanifest', 'fonts/lilita-one.woff2', 'lib/three.min.js', 'skunk3d.js', 'props3d.js', 'blocks3d.js', 'copycat.js',
  'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-maskable-512.png', 'icons/apple-touch-icon.png'];

self.addEventListener('install', e => {
  // 'reload' skips the browser's own copy (GitHub Pages lets it keep one for 10 minutes).
  e.waitUntil(caches.open(CACHE)
    .then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' }))))
    .then(() => self.skipWaiting()));
});

// Only tidy up this game's old copies: other family apps share the same web address.
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k.startsWith('stinky-skunk-') && k !== CACHE && k !== CAMERA).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// The page: newest version when online, saved copy when offline or the internet is slow.
async function page(req) {
  const saved = await caches.match('./', { cacheName: CACHE });
  const net = fetch(req, { cache: 'no-cache' }).then(async res => {
    if (res.ok) await (await caches.open(CACHE)).put('./', res.clone());
    return res;
  });
  if (!saved) return net;
  const slow = new Promise(r => setTimeout(r, 3000, saved));
  return Promise.race([net.then(r => r.ok ? r : saved), slow]).catch(() => saved);
}

// Everything else: saved copy first. If it has gone missing (another family app's
// update can clear it), fetch it and save it again.
async function file(req) {
  const box = new URL(req.url).pathname.includes('/camera/') ? CAMERA : CACHE;
  const hit = await caches.match(req, { cacheName: box });
  if (hit) return hit;
  const res = await fetch(req);
  if (res.ok) await (await caches.open(box)).put(req, res.clone());
  return res;
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  if (req.mode === 'navigate') e.respondWith(page(req));
  else e.respondWith(file(req));
});
