const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
(async()=>{
 const listeners={},store=new Map();let offline=false,fetches=0;
 const url=p=>new URL(typeof p==='string'?p:p.url,'https://example.test').href;
 const response=t=>({ok:true,type:'basic',value:t,clone(){return response(t)}});
 const cache={async match(p){return store.get(url(p))},async put(p,r){store.set(url(p),r)},async delete(p){store.delete(url(p))},async keys(){return [...store.keys()].map(url=>({url}))},async add(){},async addAll(){}};
 const ctx=vm.createContext({URL,Response:{error:()=>({ok:false})},location:{origin:'https://example.test'},caches:{open:async()=>cache,keys:async()=>[],match:p=>cache.match(p)},self:{addEventListener:(k,f)=>listeners[k]=f,skipWaiting:async()=>{},clients:{claim(){}}},fetch:async()=>{if(offline)throw Error('offline');return response('network-'+(++fetches))}});
 vm.runInContext(fs.readFileSync(path.join(__dirname,'../site/sw.js'),'utf8'),ctx);
 async function request(p){let answer,works=[];listeners.fetch({request:{method:'GET',url:url(p)},respondWith:r=>answer=r,waitUntil:r=>works.push(r)});if(!answer)return null;const result=await answer;await Promise.all(works);return result;}
 assert.equal((await request('/library-data/LUK/5.json')).value,'network-1');
 assert.equal((await request('/library-data/LUK/5.json')).value,'network-1');
 offline=true;assert.equal((await request('/library-data/LUK/5.json')).value,'network-2');
 assert.equal(await request('/api/me'),null);assert.equal(await request('/library-data/LUK/5.json?private=1'),null);
 offline=false;for(let i=1;i<=35;i++)await request('/library-data/GEN/'+i+'.json');
 assert.equal([...store.keys()].filter(x=>x.includes('/library-data/')).length,30);
 const versioned=await request('/vocab.js?v=1.13.3');assert(versioned.ok);offline=true;assert.equal((await request('/vocab.js?v=1.13.3')).value,versioned.value);assert.equal(await request('/vocab.js?private=1'),null);assert.equal(await request('/api/me?v=1.13.3'),null);
 offline=false;const dict=await request('/library-data/dict/m.json');assert(dict.ok);offline=true;assert.equal((await request('/library-data/dict/m.json')).value,dict.value);
 assert.equal(await request('/library-data/dict/../secret.json'),null);assert.equal(await request('/api/word-explain?word=mourning'),null);
 console.log('PASS: versioned assets, offline chapter cache, stale-while-revalidate, 30-chapter eviction and no API cache.');
})().catch(e=>{console.error(e);process.exitCode=1});
