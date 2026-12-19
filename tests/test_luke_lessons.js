/* No network, no browser dependency: validate lesson data and reader rendering. */
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const root=path.join(__dirname,'..','site'), nodes=new Map();
function node(id){if(!nodes.has(id))nodes.set(id,{hidden:false,innerHTML:'',textContent:'',classList:{add(){},remove(){},toggle(){}},replaceChildren(){this.innerHTML=''},querySelectorAll(){return []}});return nodes.get(id)}
const context=vm.createContext({document:{getElementById:node,querySelectorAll:()=>[]},localStorage:{getItem:()=>null,setItem(){}},fetch:()=>new Promise(()=>{}),window:{},history:{replaceState(){}},console});
for(const name of ['verses.js','lessons.js','vocab.js','luke-lessons.js','word-forms.js','reading-position.js','chapter-sections.js','bible.js'])vm.runInContext(fs.readFileSync(path.join(root,name),'utf8'),context);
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
