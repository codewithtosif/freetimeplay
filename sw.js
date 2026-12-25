const CACHE = 'ftp-v3';
const FILES = [
  './',
  'index.html',
  'privacy-policy.html',
  'ads.js',
  'manifest.json',
  'icon-192.png',
  'icon-512.png',
  'stack-game.html',
  'orbit-game.html',
  'snake-game.html',
  'brick-breaker.html',
  'flappy-sky.html',
  'janwar-dash.html',
  'arrow-escape.html',
  'janwar-merge.html',
  'game-2048.html',
  'sliding-puzzle.html',
  'yaad-rakho.html',
  'card-match.html',
  'simon-says.html',
  'quick-math.html',
  'tic-tac-toe.html',
  'connect-four.html',
  'minesweeper.html',
  'chuha-pakdo.html',
  'color-catch.html',
  'reaction-tap.html'
];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)));
  self.skipWaiting();
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  const isDoc =
    e.request.mode === 'navigate' ||
    e.request.destination === 'document' ||
    e.request.url.endsWith('.html') ||
    e.request.url.endsWith('.js');
  if (isDoc) {
    e.respondWith(
      fetch(e.request)
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE).then((c) => c.put(e.request, copy));
          }
          return res;
        })
        .catch(() => caches.match(e.request))
    );
    return;
  }
  e.respondWith(
    caches.match(e.request).then((cached) => cached || fetch(e.request))
  );
});
