// Cache only public lesson assets; never cache authenticated APIs or personal data.
const CACHE='bible-english-public-v1.14.2';
const LIBRARY='bible-english-library-v3',MAX_CHAPTERS=30;
const DICTIONARY=/^\/library-data\/dict\/[a-z]\.json$/;
const DICT_FILES=[...'abcdefghijklmnopqrstuvwxyz'].map(l=>'/library-data/dict/'+l+'.json');
DICT_FILES.push('/library-data/dict/manifest.json','/library-data/dict/LICENSE.txt');
const BOOK_DATA=/^\/library-data\/[A-Z0-9]{3}\/\d{1,3}\.json$/;
const META=new Set(['/library-data/index.json','/library-data/study-rules.json']);
const ASSETS=['/','/index.html','/bible.html','/bible.css','/learning.html','/bible.js','/reading-position.js','/chapter-sections.js','/style.css','/style.css?v=1.14.0','/vocabulary-practice.js?v=1.14.1','/vocabulary-ui.js?v=1.14.1','/verses.js','/lessons.js','/vocab.js','/luke-lessons.js','/context-lessons.js','/phrase-focus.js','/word-forms.js','/word-forms.js?v=1.14.0','/voice.js','/voice.js?v=1.13.4','/app.js','/app.js?v=1.13.4','/app.js?v=1.14.0','/dictionary.js','/dictionary.js?v=1.13.4','/account.js','/account.js?v=1.13.4','/account.js?v=1.14.0','/history-location.js','/manifest.webmanifest','/mark.svg','/bible.css?v=1.13.4','/bible.js?v=1.13.4','/bible.js?v=1.14.2','/vocab.js?v=1.13.4','/context-lessons.js?v=1.13.4','/phrase-focus.js?v=1.13.4'];
self.addEventListener('install',event=>event.waitUntil((async()=>{
 await (await caches.open(CACHE)).addAll(ASSETS);
 const c=await caches.open(LIBRARY);await Promise.all([...META].map(p=>c.add(p).catch(()=>{})));
 // Cache all small dictionary shards during installation; JS parses only requested initials.
 await c.addAll(DICT_FILES);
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

self.addEventListener('activate',event=>event.waitUntil((async()=>{
 const keys=await caches.keys(),current=await caches.open(LIBRARY);
 for(const old of keys.filter(k=>k.startsWith('bible-english-library-')&&k!==LIBRARY)){
  try{
   const previous=await caches.open(old);
   const chapters=(await previous.keys()).filter(r=>BOOK_DATA.test(new URL(r.url).pathname)).slice(-MAX_CHAPTERS);
   for(const req of chapters){const path=new URL(req.url).pathname;if(!await current.match(path)){const hit=await previous.match(req);if(hit)await storeLibrary(current,path,hit)}}
   await caches.delete(old);
  }catch{} // keep previous cache if migration is interrupted
 }
 await Promise.all(keys.filter(k=>k.startsWith('bible-english-public-')&&k!==CACHE).map(k=>caches.delete(k)));
 await self.clients.claim();
})()));
self.addEventListener('fetch',event=>{
 const u=new URL(event.request.url);
 if(event.request.method!=='GET'||u.origin!==location.origin)return;
 if(!u.search&&(META.has(u.pathname)||BOOK_DATA.test(u.pathname)||DICTIONARY.test(u.pathname)||DICT_FILES.includes(u.pathname))){libraryRequest(event,u.pathname);return}
 if(!ASSETS.includes(u.pathname+u.search))return;
 const net=fetch(event.request).then(async r=>{if(r.ok)await (await caches.open(CACHE)).put(event.request,r.clone()).catch(()=>{});return r});
 event.respondWith(net.catch(()=>caches.match(event.request).then(r=>r||Response.error())));
});
