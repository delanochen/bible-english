/* No network, no browser dependency: validate lesson data and reader rendering. */
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const root=path.join(__dirname,'..','site'), nodes=new Map();
function node(id){if(!nodes.has(id))nodes.set(id,{hidden:false,innerHTML:'',textContent:'',classList:{add(){},remove(){},toggle(){}},replaceChildren(){this.innerHTML=''},querySelectorAll(){return []}});return nodes.get(id)}
const context=vm.createContext({document:{getElementById:node,querySelectorAll:()=>[]},localStorage:{getItem:()=>null,setItem(){}},fetch:()=>new Promise(()=>{}),window:{},history:{replaceState(){}},console});
for(const name of ['verses.js','lessons.js','vocab.js','luke-lessons.js','context-lessons.js','phrase-focus.js','word-forms.js','reading-position.js','chapter-sections.js','bible.js'])vm.runInContext(fs.readFileSync(path.join(root,name),'utf8'),context);
vm.runInContext(`
  globalThis.testNotes=LUKE_NOTES;
  globalThis.validate=(ch,v,term)=>{book='LUK';chapter=ch;active=String(v);rows=[{n:String(v),en:[{n:String(v),text:term}],cn:[]}];drawLesson();showWord(term,false);return {highlight:tokens(term,String(v)),card:$('word').innerHTML,overview:$('chapter-lesson').innerHTML};};
`,context);
const entries=context.testNotes;assert.equal(entries.length,194);
for(let ch=2;ch<=24;ch++){
 const list=entries.filter(n=>n.chapter===ch);assert.equal(list.length,ch===2?52:ch===3?38:ch===4?44:3);
 assert.equal(new Set(list.map(n=>n.verse)).size,list.length);
 for(const n of list){
  for(const k of ['word','ipa','pos','meaning','context','contrast','grammar','example','translation'])assert(n[k],ch+' '+k);
  const r=context.validate(ch,n.verse,n.word);
  assert(r.highlight.includes('lesson-token'));assert(r.card.includes('语法拆解'));assert(r.card.includes('预设精讲'));assert(r.overview.includes(n.word));
 }
}
console.log('PASS: 23 chapters, 194 notes, full verse coverage for Luke 2–4, phrase highlighting, lesson cards and chapter outlines.');
// Test non-Luke generated study material, preserving curated precedence.
vm.runInContext(`
book='GEN';chapter=1;active='1';books=[{id:'GEN',zh:'创世记',en:'Genesis',chapters:50,testament:'OT'}];
rows=[{n:'1',en:[{n:'1',text:'In the beginning, God created the heavens and the earth.'}],cn:[{n:'1',text:'起初，神创造天地。'}]}];
studyRules={vocab:[{label:'in the beginning',form:'时间短语',meaning:'在起初',contrast:'at the beginning 指某事开始时。',example:'In the beginning, it was hard.',translation:'刚开始时很难。'}],grammar:[{label:'介词短语',cue:'辨认介词和其宾语。',example:'In the morning, she left.',translation:'早上她出发了。'}]};
studyData={'1':{words:[[0,'In the beginning']],grammar:[[0,'In']],segments:['In the beginning,','God created the heavens and the earth.'],quiz:{prompt:'In the _____, God created the heavens and the earth.',answer:'beginning',options:['beginning','heavens','created']}}};
drawLesson();
globalThis.generatedSummary=$('chapter-lesson').innerHTML;
openStudy('1');globalThis.generatedCard=$('word').innerHTML;
showWord('In the beginning',false);globalThis.ruleCard=$('word').innerHTML;
`,context);
assert(context.generatedSummary.includes('1 / 1'));
assert(context.generatedCard.includes('原文分组朗读')&&context.generatedCard.includes('语法观察')&&context.generatedCard.includes('起初，神创造天地'));
assert(context.ruleCard.includes('规则词汇提示')&&context.ruleCard.includes('在起初'));
console.log('PASS: full-Bible generated study panel and contextual rule lookup.');
vm.runInContext(`
book='MAT';chapter=1;active='18';rows=[{n:'18',en:[{n:'18',text:'Mary was engaged to Joseph.'}],cn:[]}];studyData={};studyRules={vocab:[],grammar:[]};
showWord('engaged',false);globalThis.morphCard=$('word').innerHTML;globalThis.simpleTokens=tokens('and of the engaged', '18');
`,context);
assert(context.morphCard.includes('engaged → engage')&&context.morphCard.includes('订婚'));
assert(!context.simpleTokens.includes('data-word="and"')&&!context.simpleTokens.includes('data-word="of"')&&context.simpleTokens.includes('data-word="engaged"'));
console.log('PASS: Matthew 1:18 word form visible, simple words not selectable.');

vm.runInContext(`book='LUK';chapter=1;active='1';rows=[{n:'1',en:[{n:'1',text:'Since many have undertaken'}],cn:[]}];studyData={};drawLesson();globalThis.firstChapter=$('chapter-lesson').innerHTML;globalThis.firstGrammar=originalGrammar('1');`,context);
assert(context.firstChapter.includes('80 节')&&context.firstGrammar.includes('现在完成时'));
console.log('PASS: original Luke 1 grammar integrated into unified chapter.');
vm.runInContext(`
book='MAT';chapter=1;active='19';books=[{id:'MAT',zh:'马太福音',en:'Matthew',chapters:28,testament:'NT'}];
rows=[{n:'19',en:[{n:'19',text:'Joseph, her husband, being a righteous man, and not willing to make her a public example, intended to put her away secretly.'}],cn:[]}];studyData={};
globalThis.matNotes=CONTEXT_NOTES;globalThis.surfaces=tokens(rows[0].en[0].text,'19');
openStudy('19');globalThis.matFocus=$('word').innerHTML;
showWord('make her a public example',false);globalThis.matCard=$('word').innerHTML;
book='GEN';active='1';rows=[{n:'1',en:[{n:'1',text:'Our work was in vain.'}],cn:[]}];showWord('in vain',false);globalThis.phraseCard=$('word').innerHTML;
`,context);
assert.equal(context.matNotes.length,40);
assert.equal(new Set(context.matNotes.map(n=>n.verse)).size,25);
assert(context.surfaces.includes('data-word="make her a public example"')&&context.surfaces.includes('data-word="put her away secretly"'));
assert(context.matFocus.includes('本节重点精讲')&&context.matFocus.includes('make her a public example'));
for(const label of ['字面拆解','上下文词义与翻译','现代英语怎么说','近义词','语法拆解','日常英语例句'])assert(context.matCard.includes(label),label);
assert(context.matCard.includes('以警戒')&&context.matCard.includes('Cambridge'));
assert(context.phraseCard.includes('通用用法，非经节专属审校')&&context.phraseCard.includes('徒劳'));
console.log('PASS: Matthew 1 all 25 verses/40 cards, multi-phrase tokens, modern usage, and separate reusable phrase guidance.');
