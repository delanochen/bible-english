// Cache only public lesson assets; never cache authenticated APIs or personal data.
const CACHE='bible-english-public-v1.12.5';
const LIBRARY='bible-english-library-v1',MAX_CHAPTERS=30;
const BOOK_DATA=/^\/library-data\/[A-Z0-9]{3}\/\d{1,3}\.json$/;
const META=new Set(['/library-data/index.json','/library-data/study-rules.json']);
const ASSETS=['/','/index.html','/bible.html','/bible.css','/learning.html','/bible.js','/reading-position.js','/chapter-sections.js','/style.css','/verses.js','/lessons.js','/vocab.js','/luke-lessons.js','/context-lessons.js','/phrase-focus.js','/word-forms.js','/voice.js','/app.js','/account.js','/account.js?v=1.12.5','/history-location.js','/manifest.webmanifest','/mark.svg','/bible.css?v=1.12.5','/bible.js?v=1.12.5','/vocab.js?v=1.12.5','/context-lessons.js?v=1.12.5','/phrase-focus.js?v=1.12.5'];
self.addEventListener('install',event=>event.waitUntil((async()=>{
 await (await caches.open(CACHE)).addAll(ASSETS);
 const c=await caches.open(LIBRARY);await Promise.all([...META].map(p=>c.add(p).catch(()=>{})));
 await self.skipWaiting();
})()));
// Serialize writes so simultaneous chapter loads cannot exceed the bound.
let libraryWrites=Promise.resolve();
function storeLibrary(cache,path,response){
 const task=libraryWrites.then(async()=>{
  await cache.delete(path);await cache.put(path,response);
  const chapters=(await cache.keys()).filter(r=>BOOK_DATA.test(new URL(r.url).pathname));
  for(const old of chapters.slice(0,Math.max(0,chapters.length-MAX_CHAPTERS)))await cache.delete(old);
 });
 libraryWrites=task.catch(()=>{});return task;
}
function libraryRequest(event,path){
 const cache=caches.open(LIBRARY);
 const network=fetch(event.request).then(async response=>{
  if(response.ok&&response.type!=='opaque')await storeLibrary(await cache,path,response.clone()).catch(()=>{});
  return response;
 });
 // The stale response is returned immediately. Keep the update alive even after it is sent.
 event.waitUntil(network.then(()=>{},()=>{}));
 event.respondWith(cache.then(c=>c.match(path)).then(hit=>hit||network).catch(()=>Response.error()));
}

self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('bible-english-public-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',event=>{
 const u=new URL(event.request.url);
 if(event.request.method!=='GET'||u.origin!==location.origin)return;
 if(!u.search&&(META.has(u.pathname)||BOOK_DATA.test(u.pathname))){libraryRequest(event,u.pathname);return}
 if(!ASSETS.includes(u.pathname+u.search))return;
 const net=fetch(event.request).then(async r=>{if(r.ok)await (await caches.open(CACHE)).put(event.request,r.clone()).catch(()=>{});return r});
 event.respondWith(net.catch(()=>caches.match(event.request).then(r=>r||Response.error())));
});
