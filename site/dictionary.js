/* Public, generated ECDICT shards. No API key, personal data or AI request. */
const BibleDictionary=(()=>{
 const cache=new Map(), pending=new Map();
 const norm=w=>String(w??'').toLowerCase().replace(/’/g,"'");
 const valid=w=>/^[a-z]+(?:'[a-z]+)?$/.test(w)&&w.length<=80;
 const own=(obj,key)=>Object.prototype.hasOwnProperty.call(obj,key);
 function validEntry(e,w){return e&&typeof e==='object'&&e.word===w&&typeof e.translation==='string'&&(e.translation.trim()||e.context_only===true)}
 function shard(letter){
  if(!/^[a-z]$/.test(letter))return Promise.resolve({});
  if(cache.has(letter))return Promise.resolve(cache.get(letter));
  if(pending.has(letter))return pending.get(letter);
  const job=fetch('/library-data/dict/'+letter+'.json').then(r=>{if(!r.ok)throw Error('词典未下载');return r.json()}).then(data=>{
   if(!data||Array.isArray(data)||typeof data!=='object')throw Error('无效词典');
   cache.set(letter,data);return data;
  }).finally(()=>pending.delete(letter));
  pending.set(letter,job);return job;
 }
 async function exact(w){
  const d=await shard(w[0]);
  return own(d,w)&&validEntry(d[w],w)?d[w]:null;
 }
 function candidates(w){
  const out=[];
  if(typeof WordForms!=='undefined')out.push(...WordForms.get(w).map(x=>x.root.base));
  if(w.endsWith("'s"))out.push(w.slice(0,-2));
  if(w.endsWith('ies')||w.endsWith('ied'))out.push(w.slice(0,-3)+'y');
  for(const end of ['ing','ed'])if(w.endsWith(end)&&w.length>end.length+2){
   const stem=w.slice(0,-end.length);out.push(stem,stem+'e');
   if(stem.at(-1)===stem.at(-2))out.push(stem.slice(0,-1));
  }
  if(w.endsWith('es'))out.push(w.slice(0,-2));
  if(w.endsWith('s'))out.push(w.slice(0,-1));
  return [...new Set(out)].filter(b=>valid(b)&&b!==w&&b.length>=3);
 }
 async function lookup(surface){
  const w=norm(surface);if(!valid(w))return null;
  const hit=await exact(w);
  if(hit)return hit;
  // The build has already resolved every corpus surface. This final fallback
  // is for manually saved/typed variants; candidates must exist in dictionary.
  for(const b of candidates(w)){
   const entry=await exact(b);if(entry&&!entry.context_only){
    return {...entry,word:w,lemma:b,phonetic:'',lemma_phonetic:entry.phonetic,lemma_translation:entry.translation,derived:true};
   }
  }
  return null;
 }
 const escape=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const esc=escape;
 function morphology(e){
  const labels={p:'过去式',d:'过去分词',i:'现在分词',3:'第三人称单数',s:'复数',r:'比较级',t:'最高级'};
  const changes=(e.lemma_exchange||e.exchange||'').split('/').map(s=>s.split(':')).filter(([k,v])=>labels[k]&&v);
  return changes.length?'<details class="dict-forms"><summary>词形变化</summary><dl>'+changes.map(([k,v])=>'<dt>'+labels[k]+'</dt><dd>'+esc(v)+'</dd>').join('')+'</dl></details>':'';
 }
 function render(e,contextCN=''){
  if(!e)return '<p class="muted">未找到匹配词条。可使用下方词典链接。</p>';
  const base=e.lemma&&e.lemma!==e.word;
  const phon=e.phonetic?'/'+esc(e.phonetic)+'/':base&&e.lemma_phonetic?'原形音标 /'+esc(e.lemma_phonetic)+'/':'音标未收录，可点击发音';
  const label=e.context_only?'圣经专名':e.candidate_name?'候选译名 · 待校对':e.source||'离线词典';
  const h=e.name_hint;
  let content=e.context_only?'<div class="meaning">圣经专有名称</div><p class="muted">暂无可靠独立中文译名；以下为经文对照。</p>':'<div class="meaning">'+esc(e.translation)+'</div>';
  if(e.context_only||e.source?.includes('自动对齐')){
   if(contextCN)content+='<p class="dict-context">'+esc(contextCN)+'</p>';
   else if(h?.zh)content+='<p class="dict-context">'+esc(h.ref)+' · '+esc(h.zh)+'</p>';
   if(e.context_only&&h?.names?.length)content+='<p class="muted">该参考经节的和合本专名：'+esc(h.names.join('、'))+'</p>';
  }
  return '<div class="lesson-tag">'+esc(label)+'</div><p class="ipa">'+phon+(e.pos?' · '+esc(e.pos):'')+'</p>'+
    (base?'<p class="dict-lemma">原形：<strong>'+esc(e.lemma)+'</strong>'+(e.lemma_translation&&e.lemma_translation!==e.translation?' · '+esc(e.lemma_translation):'')+'</p>':'')+
    content+morphology(e);
 }
 function cambridge(word){return '<p class="dict-external"><a target="_blank" rel="noopener noreferrer" href="https://dictionary.cambridge.org/dictionary/english/'+encodeURIComponent(norm(word))+'">Cambridge Dictionary ↗</a> · <a target="_blank" rel="noopener" href="/library-data/dict/LICENSE.txt">词典许可</a></p>'}
 return {lookup,norm,valid,render,cambridge,candidates};
})();
