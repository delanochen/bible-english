// Cache only public lesson assets; never cache authenticated APIs or personal data.
const CACHE='bible-english-public-v1.9.1';
const ASSETS=['/','/index.html','/bible.html','/bible.css','/learning.html','/bible.js','/reading-position.js','/chapter-sections.js','/style.css','/verses.js','/lessons.js','/vocab.js','/luke-lessons.js','/word-forms.js','/voice.js','/app.js','/account.js','/manifest.webmanifest','/mark.svg'];
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(ASSETS)).then(()=>self.skipWaiting())));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('bible-english-public-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',event=>{const u=new URL(event.request.url);if(event.request.method!=='GET'||u.origin!==location.origin||!ASSETS.includes(u.pathname))return;event.respondWith(fetch(event.request).then(r=>{if(r.ok){const clone=r.clone();caches.open(CACHE).then(c=>c.put(event.request,clone));}return r}).catch(()=>caches.match(event.request).then(r=>r||Response.error())))});
