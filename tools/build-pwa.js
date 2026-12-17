#!/usr/bin/env node
/* Builds the hosted-ready PWA folder (mobile/pwa) from the single-file standalone build.
   The PWA is the standalone HTML plus a web app manifest, an app icon set and a
   service worker that caches the app shell so it runs with no network. */
'use strict';
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
// works both from the archive root (tools/) and from inside mobile/ (mobile/tools/)
const MOBILE_DIR = fs.existsSync(path.join(ROOT, 'mobile')) ? path.join(ROOT, 'mobile') : ROOT;
const OUT = path.join(MOBILE_DIR, 'pwa');
const CANDIDATES = [path.join(ROOT, 'standalone.html'), path.join(ROOT, '..', 'standalone.html')];
const SRC = CANDIDATES.find((f) => fs.existsSync(f)) || CANDIDATES[0];

if (!fs.existsSync(SRC)) {
  console.error('standalone.html not found. Run: node tools/build-standalone.js');
  process.exit(1);
}

fs.mkdirSync(OUT, { recursive: true });

const HEAD = [
  '<link rel="manifest" href="manifest.webmanifest">',
  '<meta name="theme-color" content="#FEE75D">',
  '<link rel="apple-touch-icon" href="apple-touch-icon-180.png">',
  '<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">',
  '<meta name="apple-mobile-web-app-capable" content="yes">',
  '<meta name="mobile-web-app-capable" content="yes">',
  '<meta name="apple-mobile-web-app-status-bar-style" content="default">',
  '<meta name="apple-mobile-web-app-title" content="سلفني">'
].join('\n');

const REGISTER = `<script>
if ('serviceWorker' in navigator) {
  window.addEventListener('load', function () {
    navigator.serviceWorker.register('sw.js').catch(function () {});
  });
}
</script>`;

let html = fs.readFileSync(SRC, 'utf8');
// the web app already carries a manifest link, an apple-touch-icon and a theme colour;
// point them at the PWA files and the brand yellow, then add the service worker.
html = html.replace(/<meta name="theme-color" content="[^"]*">/, '<meta name="theme-color" content="#FEE75D">');
html = html.replace(/<link rel="apple-touch-icon" href="[^"]*">/, '<link rel="apple-touch-icon" href="apple-touch-icon-180.png">');
if (html.indexOf('rel="manifest"') === -1) html = html.replace('</head>', HEAD + '\n</head>');
if (html.indexOf('serviceWorker') === -1) html = html.replace('</body>', REGISTER + '\n</body>');
fs.writeFileSync(path.join(OUT, 'index.html'), html);

const manifest = {
  name: 'سلفني — Sallefny',
  short_name: 'سلفني',
  description: 'منصة تأجير وسيطة — نسخة تجريبية لمشروع تخرج',
  lang: 'ar',
  dir: 'rtl',
  start_url: './index.html',
  scope: './',
  display: 'standalone',
  orientation: 'portrait',
  background_color: '#FEE75D',
  theme_color: '#FEE75D',
  icons: [
    { src: 'icon-192.png', sizes: '192x192', type: 'image/png', purpose: 'any' },
    { src: 'icon-512.png', sizes: '512x512', type: 'image/png', purpose: 'any' },
    { src: 'icon-512-maskable.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' }
  ]
};
fs.writeFileSync(path.join(OUT, 'manifest.webmanifest'), JSON.stringify(manifest, null, 2));

const sw = `/* Sallefny demo — offline app shell */
const CACHE = 'sallefny-v1';
const ASSETS = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icon-192.png',
  './icon-512.png',
  './icon-512-maskable.png',
  './apple-touch-icon-180.png'
];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    caches.match(e.request, { ignoreSearch: true }).then((hit) => {
      if (hit) return hit;
      return fetch(e.request).then((res) => {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(e.request, copy)).catch(() => {});
        return res;
      }).catch(() => caches.match('./index.html'));
    })
  );
});
`;
fs.writeFileSync(path.join(OUT, 'sw.js'), sw);

console.log('pwa written to mobile/pwa (index.html ' + (fs.statSync(path.join(OUT, 'index.html')).size / 1048576).toFixed(2) + ' MB)');
