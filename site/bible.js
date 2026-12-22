'use strict';
const $=id=>document.getElementById(id),escape=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const words=new Map(VOCAB.map(v=>[v.word.toLowerCase(),v])),key='bible-library-v1';
let studyRules={vocab:[],grammar:[]},studyData={},studyStats=null;
let books=[],book='GEN',chapter=1,rows=[],active='1',word='',user=null,ai=false,serial=0,queue=Promise.resolve();
let sections=[],readerReady=false,restoring=false,scrollTimer=null,lastScrollEvent='',legacyState=null,offlineRead=false;
let parentPhrase='',savingWords=new Set();
let guest={last:null,done:[],saved:[]},progress={last:null,done:[]},saved=[];
try{guest={...guest,...JSON.parse(localStorage.getItem(key)||'{}')}}catch{}
function local(){try{localStorage.setItem(key,JSON.stringify(guest))}catch{}}
async function request(path,p){const r=await fetch('/api/'+path,p===undefined?{cache:'no-store'}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(p),keepalive:path==='library'});const d=await r.json();if(!r.ok)throw Error(d.error||'请求失败');return d}
function info(){return books.find(b=>b.id===book)}
function note(t){$('status').textContent=t;$('status').classList.toggle('quiet',/^(学习进度已同步|账号已登录|访客模式，登录后同步)$/.test(t))}
function speak(t){BibleVoice.speak(t,note)}
function renderSections(){sections=ChapterSections.forChapter(book,chapter,rows);$('section-title').textContent='跳转经节';$('sections').innerHTML=sections.map(({start,end,title,curated})=>'<button type="button" data-section="'+start+'" class="chapter-section'+(curated?' curated':'')+'"><strong>'+escape(curated?title:String(start)+(end===start?'':'–'+end)+' 节')+'</strong>'+(curated?'<small>'+start+(end===start?'':'–'+end)+' 节</small>':'')+'</button>').join('');$('picker-summary').textContent=info().zh+' '+chapter+' 章';markSection()}
function markSection(){const v=Number(active),selected=sections.find(s=>v>=s.start&&v<=s.end);document.querySelectorAll('#sections [data-section]').forEach(b=>{const on=Number(b.dataset.section)===selected?.start;b.classList.toggle('active',on);if(on)b.setAttribute('aria-current','location');else b.removeAttribute('aria-current')})}
function jumpSection(n){const r=rows.find(x=>Number(x.n)>=n);if(!r)return;restoring=true;clearTimeout(scrollTimer);choose(r.n);setDirectory(false);event('visit',info().zh+' '+chapter+':'+r.n);$('v'+r.n)?.scrollIntoView({block:'start'});setTimeout(()=>restoring=false,400)}
$('sections').onclick=e=>{const b=e.target.closest('[data-section]');if(b)jumpSection(Number(b.dataset.section))};
let directoryOpen=false;
function setDirectory(open){
 directoryOpen=open;$('catalog').classList.toggle('directory-open',open);
 $('mobile-directory').setAttribute?.('aria-expanded',String(open));
}
$('mobile-directory').onclick=()=>{setDirectory(!directoryOpen);if(directoryOpen)$('catalog').scrollIntoView({block:'start'})};
function catalog(){const b=info();$('book').value=book;$('chapters').innerHTML=Array.from({length:b.chapters},(_,i)=>'<button data-ch="'+(i+1)+'" class="'+(chapter===i+1?'active':'')+'">'+(i+1)+(progress.done.includes(book+':'+(i+1))?' ✓':'')+'</button>').join('');$('done').textContent=progress.done.includes(book+':'+chapter)?'✓ 本章已读（取消）':'标记本章已读';const i=books.indexOf(b);$('prev').disabled=$('prev2').disabled=i===0&&chapter===1;$('next').disabled=$('next2').disabled=i===books.length-1&&chapter===b.chapters;}
function persist(done,position=active){const p={book,chapter,verse:String(position),...(done===undefined?{}:{done})};const k=book+':'+chapter;progress.last=p;history.replaceState(null,'',ReadingPosition.hash(p));try{localStorage.setItem('bible-offline-position',JSON.stringify({book,chapter,verse:String(position)}))}catch{}if(offlineRead)return;if(done!==undefined){progress.done=progress.done.filter(x=>x!==k);if(done)progress.done.push(k)}if(done!==undefined)catalog();if(!user){guest.last=p;guest.done=progress.done;local();return}queue=queue.then(async()=>{try{await request('library',p);if(book===p.book&&chapter===p.chapter)note('学习进度已同步')}catch(e){note('进度同步失败：'+e.message)}})}
function event(kind,item='',details='',v=active){if(user)request('event',{kind,item,book,chapter,verse_ref:String(v),details:book+' '+chapter+':'+v+(details?' · '+details:'')}).catch(()=>{})}
function lessonNotes(){return [...(book==='LUK'?LUKE_NOTES.filter(n=>n.chapter===chapter):[]),...CONTEXT_NOTES.filter(n=>n.book===book&&n.chapter===chapter)]}
function notesAt(v){return lessonNotes().filter(n=>String(n.verse)===String(v))}
function phrasesAt(v){const r=rows.find(x=>String(x.n)===String(v));return PhraseFocus.matches(r?.en.map(x=>x.text).join(' ')||'').filter(p=>!notesAt(v).some(n=>(' '+norm(n.word)+' ').includes(' '+norm(p.actual)+' ')))}
function originalGrammar(v){return book==='LUK'&&chapter===1&&typeof GRAMMAR!=='undefined'?GRAMMAR[Number(v)-1]:null}
function noteAt(v){return notesAt(v)[0]}
function studyAt(r){const en=(typeof r==='object'?r:rows.find(x=>x.n===String(r)))?.en||[];return en.map(v=>({verse:v.n,text:v.text,study:studyData[v.n]})).filter(x=>x.study)}
function studyChapterSummary(){const covered=rows.filter(r=>studyAt(r).length).length;if(!covered)return '';return '<div class="study-summary"><h2>全卷英语精读 <small>'+covered+' / '+rows.filter(r=>r.en.length).length+' 节已生成</small></h2><p>逐节原文、词汇与语法提示。自动规则不是人工逐句审校；词义请结合中英经文。</p><button id="study-first" type="button">打开当前经节精读</button></div>'}
// Suppress elementary standalone words in suggested teaching cards, not inside phrases or manual lookup.
const LEGACY_BASIC=new Set('man men woman women boy boys girl girls day days year years land lands people way ways time times thing things place places name names word words say says said saying make makes made making give gives gave given giving take takes took taken taking see sees saw seen seeing know knows knew known knowing be am are is was were been being come came comes coming go goes went gone going'.split(' '));
let activeBasicSource=null,activeBasicWords=new Set();
function isLowValueWord(w){
 if(activeBasicSource!==studyRules.basic_words){activeBasicSource=studyRules.basic_words;activeBasicWords=new Set(activeBasicSource||LEGACY_BASIC)}
 const n=norm(w);return WordForms.isaBasic(n)||LEGACY_BASIC.has(n)||activeBasicWords.has(n)||QUIZ_STOP.has(n);
}
function surfaceRule(w){const i=studyRules.surfaces?.[norm(w)];return Number.isInteger(i)&&studyRules.vocab[i]?{actual:w,rule:studyRules.vocab[i],surfaceLookup:true}:null}
function studyWord(w){for(const x of studyAt(active))for(const pair of x.study.words){if(norm(pair[1])===norm(w)){return {actual:pair[1],rule:Number.isInteger(pair[0])?studyRules.vocab[pair[0]]:null}}}return null}
function morphology(w){return WordForms.render(w,row()?.en.map(v=>v.text).join(' ')||'',escape,t=>'<button type="button" data-example="'+escape(t)+'">🔊</button>')}
function baseRule(w){const hits=WordForms.get(w);if(hits.length!==1)return null;const base=hits[0].root.base;const r=studyRules.vocab.find(x=>norm(x.label)===base);return r?{actual:w,rule:r,baseLookup:true}:null}
function studyExample(rule){return '<div class="example"><h4>日常英语例句</h4><p>'+escape(rule.example)+'</p><p class="muted">'+escape(rule.translation)+'</p><button data-example="'+escape(rule.example)+'">🔊 朗读例句</button></div>'}
// Keep phrase-level teaching, but never make its component words inaccessible.
function phraseParts(w){
 const parts=String(w).split(/([A-Za-z]+(?:[’'][A-Za-z]+)?)/g);
 return parts.filter((_,i)=>i%2===1);
}
function componentButton(part,phrase){
 return '<button type="button" class="focus-subword" data-study-word="'+escape(part)+'" data-parent-phrase="'+escape(phrase)+'" aria-label="学习 '+escape(part)+'">'+escape(part)+'</button>';
}
function phraseHeading(w){
 const parts=String(w).split(/([A-Za-z]+(?:[’'][A-Za-z]+)?)/g);
 if(phraseParts(w).length<2)return '<strong>'+escape(w)+'</strong>';
 return '<strong class="phrase-heading">'+parts.map((p,i)=>i%2?componentButton(p,w):escape(p)).join('')+'</strong><p class="phrase-help muted">点击词组内的单词可单独学习、收藏。</p>';
}
function phraseComponents(w){
 const parts=phraseParts(w);if(parts.length<2)return '';
 return '<div class="phrase-parts" aria-label="词组内单词">'+parts.map(part=>componentButton(part,w)).join(' ')+'</div>';
}
function phraseBackButton(){
 return parentPhrase&&norm(parentPhrase)!==word?'<button type="button" class="phrase-back" data-study-word="'+escape(parentPhrase)+'">← 返回词组</button>':'';
}
function syncStudyActions(){
 const selected=panelView==='study'&&!!word;
 $('study-actions').hidden=!selected;$('pronounce').hidden=$('save').hidden=!selected;
 $('study-target').textContent=word;
 $('save').textContent=saved.includes(word)?'✓ 已收藏':(word.includes(' ')?'＋ 收藏词组':'＋ 收藏单词');
 $('save').disabled=saved.includes(word)||savingWords.size>0;
}
function focusList(v,expanded=false){
 const ns=notesAt(v),ps=phrasesAt(v);if(!ns.length&&!ps.length)return '';
 const deep=n=>expanded?'<details class="verse-focus" '+(ns[0]===n?'open':'')+'><summary><strong>'+escape(n.word)+'</strong><small>'+escape(n.meaning)+'</small></summary>'+(n.ipa?'<p class="ipa">'+escape(n.ipa)+(n.pos?' · '+escape(n.pos):'')+'</p>':'')+phraseComponents(n.word)+'<button type="button" data-study-word="'+escape(n.word)+'">'+(phraseParts(n.word).length>1?'学习 / 收藏整个词组':'学习 / 收藏单词')+'</button>'+focusCard(n)+'</details>':'<button class="study-word focus-phrase" data-study-word="'+escape(n.word)+'"><strong>'+escape(n.word)+'</strong><small>'+escape(n.meaning)+'</small></button>';
 return (ns.length?'<h4>本节重点精讲 · '+ns.length+' 个知识点</h4>'+ns.map(deep).join(''):'')+(ps.length?'<h4>重点搭配 · 通用用法</h4>'+ps.map(n=>'<button class="study-word" data-study-word="'+escape(n.actual)+'"><strong>'+escape(n.actual)+'</strong><small>'+escape(n.meaning)+'</small></button>').join(''):'');
}
function openStudy(v){panelStack.length=0;choose(String(v));++dictionaryCardSerial;const entries=studyAt(active),focus=focusList(v,true);if(!row()?.en?.length)return;word='';parentPhrase='';$('pronounce').hidden=$('save').hidden=true;showPanel('study');const actual=row();let h=focus+(originalGrammar(v)?'<div class="lesson-tag">本节预设语法精讲</div><h4>语法拆解</h4><p>'+escape(originalGrammar(v))+'</p><hr>':'');
if(entries.length){h+='<details '+(!focus?'open':'')+' class="rule-details"><summary>规则辅助精读 · 原文、词汇与语法</summary><p class="muted">规则匹配仅供辅助，不是经节专属审校。</p>';
const focusTerms=[...notesAt(v).map(n=>n.word),...phrasesAt(v).map(n=>n.actual)].map(norm);
for(const {verse,text,study} of entries){h+='<h4>经文原文 · '+escape(verse)+'</h4><p class="study-original">'+tokens(text,v)+'</p><button type="button" data-example="'+escape(text)+'">🔊 朗读原文</button><h4>中文对照</h4><p>'+escape(actual.cn.map(v=>v.text).join(' / ')||'本译本无独立对应节，请参照相邻节。')+'</p>';
const more=study.words.filter(([,w])=>!isLowValueWord(w)&&!focusTerms.some(t=>(' '+t+' ').includes(' '+norm(w)+' ')));
if(more.length)h+='<h4>其他词汇（常见义）</h4>'+more.map(([i,w,gloss])=>{const meaning=Number.isInteger(i)?studyRules.vocab[i]?.meaning:gloss;return meaning?'<button class="study-word" data-study-word="'+escape(w)+'"><strong>'+escape(w)+'</strong><small>'+escape(meaning)+'</small></button>':''}).join('');
h+='<h4>语法观察</h4>'+(study.grammar.some(([,w])=>!WordForms.isaBasic(w))?study.grammar.filter(([,w])=>!WordForms.isaBasic(w)).map(([i,w])=>{const g=studyRules.grammar[i];return g?'<div class="grammar-cue"><strong>'+escape(g.label)+'</strong><p class="matched">原文标记：'+escape(w)+'</p><p>'+escape(g.cue)+'</p>'+studyExample(g)+'</div>':''}).join(''):'<p>本节暂无更多规则语法匹配。</p>');
}h+='</details>'}
$('word').innerHTML=h||'<p class="muted">本节暂未编写专属精讲。点击英文词组学习。</p>';$('study-view').scrollTop=0;event('review',info().zh+' '+chapter+':'+active,'经节精读')}
function focusCard(x){
 const field=(label,value)=>typeof value==='string'&&value.trim()?'<h4>'+label+'</h4><p>'+escape(value)+'</p>':'';
 return field('字面拆解',x.literal)+field(x.generic?'常见含义（请结合本节）':'上下文词义与翻译',x.context)+field('现代英语怎么说？',x.modern)+field('近义词 / 用法辨析',x.contrast)+field('语法拆解',x.grammar)+(x.word==='make her a public example'?'<p><a href="https://dictionary.cambridge.org/us/dictionary/english/make-an-example-of" target="_blank" rel="noopener">查看 Cambridge 固定搭配词典</a></p>':'')+(x.example&&x.translation?studyExample(x):'');
}
function showFocus(w,x,play){word=norm(w);$('word').innerHTML='<div class="lesson-tag">'+(x.generic?'固定搭配 · 通用用法，非经节专属审校':(info()?.zh||book)+' '+chapter+':'+active+' · 预设精讲'+(x.shared?' · 家谱共用句型':''))+'</div>'+phraseBackButton()+phraseHeading(w)+(x.ipa?'<p class="ipa">'+escape(x.ipa)+' · '+escape(x.pos)+'</p>':'<p class="ipa">'+escape(x.word)+'</p>')+'<div class="meaning">'+escape(x.meaning)+'</div>'+focusCard(x)+(WordForms.get(w).length?morphology(w):'')+(focusList(active)?'<button data-return-study="1">查看本节全部知识点</button>':'');$('pronounce').hidden=$('save').hidden=false;$('save').textContent=saved.includes(word)?'✓ 已收藏':(w.includes(' ')?'收藏词组':'收藏单词');$('word').innerHTML+=(x.generic?wordExplanationSlot():'')+dictionaryExternal(w);showPanel('study');if(x.generic)startWordExplanation(w);if(play)speak(w);if(!restoringWordCard)event('word',word)}
function showRuleWord(w,hit,play){const x=hit.rule;word=norm(w);$('word').innerHTML='<div class="lesson-tag">'+(hit.baseLookup?'原形词库释义':hit.surfaceLookup?'词汇库常见义':'规则词汇提示')+' · 非上下文审校</div>'+phraseBackButton()+phraseHeading(w)+morphology(w)+'<p class="ipa">'+escape(x.label)+' · '+escape(x.form)+'</p><div class="meaning">'+escape(x.meaning)+'</div><h4>搭配／常见词义辨析</h4><p>'+escape(x.contrast)+'</p><p class="muted">这些是通用词义，请结合中英文对照确认本节含义。</p>'+studyExample(x)+'<button data-return-study="1">返回本节精读</button>';$('pronounce').hidden=$('save').hidden=false;$('save').textContent=saved.includes(word)?'✓ 已收藏':'收藏单词';$('word').innerHTML+=wordExplanationSlot()+dictionaryExternal(w);showPanel('study');startWordExplanation(w);if(play)speak(w);if(!restoringWordCard)event('word',word)}
// Completed quiz rounds are idempotent and saved under the account and chapter
// on which they started. They are client-reported learning scores, not exams.
function quizAttempt(kind,total){
 const context={book,chapter,kind,total,attempt_id:typeof crypto!=='undefined'&&crypto.randomUUID?crypto.randomUUID():Date.now().toString(36)+'-'+Math.random().toString(36).slice(2)};
 let done=false;const uid=user?.id;
 return correct=>{if(done)return;done=true;if(book===context.book&&chapter===context.chapter){quizFinished=true;syncQuizFinish()}if(uid&&user?.id===uid&&!offlineRead)request('quiz-result',{...context,correct}).then(()=>note('测验成绩已保存')).catch(e=>note('成绩同步失败：'+e.message))};
}
const QUIZ_STOP=new Set('a an the and or but if then than that this these those there here when while where what who whom which whose how why of for to from in on at by with as into out upon over under after before is am are was were be been being do does did have has had shall will would can could may might must should not no yes it its he him his she her they them their we us our you your i me my all also very so now unto'.split(' '));
function genealogySpans(text){
 return [...text.matchAll(/\b[A-Z][a-z]+\s+(?:became|was|is)\s+(?:the\s+)?father of\s+[A-Z][a-z]+\b/g)];
}
function validCloze(q){
 if(!q?.answer||!q.prompt?.includes('_____')||!Array.isArray(q.options))return false;
 const answer=norm(q.answer);
 if((!q.type&&!quizWords(answer).length)||!q.options.some(option=>norm(option)===answer)||
    new Set(q.options.map(norm)).size<2)return false;
 const at=q.prompt.indexOf('_____');
 const full=q.prompt.replace('_____',()=>q.answer);
 if(genealogySpans(full).some(m=>at<m.index+m[0].length&&m.index<at+q.answer.length))return false;
 // A preposition can legitimately occur elsewhere in the sentence; the
 // blank tests its role in this particular construction.
 if(q.type==='介词')return true;
 // The completed prompt must not already show the answer outside the blank.
 const words=q.prompt.match(/[a-z]+(?:['’][a-z]+)?|_____/gi)||[];
 const target=answer.match(/[a-z]+(?:'[a-z]+)?/g)||[];
 return !words.some((_,i)=>target.every((w,j)=>words[i+j]&&norm(words[i+j])===w));
}
// Test specific constructions only when the original text attests them.
const GRAMMAR_CLOZE=[
 ['介词', /\bengaged (to)\b/i, ['with','in','for'], 'engaged to someone 表示和某人订婚；engaged in something 表示参与某事。', 'engaged-to'],
 ['介词', /\bgive birth (to)\b/i, ['of','with','from'], 'give birth to + 孩子，表示生下孩子。', 'birth-to'],
 ['介词', /\bsav(?:e|es|ed|ing)\s+(?:his people|them|us|you|me) (from)\b/i, ['to','by','with'], 'save somebody from something 表示拯救某人脱离某种困境。', 'save-from'],
 ['介词', /\bat the time (of)\b/i, ['for','at','with'], 'at the time of 后接名词或名词短语。', 'time-of'],
 ['动词变形', /\bwas (found) pregnant\b/i, ['find','finding','finds'], 'was + 过去分词 found 构成被动语态。pregnant 说明被发现时的状态。', 'find-passive'],
 ['动词变形', /\bwho (had been) Uriah[’']s wife\b/i, ['has been','had being','have been'], 'had + 过去分词 been 构成过去完成时，说明她此前曾是乌利亚的妻子。', 'be-past-perfect'],
 ['动词变形', /\bthat which is (conceived) in her\b/i, ['conceive','conceives','conceiving'], 'is + 过去分词 conceived 构成被动。', 'conceive-passive'],
 ['关系从句', /\b(from whom was born) Jesus\b/i, ['from who was born','from whom did born','from whom has born'], '介词 from 后用宾格 whom，指马利亚；was born 是被动结构，主语 Jesus 后置。', 'relative-from-whom'],
 ['目的或结果从句', /\b(that it might be fulfilled)\b/i, ['that it might fulfilled','that it might be fulfill','that might it be fulfilled'], 'that 引导目的或结果从句。might 后接原形 be，be 后接过去分词 fulfilled。', 'clause-fulfilled'],
 ['关系从句', /\b(which was spoken) (?:by|through)\b/i, ['which was spoke','which did spoken','which has spoke'], 'which 引导关系从句；was spoken 是被动语态，spoken 是 speak 的过去分词。', 'relative-spoken']
];
function grammarCloze(text){
 return GRAMMAR_CLOZE.flatMap(([type,pattern,alternatives,explanation,key])=>{
  const m=text.match(pattern);
  if(!m)return [];
  const answer=m[1], at=m.index+m[0].indexOf(answer);
  const q={type,key,answer,explanation,options:[answer,...alternatives],
   prompt:text.slice(0,at)+'_____'+text.slice(at+answer.length)};
  return validCloze(q)?[q]:[];
 });
}
function clozeExplanation(q){
 return q.explanation?'<p>'+escape(q.explanation)+'</p>':'';
}
function clozeInstruction(q){
 return escape(q.type||'原文词汇')+' · 补全经文原句。';
}
function chapterClozeQuestions(data,limit=10,chapterRows=[]){
 const seen=new Set();
 const structured=chapterRows.flatMap(row=>row.en.flatMap(verse=>
  grammarCloze(verse.text).map(quiz=>[String(verse.n ?? row.n),{quiz}])));
 const fallback=Object.entries(data).filter(([,study])=>validCloze(study.quiz));
 const verses=new Set();
 return [...shuffle(structured),...shuffle(fallback)].filter(([verse,study])=>{
  const answer=norm(study.quiz.answer);
  const forms=WordForms.get(answer);
  const key=study.quiz.key||(forms.length===1?forms[0].root.base:answer);
  if(seen.has(key)||verses.has(verse))return false;
  seen.add(key);
  verses.add(verse);
  return true;
 }).slice(0,limit);
}
function quizWords(text){return (text.match(/[A-Za-z]+(?:[’'][A-Za-z]+)?/g)||[]).filter(w=>w.length>=3&&!QUIZ_STOP.has(w.toLowerCase())&&!WordForms.isaBasic(w)&&!isLowValueWord(w))}
function makeQuickQuiz(text,chapterRows,focused){
 const grammar=grammarCloze(text);
 if(grammar.length)return shuffle(grammar)[0];
 const shortlist=[...new Set([...focused.map(n=>n.word),...PhraseFocus.matches(text).map(n=>n.actual)])].filter(w=>text.toLowerCase().includes(w.toLowerCase())&&quizWords(w).length);
 const words=[...new Map(quizWords(text).map(w=>[w.toLowerCase(),w])).values()];
 const all=[...new Map(chapterRows.flatMap(r=>r.en.flatMap(v=>quizWords(v.text))).map(w=>[w.toLowerCase(),w])).values()];
 for(const answer of [...shuffle(shortlist.filter(w=>w.includes(' '))),...shuffle(shortlist.filter(w=>!w.includes(' '))),...shuffle(words)]){
  const count=answer.trim().split(/\s+/).length;
  const source=count>1?[...lessonNotes().map(n=>n.word),...chapterRows.flatMap(r=>r.en.flatMap(v=>PhraseFocus.matches(v.text).map(n=>n.actual))),...Object.values(studyData).flatMap(s=>s.words.map(([,w])=>w))].filter(w=>w.trim().split(/\s+/).length===count):all;
  const others=[...new Map(source.filter(w=>w.toLowerCase()!==answer.toLowerCase()).map(w=>[w.toLowerCase(),w])).values()];
  if(!others.length)continue;
  const at=text.toLowerCase().indexOf(answer.toLowerCase());if(at<0)continue;
  const q={answer,prompt:text.slice(0,at)+'_____'+text.slice(at+answer.length),options:shuffle([answer,...shuffle(others).slice(0,3)])};
  if(validCloze(q))return q;
 }
 return null;
}
function runChapterStudyQuiz(){startLocalQuiz('original');const qs=chapterClozeQuestions(studyData,10,rows);if(!qs.length){$('quizbox').textContent='本章暂无足够的原文测试题。';return}let i=0,correct=0;const complete=quizAttempt('original',qs.length);function next(){$('quizbox').scrollTop=0;if(i>=qs.length){complete(correct);$('quizbox').innerHTML='<div class="meaning">原文测试：'+correct+' / '+qs.length+' 正确</div><p>建议重读答错的经节。</p>';$('quizbox').onclick=null;return}const [v,s]=qs[i],q=s.quiz;$('quizbox').innerHTML='<p>第 '+(i+1)+' / '+qs.length+' 题 · '+escape(info().zh)+' '+chapter+':'+escape(v)+'</p><p>'+clozeInstruction(q)+'</p><p>'+escape(q.prompt)+'</p>'+shuffle(q.options).map(w=>'<button data-choice="'+escape(w)+'">'+escape(w)+'</button>').join('')+'<div id="feedback" role="status"></div>';$('quizbox').onclick=e=>{const b=e.target.closest('[data-choice]');if(!b)return;const ok=b.dataset.choice===q.answer;if(ok)correct++;$('quizbox').querySelectorAll('button').forEach(x=>x.disabled=true);$('feedback').innerHTML='<p>'+(ok?'正确！':'原文答案：'+escape(q.answer))+'</p>'+clozeExplanation(q)+'<button id="next-study-quiz">'+(i+1===qs.length?'查看结果':'下一题')+'</button>';$('next-study-quiz').onclick=()=>{i++;next()};event('quiz',info().zh+' '+chapter+':'+v,ok?'原文填空正确':'原文填空错误',v)}}next()}
function runStudyQuiz(verse){startLocalQuiz('cloze');const original=rows.flatMap(r=>r.en).find(v=>String(v.n)===String(verse));const q=shuffle(grammarCloze(original?.text||''))[0]||studyData[verse]?.quiz;if(!validCloze(q)){$('quizbox').textContent='本节暂无合适的原文填空。';return}const complete=quizAttempt('cloze',1);$('quizbox').innerHTML='<p>'+clozeInstruction(q)+'</p><p>'+escape(q.prompt)+'</p>'+shuffle(q.options).map(w=>'<button data-choice="'+escape(w)+'">'+escape(w)+'</button>').join('')+'<p id="feedback" role="status"></p>';$('quizbox').onclick=e=>{const b=e.target.closest('[data-choice]');if(!b)return;const ok=b.dataset.choice===q.answer;$('feedback').textContent=ok?'正确！':'原文答案：'+q.answer;if(q.explanation)$('feedback').append(document.createElement('br'),q.explanation);$('quizbox').querySelectorAll('button').forEach(z=>z.disabled=true);event('quiz',info().zh+' '+chapter+':'+verse,ok?'原文填空正确':'原文填空错误',verse);complete(ok?1:0)}}
function norm(s){return s.toLowerCase().replace(/’/g,"'")}
function tokens(t,v){
 const deepTerms=notesAt(v).map(n=>n.word),focusTerms=PhraseFocus.matches(t).map(x=>x.actual);
 const recommended=studyAt(v).flatMap(x=>x.study.words.map(pair=>pair[1])).filter(w=>!isLowValueWord(w));
 const terms=[...new Set([...deepTerms,...focusTerms,...recommended.filter(w=>w.includes(' '))].filter(w=>w&&!isLowValueWord(w)))].sort((a,b)=>b.length-a.length);
 const pattern=terms.map(w=>'\\b'+w.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'\\b').join('|');
 const re=new RegExp('('+(pattern?pattern+'|':'')+"[A-Za-z]+(?:[’'][A-Za-z]+)?)",'gi');
 return t.split(re).map((x,i)=>{
  if(i%2===0)return escape(x);
  const basic=isLowValueWord(x),deep=!basic&&deepTerms.some(w=>norm(w)===norm(x)),focus=!basic&&focusTerms.some(w=>norm(w)===norm(x)),known=!basic&&recommended.some(w=>norm(w)===norm(x));
  return '<button class="token'+(deep?' lesson-token':focus?' phrase-token':known?(x.includes(' ')?' phrase-token':' known'):'')+'" data-word="'+escape(x)+'">'+escape(x)+'</button>';
 }).join('');
}
function quizPool(){return [...new Map(lessonNotes().map(n=>[norm(n.word),n])).values()]}
function shuffle(a){a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
function drawLesson(){const ns=lessonNotes();$('chapter-materials').hidden=!ns.length&&!studyChapterSummary()&&!originalGrammar('1');$('chapter-materials').open=false;if(book==='LUK'&&chapter===1&&typeof GRAMMAR!=='undefined'){$('chapter-lesson').hidden=false;$('lesson-quiz').hidden=false;$('lesson-quiz').textContent='本章精讲测试';$('chapter-lesson').innerHTML=studyChapterSummary()+'<h2>本章预设语法精讲 <small>80 节 · 原有语法课程</small></h2><p class="muted">每节点击「精讲 / 语法」查看原有教学内容。原课程学习标记：'+(legacyState?.done?.length||0)+'/80 节。</p>';return;}$('chapter-lesson').hidden=!ns.length&&!studyChapterSummary();$('lesson-quiz').hidden=!ns.length;if(!ns.length){$('chapter-lesson').innerHTML=studyChapterSummary();return}const total=rows.filter(r=>r.en.length).length,covered=new Set(ns.map(n=>n.verse)).size,full=total>0&&covered===total;$('lesson-quiz').textContent='本章精讲测试（'+Math.min(10,quizPool().length)+'题）';const list='<div class="lesson-list">'+ns.map(n=>'<button data-lesson="'+n.verse+'" data-focus-word="'+escape(n.word)+'"><span>'+chapter+':'+n.verse+'</span><strong>'+escape(n.word)+'</strong><small>'+escape(n.meaning)+'</small></button>').join('')+'</div>';$('chapter-lesson').innerHTML=studyChapterSummary()+'<h2>本章英语精讲 <small>'+covered+' / '+total+' 节 · '+(full?'逐节精讲':'重点精讲')+' · 预设讲解</small></h2><p class="muted">点击绿色词组或经文旁的精读入口，按实际需要学习语境、搭配、词形及句法。</p>'+(ns.length>9?'<details class="lesson-details"><summary>展开全部 '+ns.length+' 个知识点</summary>'+list+'</details>':list)}
function openLesson(v,scroll=false,term=''){if(panelOpen)dismissPanel();const n=noteAt(v);if(term&&notesAt(v).some(x=>norm(x.word)===norm(term))){choose(String(v));showWord(term,false)}else if(n&&notesAt(v).length===1&&!phrasesAt(v).length){choose(String(v));showWord(n.word,false)}else openStudy(v);if(scroll)$('v'+v)?.scrollIntoView({block:'start',behavior:'smooth'})}
function merge(d){const map=new Map();for(const lang of ['en','cn'])for(const r of d[lang]){let n=r.n.split('-')[0];let row=map.get(n)||{n,en:[],cn:[]};row[lang].push(r);map.set(n,row)}return [...map.values()].sort((a,b)=>Number(a.n)-Number(b.n))}
function draw(){ $('verses').innerHTML=rows.map(r=>'<article class="verse '+(r.n===active?'selected':'')+'" id="v'+escape(r.n)+'" data-verse="'+escape(r.n)+'"><div class="versehead"><span>'+escape(info().en)+' '+chapter+':'+escape(r.n)+'</span><div class="verse-actions">'+(r.en.length?'<button class="study-btn'+(noteAt(r.n)||originalGrammar(r.n)?' lesson-btn':'')+'" data-study="'+escape(r.n)+'">精读</button>':'')+'<button data-speak="'+escape(r.n)+'">🔊 朗读</button></div></div>'+r.en.map(v=>'<p class="english">'+(v.n!==r.n?'<small>'+escape(v.n)+'</small> ':'')+tokens(v.text,r.n)+'</p>').join('')+( $('cn').checked?r.cn.map(v=>'<p class="chinese">'+(v.n!==r.n?'<small>'+escape(v.n)+'</small> ':'')+escape(v.text)+'</p>').join('')+(r.cn.length?'':'<p class="muted">本译本无独立对应节（可能合并于前节）。</p>'):'')+'</article>').join('')}
async function load(b,c,v='1',scroll=true){const found=books.find(x=>x.id===b);if(!found||!Number.isInteger(c)||c<1||c>found.chapters)return;if(panelOpen)dismissPanel();const id=++serial;restoring=true;clearTimeout(scrollTimer);note('正在加载经文…');try{const r=await fetch('/library-data/'+b+'/'+c+'.json');if(!r.ok)throw Error('章节文件不可用');let d=await r.json();if(d.study_version!==2&&studyRules.stats?.recommendation_schema===2&&(typeof navigator==='undefined'||navigator.onLine!==false)){try{const fresh=await fetch('/library-data/'+b+'/'+c+'.json?study=2',{cache:'reload'});if(fresh.ok){const updated=await fresh.json();if(updated.study_version===2)d=updated}}catch{}}if(id!==serial)return;book=b;chapter=c;active=String(v);studyData=d.study||{};rows=merge(d);if(!rows.some(x=>x.n===active))active=rows[0].n;$('title').textContent=info().zh+' 第 '+chapter+' 章';$('sub').textContent=info().en+' '+chapter;$('edition').textContent=info().testament==='OT'?'旧约 · 中英对照':'新约 · 中英对照';draw();drawLesson();catalog();renderSections();$('chapter-picker').open=false;if(scroll)setDirectory(false);persist();event('visit',info().zh+' '+chapter+':'+active);$('quizbox').replaceChildren();$('quizbox').onclick=null;localQuizType='';quizFinished=false;$('answer').textContent='';$('word').innerHTML='<p class="muted">点击经文中的英文单词或「精读」。</p>';$('pronounce').hidden=$('save').hidden=true;word='';parentPhrase='';syncStudyActions();updatePanelReference();note(offlineRead?'离线阅读 · 账号记录暂不修改':user?'账号已登录':'访客模式，登录后同步');refreshTutor();readerReady=true;if(scroll)requestAnimationFrame(()=>{($('v'+active)||$('title')).scrollIntoView({block:'start'});setTimeout(()=>{if(id===serial)restoring=false},400)});else restoring=false}catch(e){if(id===serial){restoring=false;note('加载失败：'+e.message)}}}
function move(n){const b=info();if(chapter+n>=1&&chapter+n<=b.chapters)return load(book,chapter+n);const next=books[books.indexOf(b)+n];if(next)load(next.id,n>0?1:next.chapters)}
function choose(r){if(active!==r){if(panelOpen)dismissPanel();if(localQuizType==='advanced'||localQuizType==='cloze'){$('quizbox').replaceChildren();$('quizbox').onclick=null;localQuizType='';quizFinished=false;}$('word').replaceChildren();$('pronounce').hidden=$('save').hidden=true;word='';parentPhrase='';syncStudyActions()}active=r;markSection();document.querySelectorAll('.verse').forEach(e=>e.classList.toggle('selected',e.dataset.verse===active));updatePanelReference();persist();refreshTutor();}
function row(){return rows.find(r=>r.n===active)}
let dictionaryCardSerial=0;
function dictionaryContext(w){
 if(typeof BibleDictionary==='undefined'||!BibleDictionary.valid(norm(w)))return null;
 const match=row()?.en.find(v=>(v.text.match(/[A-Za-z]+(?:[’'][A-Za-z]+)?/g)||[]).some(t=>norm(t)===norm(w)));
 return match?{word:w,book,chapter,verse_ref:String(match.n)}:null;
}
function wordCardAlive(ticket,w,b,c,v){
 return panelOpen&&dictionaryCardSerial===ticket&&word===norm(w)&&book===b&&chapter===c&&active===v;
}
function dictionaryExternal(w){
 return typeof BibleDictionary!=='undefined'?BibleDictionary.cambridge(w):'<p><a target="_blank" rel="noopener" href="https://dictionary.cambridge.org/dictionary/english/'+encodeURIComponent(w)+'">Cambridge Dictionary</a></p>';
}
function wordExplanationSlot(){return '<section id="word-explanation" aria-live="polite"></section>'}
function wordExplanationHTML(x){
 const fields=[['本节语境',x.verse_meaning],['圣经背景',x.bible_context],['日常用法',x.common_meaning]];
 return '<h4>AI 语境精讲</h4>'+fields.filter(([,v])=>v).map(([label,v])=>'<h4>'+escape(label)+'</h4><p>'+escape(v)+'</p>').join('')+
 '<div class="study-example"><p>'+escape(x.example_en)+'</p><p>'+escape(x.example_zh)+'</p><button data-example="'+escape(x.example_en)+'">朗读例句</button></div>'+
 (x.memory_tip?'<h4>记忆提示</h4><p>'+escape(x.memory_tip)+'</p>':'');
}
function startWordExplanation(w){
 const context=dictionaryContext(w),ticket=dictionaryCardSerial,b=book,c=chapter,v=active;
 if(context)attachWordExplanation(context,()=>wordCardAlive(ticket,w,b,c,v));
}
async function attachWordExplanation(context,alive){
 const box=$('word-explanation');
 if(!box||!alive())return;
 const current=()=>alive()&&$('word-explanation')===box;
 if(!user||offlineRead){box.textContent='';return}
 const button=(message='')=>{
  if(!current())return;
  box.innerHTML=(message?'<p class="muted">'+escape(message)+'</p>':'')+
   '<button id="word-depth" type="button"'+(!ai?' disabled':'')+'>结合本节深度讲解</button>';
  $('word-depth').onclick=async()=>{
   if(!ai||!current())return;
   $('word-depth').disabled=true;$('word-depth').textContent='生成中…';
   try{
    const d=await request('word-explain',context);
    if(d.quota)tutorQuota=d.quota;
    if(current())box.innerHTML=wordExplanationHTML(d.explanation);
   }catch(err){button(err.message||'暂时无法生成，请稍后重试。')}
  };
 };
 try{
  const d=await request('word-explain?'+new URLSearchParams(context).toString());
  if(!current())return;
  if(d.explanation)box.innerHTML=wordExplanationHTML(d.explanation);
  else button(ai?'':'AI 暂不可用');
 }catch{button(ai?'':'AI 暂不可用')}
}
function showDictionaryWord(w,play){
 const ticket=++dictionaryCardSerial,b=book,c=chapter,v=active;
 const cn=row()?.cn.map(x=>x.text).join(' / ')||'';
 const alive=()=>wordCardAlive(ticket,w,b,c,v);
 const heading=phraseBackButton()+phraseHeading(w)+morphology(w);
 $('word').innerHTML=heading+'<div id="dictionary-basic" aria-live="polite"><p class="muted">正在读取离线词典…</p></div>'+wordExplanationSlot()+dictionaryExternal(w);
 showPanel('study');startWordExplanation(w);if(play)speak(w);if(!restoringWordCard)event('word',word);
 if(typeof BibleDictionary==='undefined')return;
 BibleDictionary.lookup(w).then(result=>{
  if(!alive())return;
  $('dictionary-basic').innerHTML=BibleDictionary.render(result,cn);restoreWordScroll(ticket);
 }).catch(()=>{if(alive()){$('dictionary-basic').innerHTML='<p class="muted">离线词典尚未缓存，请联网后重试。仍可发音、收藏或打开下方词典。</p>';restoreWordScroll(ticket)}});
}
function showWord(w,play=true,fromPhrase=''){
 pendingWordScroll=null;word=norm(w);parentPhrase=fromPhrase;++dictionaryCardSerial;
 const deep=notesAt(active).find(n=>norm(n.word)===word),phrase=phrasesAt(active).find(n=>norm(n.actual)===word);
 if(deep||phrase){showFocus(w,deep||phrase,play);return}
 const x=words.get(word),ruleHit=studyWord(w)||(!x?(surfaceRule(w)||baseRule(w)):null);
 if(ruleHit?.rule){showRuleWord(w,ruleHit,play);return}
 if(!x){showDictionaryWord(w,play);return}
 $('word').innerHTML=phraseBackButton()+phraseHeading(w)+morphology(w)+'<p class="ipa">'+escape(x.ipa)+' · '+escape(x.pos)+'</p><div class="meaning">'+escape(x.meaning)+'</div><h4>词汇库释义</h4><p>'+escape(x.detail||'')+'</p><p class="muted">来自已有词汇库，并非当前经文的专属讲解。</p>'+studyExample(x)+wordExplanationSlot()+dictionaryExternal(w);
 showPanel('study');startWordExplanation(w);if(play)speak(w);if(!restoringWordCard)event('word',word);
}

$('chapter-lesson').onclick=e=>{if(e.target.id==='study-first'){if(studyAt(active).length)openStudy(active);else{const r=rows.find(x=>studyAt(x).length);if(r)openStudy(r.n)}return}const b=e.target.closest('[data-lesson]');if(b)openLesson(Number(b.dataset.lesson),true,b.dataset.focusWord||'')};
$('word').onclick=e=>{const b=e.target.closest('[data-example]'),w=e.target.closest('[data-study-word]'),token=e.target.closest('[data-word]'),r=e.target.closest('[data-return-study]');if(b)speak(b.dataset.example);else if(w)openNestedWord(w.dataset.studyWord,w.dataset.parentPhrase||'');else if(token)openNestedWord(token.dataset.word);else if(r)returnToStudy()};
$('book').onchange=async()=>{await load($('book').value,1,'1',false);$('chapter-picker').open=true};$('chapters').onclick=e=>{const b=e.target.closest('[data-ch]');if(b)load(book,Number(b.dataset.ch))};for(const id of ['prev','prev2'])$(id).onclick=()=>move(-1);$('next').onclick=()=>move(1);$('next2').onclick=completeAndNext;
$('open-panel').onclick=()=>{if(readerReady)openStudy(active)};$('cn').onchange=draw;$('done').onclick=()=>{if(offlineRead){note('联网后再标记学习完成');return}if(rows.length)persist(!progress.done.includes(book+':'+chapter))};$('read').onclick=()=>speak(rows.flatMap(r=>r.en.map(v=>v.text)).join(' '));$('stop').onclick=()=>BibleVoice.stop();$('close').onclick=closePanel;
$('verses').onclick=e=>{const a=e.target.closest('[data-verse]');if(!a)return;if(panelOpen&&!e.target.closest('[data-speak]'))dismissPanel();choose(a.dataset.verse);const w=e.target.closest('[data-word]'),s=e.target.closest('[data-speak]'),n=e.target.closest('[data-lesson]'),p=e.target.closest('[data-study]');if(p)openStudy(p.dataset.study);else if(n)openLesson(Number(n.dataset.lesson));else if(w)showWord(w.dataset.word);else if(s)speak(row().en.map(v=>v.text).join(' '));else openStudy(active)};
$('pronounce').onclick=()=>speak(word);
$('save').onclick=async()=>{
 const w=word;
 if(!w||saved.includes(w)||savingWords.size>0)return;
 if(offlineRead){$('study-save-status').textContent='联网后可同步收藏';return}
 savingWords.add(w);syncStudyActions();$('study-save-status').textContent='';
 try{
  if(user){const s=await request('progress',{saved:{add:[w]}});saved=s.saved}
  else{saved.push(w);guest.saved=saved;local();try{const s=JSON.parse(localStorage.getItem('bible-english-v1')||'{}');s.saved=[...new Set([...(s.saved||[]),w])];localStorage.setItem('bible-english-v1',JSON.stringify(s))}catch{}}
  note(w+' 已加入生词本');
 }catch(e){if(word===w)$('study-save-status').textContent='收藏失败：'+e.message;note(e.message)}
 finally{savingWords.delete(w);syncStudyActions()}
};
function originalQuiz(){if(typeof QUIZZES==='undefined')return;const qs=QUIZZES.map((q,i)=>({q,i})),answers={...(legacyState?.answers||{})};let pos=0;const complete=quizAttempt('legacy',qs.length);function next(){$('quizbox').scrollTop=0;if(pos>=qs.length){const correct=qs.filter(({q,i})=>answers[i]===q[3]).length;complete(correct);$('quizbox').innerHTML='<p>本章精讲测试：'+correct+' / '+qs.length+' 正确</p>';return}const {q,i}=qs[pos];$('quizbox').innerHTML='<p>第 '+(pos+1)+' / '+qs.length+' 题 · 1:'+q[0]+'</p><h4>'+escape(q[1])+'</h4>'+q[2].map((x,j)=>'<button data-old-choice="'+j+'">'+escape(x)+'</button>').join('')+'<div id="feedback"></div>';$('quizbox').onclick=e=>{const b=e.target.closest('[data-old-choice]');if(!b)return;const answer=Number(b.dataset.oldChoice);answers[i]=answer;if(user)request('progress',{answers:{[i]:answer}}).catch(e=>note(e.message));else{try{const old=JSON.parse(localStorage.getItem('bible-english-v1')||'{}');old.answers={...old.answers,[i]:answer};localStorage.setItem('bible-english-v1',JSON.stringify(old))}catch{}}if(legacyState)legacyState.answers=answers;$('quizbox').querySelectorAll('button').forEach(b=>b.disabled=true);$('feedback').innerHTML='<p>'+(answer===q[3]?'正确！':'正确答案：'+escape(q[2][q[3]]))+'</p><p>'+escape(q[4])+'</p><button id="old-quiz-next">下一题</button>';$('old-quiz-next').onclick=()=>{pos++;next()};event('quiz','LUK 1:'+q[0],answer===q[3]?'正确':'错误',q[0])}}next()}
function runLessonQuiz(){startLocalQuiz('lesson');if(originalGrammar('1')){originalQuiz();return}const pool=quizPool(),ns=shuffle(pool).slice(0,10);if(!ns.length)return;let i=0,correct=0;const complete=quizAttempt('lesson',ns.length);function next(){$('quizbox').scrollTop=0;if(i>=ns.length){complete(correct);$('quizbox').innerHTML='<div class="meaning">本章测试：'+correct+' / '+ns.length+' 正确</div><p>可以回到重点经文复习，再重新测试。</p>';return}const n=ns[i],options=shuffle([n.meaning,...shuffle([...new Set(pool.map(x=>x.meaning))].filter(m=>m!==n.meaning)).slice(0,3)]);$('quizbox').innerHTML='<p>第 '+(i+1)+' / '+ns.length+' 题 · '+escape(info()?.en||book)+' '+chapter+':'+n.verse+'</p><h4>'+escape(n.word)+'</h4><p>在该节经文中是什么意思？</p>'+options.map(x=>'<button data-meaning="'+escape(x)+'">'+escape(x)+'</button>').join('')+'<div id="feedback" role="status"></div>';$('quizbox').onclick=e=>{const b=e.target.closest('[data-meaning]');if(!b)return;const ok=b.dataset.meaning===n.meaning;if(ok)correct++;$('quizbox').querySelectorAll('button').forEach(x=>x.disabled=true);$('feedback').innerHTML='<p>'+ (ok?'正确！':'正确答案：'+escape(n.meaning))+'</p><p>'+escape(n.context)+'</p><button id="next-question">'+(i+1===ns.length?'查看结果':'下一题')+'</button>';event('quiz',(info()?.en||book)+' '+chapter+':'+n.verse+' · '+n.word,ok?'正确':'错误',n.verse);$('next-question').onclick=()=>{i++;next()}}}next()};
function runQuickQuiz(){startLocalQuiz('cloze');const text=row()?.en.map(v=>v.text).join(' ')||'',q=makeQuickQuiz(text,rows,notesAt(active));if(!q){$('quizbox').textContent='本节暂无合适的实词或词组填空题。';return}const complete=quizAttempt('cloze',1);$('quizbox').innerHTML='<p>'+clozeInstruction(q)+'</p><p>'+escape(q.prompt)+'</p>'+shuffle(q.options).map(w=>'<button data-option="'+escape(w)+'">'+escape(w)+'</button>').join('')+'<p id="feedback"></p>';$('quizbox').onclick=e=>{if(!e.target.dataset.option)return;const ok=e.target.dataset.option===q.answer;$('feedback').textContent=ok?'回答正确！':'正确答案：'+q.answer;if(q.explanation)$('feedback').append(document.createElement('br'),q.explanation);event('quiz',info().zh+' '+chapter+':'+active,ok?'正确':'错误');$('quizbox').querySelectorAll('button').forEach(b=>b.disabled=true);complete(ok?1:0)}};
// Per-verse, per-mode tutoring: conversation stays in this page session.
// Only bounded recent pairs are transmitted, never usernames or account records.
const TUTOR_MODES={explain:{starter:'请简洁讲解本节最值得学习的英语表达。'},dialogue:{starter:'请开始一段结合本节英文表达的情景对话，一次只问一个问题。'},quiz:{starter:'请出一道中等偏难的开放式英语题，一次只要求完成一个任务，等我回答，不要公布答案。'}};
let panelView='study',panelOpen=false,quizType='original',localQuizType='',dialogueMode='explain';
let quizFinished=false,readerY=null,pendingWordScroll=null,restoringWordCard=false;
const panelStack=[];
function pushPanel(reuseStudy=false){
 if(!panelOpen)return;
 panelStack.push({view:panelView,book,chapter,verse:active,word,parentPhrase,quizType,
  studyScroll:$('study-view').scrollTop||0,quizScroll:$('quizbox').scrollTop||0,
  content:$('word').innerHTML,saveStatus:$('study-save-status').textContent,reuseStudy});
}
function backLabel(){
 const previous=panelStack.at(-1);
 return !previous?'返回经文':previous.view==='quiz'?'返回测验':previous.word?'返回词卡':'返回精读';
}
function openNestedWord(w,phrase=''){
 const previous=panelStack.at(-1);
 if(parentPhrase&&norm(parentPhrase)===norm(w)&&previous?.word===norm(w)){closePanel();return}
 if(panelOpen&&panelView==='study'&&word===norm(w))return;
 pushPanel();showWord(w,true,phrase);
}
function returnToStudy(){
 let target=panelStack.length-1;while(target>=0&&(panelStack[target].view!=='study'||panelStack[target].word))target--;
 if(target>=0){panelStack.splice(target+1);closePanel()}
 else openStudy(active);
}
function restoreWordScroll(ticket){
 if(pendingWordScroll?.ticket===ticket){$('study-view').scrollTop=pendingWordScroll.top;pendingWordScroll=null}
}
function mobilePanel(){return !!window.matchMedia?.('(max-width:1050px)').matches}
function lockReader(){
 if(readerY!==null||!mobilePanel()||!document.body)return;
 readerY=window.scrollY||0;clearTimeout(scrollTimer);
 document.body.classList.add('assistant-open');
 document.body.style.top=-readerY+'px';
}
function unlockReader(){
 if(readerY===null||!document.body)return;
 const y=readerY;readerY=null;
 document.body.classList.remove('assistant-open');document.body.style.top='';
 window.scrollTo?.(0,y);
}
function updatePanelReference(){
 const location=(info()?.zh||book)+' '+chapter;
 $('ref').textContent=panelView==='quiz'?location+' · 章末测验':panelView==='tutor'?'AI 对话 · '+location+':'+active:location+':'+active;
}
function syncQuizFinish(){
 $('quiz-finish').hidden=panelView!=='quiz'||quizType==='ai'||!quizFinished||!!$('next2').disabled;
}
function renderPanel(){
 const view=panelView;
 $('study-view').hidden=view!=='study';
 $('quiz-options').hidden=view!=='quiz';
 $('quiz-type').value=quizType;
 $('quiz-restart').hidden=quizType==='ai';
 $('quizbox').hidden=view!=='quiz'||quizType==='ai';
 $('tutor-section').hidden=view!=='tutor'&&(view!=='quiz'||quizType!=='ai');
 $('ai-fab').hidden=panelOpen&&!$('tutor-section').hidden;
 const label=backLabel();$('close').setAttribute?.('aria-label',label);$('close').textContent='‹ '+label;
 updatePanelReference();syncStudyActions();syncQuizFinish();
 if(!$('tutor-section').hidden)renderTutor();
}
function showPanel(view,restore=false){
 panelView=view;panelOpen=true;$('panel').classList.add('open');lockReader();
 if(!restore)$('study-save-status').textContent='';
 renderPanel();
 if(view==='study'&&!restore)$('study-view').scrollTop=0;
}
function dismissPanel(){
 panelOpen=false;panelStack.length=0;pendingWordScroll=null;panelView='study';word='';parentPhrase='';++dictionaryCardSerial;
 $('panel').classList.remove('open');unlockReader();renderPanel();
}
function closePanel(){
 const previous=panelStack.pop();
 if(!previous||previous.book!==book||previous.chapter!==chapter||previous.verse!==active){dismissPanel();return}
 quizType=previous.quizType;
 if(previous.view==='study'&&!previous.reuseStudy){
  if(previous.word){
   // Rebuild word details to reattach their AJAX handlers; a cached HTML
   // snapshot alone would leave an inactive AI depth button.
   restoringWordCard=true;try{showWord(previous.word,false,previous.parentPhrase)}finally{restoringWordCard=false}
   pendingWordScroll={ticket:dictionaryCardSerial,top:previous.studyScroll};
  }else{
   ++dictionaryCardSerial;word='';parentPhrase='';$('word').innerHTML=previous.content;
   showPanel('study',true);
  }
 }else{
  word=previous.word;parentPhrase=previous.parentPhrase;showPanel(previous.view,true);
 }
 $('study-save-status').textContent=previous.saveStatus;
 $('study-view').scrollTop=previous.studyScroll;$('quizbox').scrollTop=previous.quizScroll;
}
function openFloatingTutor(){
 if(!readerReady||panelOpen&&!$('tutor-section').hidden)return;
 pushPanel(true);gotoTutor(dialogueMode);
}
function startLocalQuiz(type){
 quizFinished=false;quizType=localQuizType=type;showPanel('quiz');$('quizbox').scrollTop=0;
}
function selectQuiz(type,restart=false){
 if(type==='ai'){gotoTutor('quiz');return}
 if(type==='lesson'&&$('lesson-quiz').hidden)type='original';
 quizType=type;showPanel('quiz');
 if(!restart&&localQuizType===type)return;
 if(type==='original')runChapterStudyQuiz();
 else if(type==='lesson')runLessonQuiz();
 else if(type==='cloze')runQuickQuiz();
 else runAdvancedPractice();
}
$('ai-fab').onclick=openFloatingTutor;
$('quiz-next-chapter').onclick=completeAndNext;
function completeAndNext(){if(!offlineRead)persist(true);move(1)}
$('quiz-type').onchange=e=>selectQuiz(e.target.value);
$('quiz-restart').onclick=()=>selectQuiz(quizType,true);
let tutorMode='explain',tutorQuota=null,tutorBusy=false,tutorError='',practiceCursor=0,practiceKey='';
const tutorThreads=new Map();
function tutorKey(){return book+':'+chapter+':'+active+':'+tutorMode}
function tutorThread(key=tutorKey()){
 if(!tutorThreads.has(key)){if(tutorThreads.size>=12)tutorThreads.delete(tutorThreads.keys().next().value);tutorThreads.set(key,[])}
 return tutorThreads.get(key)
}
function tutorHistory(messages){let recent=messages.slice(-8).map(m=>({role:m.role,content:m.content.slice(0,m.role==='user'?1500:6000)}));while(recent.reduce((n,m)=>n+m.content.length,0)>18000)recent=recent.slice(2);return recent}
function renderTutor(){
 const thread=tutorThreads.get(tutorKey())||[];
 $('tutor-mode').value=dialogueMode;
 $('tutor-mode').hidden=tutorMode==='quiz';
 $('tutor-quota').textContent=tutorQuota?'今日剩 '+tutorQuota.remaining+'/'+tutorQuota.limit+' 次':'';
 $('tutor-messages').innerHTML=thread.filter(m=>!m.starter).map(m=>'<div class="tutor-message '+m.role+'"><small>'+(m.role==='user'?'你':'英语老师')+'</small><div>'+escape(m.content).replace(/\*\*([^*\n]+)\*\*/g,'<strong>$1</strong>')+'</div></div>').join('');
 $('tutor-start').hidden=!ai||thread.length>0;
 $('tutor-start').textContent=tutorMode==='dialogue'?'开始情景对话':tutorMode==='quiz'?'开始进阶测验':'请老师精讲';
 $('tutor-reset').hidden=!ai||thread.length===0;
 $('tutor-send').disabled=tutorBusy;$('tutor-reset').disabled=tutorBusy;$('tutor-start').disabled=tutorBusy;
 $('question').placeholder=tutorMode==='explain'?'输入问题…':'输入英文回答…';
 $('answer').textContent=tutorBusy?'英语老师正在思考…':tutorError;
}
function setTutorMode(mode){if(!Object.prototype.hasOwnProperty.call(TUTOR_MODES,mode)||mode===tutorMode)return;tutorMode=mode;if(mode!=='quiz')dialogueMode=mode;tutorError='';$('question').value='';renderTutor()}
let tutorLocation='';
function refreshTutor(){const k=tutorKey();if(k!==tutorLocation){tutorLocation=k;tutorError='';$('question').value=''}renderTutor()}
function gotoTutor(mode=tutorMode){setTutorMode(mode);if(mode==='quiz'){quizType='ai';showPanel('quiz')}else showPanel('tutor')}
async function submitTutor(question,starter=false){
 question=String(question||'').trim();if(!ai){gotoTutor();return}if(tutorBusy||!question||question.length>1500)return;
 if(tutorQuota&&tutorQuota.remaining<=0){tutorError='今日 AI 问答额度已用完，请明天再来。管理员可调整限额。';renderTutor();return}
 const key=tutorKey(),thread=tutorThread(key),context={book,chapter,verse:Number(active),mode:tutorMode,history:tutorHistory(thread),question};
 tutorBusy=true;tutorError='';thread.push({role:'user',content:question,starter});$('question').value='';renderTutor();
 try{
  const d=await request('ask',context);
  thread.push({role:'assistant',content:d.answer});if(thread.length>24)thread.splice(0,thread.length-24);
  if(d.quota)tutorQuota=d.quota;
 }catch(err){
  if(thread.at(-1)?.role==='user')thread.pop();
  tutorError=err.message||'暂时无法连接英语老师。';
  if(key===tutorKey())$('question').value=question;
  try{const d=await request('config');if(d.quota)tutorQuota=d.quota}catch{}
 }finally{tutorBusy=false;renderTutor();if(key===tutorKey()){const messages=$('tutor-messages'),latest=messages.lastElementChild;if(latest&&messages.getBoundingClientRect)messages.scrollTop+=latest.getBoundingClientRect().top-messages.getBoundingClientRect().top}}
}
$('tutor-mode').onchange=e=>setTutorMode(e.target.value);
$('tutor-start').onclick=()=>submitTutor(TUTOR_MODES[tutorMode].starter,true);
$('tutor-reset').onclick=()=>{if(tutorBusy)return;tutorThreads.delete(tutorKey());$('question').value='';tutorError='';renderTutor()};
$('askform').onsubmit=e=>{e.preventDefault();submitTutor($('question').value)};
function makePractice(r,ns,index){
 if(!r||!r.en?.length)return null;
 const text=r.en.map(x=>x.text).join(' '),cn=r.cn.map(x=>x.text).join(' / '),questions=[];
 for(const n of ns){
  if(n.example&&n.translation)questions.push({kind:'情景翻译',question:'请用本节表达或自然替代说法，将以下句子译成英文：\n'+n.translation,answer:n.example,explanation:n.modern||n.contrast||n.context,target:n.word});
  if(n.grammar)questions.push({kind:'语法分析',question:'请用自己的话解释「'+n.word+'」在本节的词形、句法结构及作用。',answer:n.grammar,explanation:n.context,target:n.word});
  if(n.context)questions.push({kind:'用法辨析',question:'请解释「'+n.word+'」在经文中的意思，再写一句自然的英文日常例句。',answer:[n.meaning,n.example,n.translation].filter(Boolean).join('\n'),explanation:[n.contrast,n.modern].filter(Boolean).join(' ')||n.context,target:n.word});
 }
 if(questions.length)return questions[index%questions.length];
 if(cn&&index%2===0)return {kind:'整句翻译',question:'先不看原文，把这节中文译成英文：\n'+cn,answer:text,explanation:'WEB Updated 原文是参考之一，意思和语法正确的其他译法也可以。',target:''};
 return {kind:'句式改写',question:'试着用现代自然英语改写当前英文经文（保留原义），并解释一处你认为重要的语法或搭配。',answer:text,explanation:'以上仅为原文参照，不是唯一改写答案。可请 AI 老师逐句点评。',target:''};
}
function runAdvancedPractice(next=false){
 startLocalQuiz('advanced');
 const k=book+':'+chapter+':'+active;
 if(k!==practiceKey){practiceKey=k;practiceCursor=0}else if(next)practiceCursor++;
 const q=makePractice(row(),notesAt(active),practiceCursor);if(!q){$('quizbox').textContent='请先选择含英文的经文。';return}
 $('quizbox').onclick=null;
 $('quizbox').innerHTML='<div class="practice-card"><small>'+escape(q.kind)+' · '+escape((info()?.zh||book)+' '+chapter+':'+active)+'</small><h4>'+escape(q.question)+'</h4><label for="advanced-reply">你的答案</label><textarea id="advanced-reply" maxlength="900" rows="4" placeholder="先用自己的话回答…"></textarea><button id="advanced-reveal">查看参考答案并自评</button>'+(ai?'<button id="advanced-ai">请 AI 老师点评</button>':'')+'<div id="advanced-result" role="status"></div><button class="secondary" id="advanced-next">换一道进阶题</button></div>';
 $('advanced-reveal').onclick=()=>{
  const a=$('advanced-reply').value.trim();if(!a){$('advanced-result').textContent='先尝试写出自己的答案，再查看解析。';return}
  $('advanced-result').innerHTML='<div class="practice-answer"><strong>参考答案（不要求逐字一致）</strong><p>'+escape(q.answer)+'</p><p>'+escape(q.explanation)+'</p></div>';
  event('quiz',(info()?.zh||book)+' '+chapter+':'+active,'完成开放式练习（自评）');quizFinished=true;syncQuizFinish();
 };
 if(ai)$('advanced-ai').onclick=()=>{const a=$('advanced-reply').value.trim();if(!a){$('advanced-result').textContent='请先输入你的答案。';return}
  const msg=('请点评我的开放式英语练习。题目：'+q.question+'\n我的答案：'+a).slice(0,1500);gotoTutor('quiz');submitTutor(msg)
 };
 $('advanced-next').onclick=()=>runAdvancedPractice(true);
}

function openCurrentQuiz(){if(!readerReady)return;if(panelOpen)dismissPanel();selectQuiz('original')}
$('chapter-quiz').onclick=openCurrentQuiz;
function currentViewportVerse(){const vh=window.innerHeight,top=(document.querySelector('header')?.getBoundingClientRect().bottom||65)+10;const cards=[...document.querySelectorAll('.verse')];const first=cards.find(c=>{const r=c.getBoundingClientRect();return r.bottom>top&&r.top<Math.max(top+20,vh*.55)});return first?.dataset.verse}
function trackScroll(){if(!readerReady||restoring||document.hidden||panelOpen)return;clearTimeout(scrollTimer);scrollTimer=setTimeout(()=>{if(restoring||panelOpen)return;const v=currentViewportVerse();if(v&&v!==active){active=v;markSection();document.querySelectorAll('.verse').forEach(e=>e.classList.toggle('selected',e.dataset.verse===active));updatePanelReference();persist();refreshTutor();const k=book+':'+chapter+':'+active;if(k!==lastScrollEvent){lastScrollEvent=k;event('visit',info().zh+' '+chapter+':'+active)}}},400)}
if(typeof window.addEventListener==='function'){window.addEventListener('scroll',trackScroll,{passive:true});window.addEventListener('hashchange',()=>{if(!readerReady)return;const h=location.hash.slice(1);if(['profile','words'].includes(h)){location.replace('/learning.html#'+h);return}if(['quiz','review'].includes(h)){history.replaceState(null,'',ReadingPosition.hash({book,chapter,verse:active}));openCurrentQuiz();return}const p=ReadingPosition.start(location.hash,books,progress.last,legacyState);if(p.book!==book||p.chapter!==chapter||String(p.verse)!==active)load(p.book,p.chapter,p.verse,true)})}
function applyReaderPrefs(p){if(!p)return;document.documentElement.dataset.theme=p.theme==='dark'||p.theme==='light'?p.theme:'system';if([18,21,24,27,30].includes(p.fontSize))document.documentElement.style.setProperty('--reader-font-size',p.fontSize+'px');$('cn').checked=p.showCN!==false}

(async()=>{try{const oldRoute=location.hash.slice(1);if(['profile','words'].includes(oldRoute)){location.replace('/learning.html#'+oldRoute);return}const quizOnOpen=oldRoute==='quiz'||oldRoute==='review';let c=await fetch('/library-data/index.json');if(!c.ok)throw Error('经文目录未导入');const index=await c.json();books=index.books;studyStats=index.study||null;if(studyStats){try{const rr=await fetch('/library-data/study-rules.json');if(rr.ok)studyRules=await rr.json()}catch{}}$('book').innerHTML=['OT','NT'].map(t=>'<optgroup label="'+(t==='OT'?'旧约':'新约')+'">'+books.filter(b=>b.testament===t).map(b=>'<option value="'+b.id+'">'+escape(b.zh)+' · '+escape(b.en)+'</option>').join('')+'</optgroup>').join('');progress={last:guest.last,done:guest.done};saved=guest.saved;try{saved=[...new Set([...saved,...(JSON.parse(localStorage.getItem('bible-english-v1')||'{}').saved||[])])]}catch{}let me;try{me=await request('me')}catch(e){offlineRead=true;me={user:null,state:null};try{progress.last=JSON.parse(localStorage.getItem('bible-offline-position')||'null')||progress.last}catch{}}
user=me.user;if(user?.must_change){location.replace('/password.html');return}
const announcement=$('announcement');if(announcement){announcement.textContent=me.announcement||'';announcement.hidden=!me.announcement}
if(user){try{progress=await request('library')}catch(e){offlineRead=true;user=null;try{progress.last=JSON.parse(localStorage.getItem('bible-offline-position')||'null')||progress.last}catch{}}legacyState=me.state;saved=me.state.saved;$('account').textContent='我的学习'}else{try{legacyState=JSON.parse(localStorage.getItem('bible-english-v1')||'{}')}catch{}}
applyReaderPrefs(legacyState);if(offlineRead){$('done').disabled=true;$('aihint').textContent='离线阅读 · 联网后使用 AI 老师'}
try{let cfg=await request('config');ai=cfg.ai&&!!user&&!offlineRead;tutorQuota=cfg.quota||null;$('askform').hidden=!ai;$('tutor-controls').hidden=!ai;$('aihint').textContent=ai?'问题发送给 AI 服务，请勿输入敏感信息。':cfg.ai?'登录后使用 AI。':'AI 暂不可用，可自主练习。'}catch{}
const start=ReadingPosition.start(location.hash,books,progress.last,legacyState);
await load(start.book,start.chapter,start.verse||'1',true);if(quizOnOpen)openCurrentQuiz()
}catch(e){note(e.message)}})();

if(window.visualViewport&&document.documentElement?.style){
 const resizePanel=()=>{
  const vv=window.visualViewport,style=document.documentElement.style;
  style.setProperty('--assistant-viewport',vv.height+'px');
  style.setProperty('--assistant-keyboard',Math.max(0,window.innerHeight-vv.height-vv.offsetTop)+'px');
 };
 window.visualViewport.addEventListener('resize',resizePanel);
 window.visualViewport.addEventListener('scroll',resizePanel);
 resizePanel();
}
if(typeof navigator!=='undefined'&&'serviceWorker' in navigator&&window.isSecureContext)navigator.serviceWorker.register('/sw.js').catch(()=>{});
