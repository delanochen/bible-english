/* No network, no browser dependency: validate lesson data and reader rendering. */
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const root=path.join(__dirname,'..','site'), nodes=new Map();
function node(id){if(!nodes.has(id))nodes.set(id,{hidden:false,innerHTML:'',textContent:'',classList:{add(){},remove(){},toggle(){}},replaceChildren(){this.innerHTML=''},querySelectorAll(){return []}});return nodes.get(id)}
const context=vm.createContext({document:{getElementById:node,querySelectorAll:()=>[]},localStorage:{getItem:()=>null,setItem(){}},fetch:()=>new Promise(()=>{}),window:{},history:{replaceState(){}},console});
for(const name of ['verses.js','lessons.js','vocab.js','luke-lessons.js','context-lessons.js','phrase-focus.js','word-forms.js','dictionary.js','reading-position.js','chapter-sections.js','bible.js'])vm.runInContext(fs.readFileSync(path.join(root,name),'utf8'),context);
vm.runInContext(`
  globalThis.testNotes=LUKE_NOTES;
  globalThis.validate=(ch,v,term)=>{book='LUK';chapter=ch;active=String(v);rows=[{n:String(v),en:[{n:String(v),text:term}],cn:[]}];drawLesson();showWord(term,false);return {highlight:tokens(term,String(v)),card:$('word').innerHTML,overview:$('chapter-lesson').innerHTML};};
`,context);
const entries=context.testNotes;
const all=vm.runInContext("[...LUKE_NOTES.map(n=>({...n,book:'LUK'})),...CONTEXT_NOTES]",context);
const key=n=>[n.book,n.chapter,n.verse,n.word.toLowerCase()].join(':');
assert.equal(new Set(all.map(key)).size,all.length,'duplicate lesson cards');
const completed=[['LUK',2,52],['LUK',3,38],['LUK',4,44],['LUK',5,39],['MAT',1,25]];
for(const [b,ch,last] of completed){
 const verses=new Set(all.filter(n=>n.book===b&&n.chapter===ch).map(n=>n.verse));
 for(let v=1;v<=last;v++)assert(verses.has(v),b+' '+ch+':'+v+' lacks a curated card');
}
for(const n of all){
 assert(/^[A-Z0-9]{3}$/.test(n.book)&&Number.isInteger(n.chapter)&&n.chapter>0&&Number.isInteger(n.verse)&&n.verse>0,key(n));
 for(const k of ['word','ipa','pos','meaning','context'])assert(typeof n[k]==='string'&&n[k].trim(),key(n)+' '+k);
 // Production/generated sources are verified when present. CI still checks schema and known coverage.
 const file=path.join(root,'library-data',n.book,n.chapter+'.json');
 if(fs.existsSync(file)){
  const verse=JSON.parse(fs.readFileSync(file,'utf8')).en.find(v=>v.n.split('-')[0]===String(n.verse));
  assert(verse&&verse.text.toLowerCase().replace(/’/g,"'").includes(n.word.toLowerCase().replace(/’/g,"'")),key(n)+' not in WEB');
 }
}
for(const n of entries){
 const r=context.validate(n.chapter,n.verse,n.word);
 if(vm.runInContext('isLowValueWord('+JSON.stringify(n.word)+')',context))assert(!r.highlight.includes('lesson-token')&&r.highlight.includes('data-word='));else assert(r.highlight.includes('lesson-token'));assert(r.card.includes('预设精讲'));assert(r.overview.includes(n.word));
}
console.log('PASS: unique cards, valid fields, reviewed chapter coverage, source and legacy rendering.');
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
assert(context.generatedCard.includes('朗读原文')&&context.generatedCard.includes('语法观察')&&context.generatedCard.includes('起初，神创造天地'));
assert(context.ruleCard.includes('规则词汇提示')&&context.ruleCard.includes('在起初'));
console.log('PASS: full-Bible generated study panel and contextual rule lookup.');
vm.runInContext(`
book='MAT';chapter=1;active='18';rows=[{n:'18',en:[{n:'18',text:'Mary was engaged to Joseph.'}],cn:[]}];studyData={};studyRules={vocab:[],grammar:[]};
showWord('engaged',false);globalThis.morphCard=$('word').innerHTML;globalThis.simpleTokens=tokens('and of the engaged', '18');
`,context);
assert(context.morphCard.includes('engaged → engage')&&context.morphCard.includes('订婚'));
assert(context.simpleTokens.includes('class="token" data-word="and"')&&context.simpleTokens.includes('class="token" data-word="of"')&&context.simpleTokens.includes('data-word="engaged"'));
console.log('PASS: Matthew 1:18 word form visible, simple words selectable without highlighting.');

vm.runInContext(`book='LUK';chapter=1;active='1';rows=[{n:'1',en:[{n:'1',text:'Since many have undertaken'}],cn:[]}];studyData={};drawLesson();globalThis.firstChapter=$('chapter-lesson').innerHTML;globalThis.firstGrammar=originalGrammar('1');`,context);
assert(context.firstChapter.includes('80 节')&&context.firstGrammar.includes('现在完成时'));
console.log('PASS: original Luke 1 grammar integrated into unified chapter.');
vm.runInContext(`
book='MAT';chapter=1;active='19';books=[{id:'MAT',zh:'马太福音',en:'Matthew',chapters:28,testament:'NT'}];
rows=[{n:'19',en:[{n:'19',text:'Joseph, her husband, being a righteous man, and not willing to make her a public example, intended to put her away secretly.'}],cn:[]}];studyData={};
globalThis.matNotes=CONTEXT_NOTES.filter(n=>n.book==='MAT'&&n.chapter===1);globalThis.surfaces=tokens(rows[0].en[0].text,'19');
openStudy('19');globalThis.matFocus=$('word').innerHTML;
showWord('make her a public example',false);globalThis.matCard=$('word').innerHTML;
book='GEN';active='1';rows=[{n:'1',en:[{n:'1',text:'Our work was in vain.'}],cn:[]}];showWord('in vain',false);globalThis.phraseCard=$('word').innerHTML;
`,context);

assert(new Set(context.matNotes.map(n=>n.verse)).size>=25);
assert(context.surfaces.includes('data-word="make her a public example"')&&context.surfaces.includes('data-word="put her away secretly"'));
assert(context.matFocus.includes('本节重点精讲')&&context.matFocus.includes('make her a public example'));
assert(context.matFocus.includes('verse-focus')&&context.matFocus.includes('字面拆解'));
for(const label of ['字面拆解','上下文词义与翻译','现代英语怎么说','近义词','语法拆解','日常英语例句'])assert(context.matCard.includes(label),label);
assert(context.matCard.includes('以警戒')&&context.matCard.includes('Cambridge'));
assert(context.phraseCard.includes('通用用法，非经节专属审校')&&context.phraseCard.includes('徒劳'));
console.log('PASS: Matthew 1 all 25 verses, multi-phrase tokens, modern usage, and separate reusable phrase guidance.');

const chapter5Path=path.join(root,'library-data','LUK','5.json');
const hasChapter5=fs.existsSync(chapter5Path);
const chapter5=hasChapter5?JSON.parse(fs.readFileSync(chapter5Path,'utf8')).en:null;
const luk5=vm.runInContext("CONTEXT_NOTES.filter(n=>n.book==='LUK'&&n.chapter===5)",context);

assert.equal(new Set(luk5.map(n=>n.verse)).size,39);
assert.deepEqual([...new Set(luk5.map(n=>n.verse))],Array.from({length:39},(_,i)=>i+1));
assert.equal(new Set(luk5.map(n=>n.verse+':'+n.word)).size,luk5.length);
for(const n of luk5){
 for(const k of ['word','ipa','pos','meaning','context'])assert(n[k],n.verse+' '+k);
 const full=chapter5?.find(v=>Number(v.n)===n.verse)?.text||n.word;
 assert(full.toLowerCase().includes(n.word.toLowerCase()),n.verse+' '+n.word);
 const r=context.validate(5,n.verse,full);
 assert(r.highlight.includes('data-word="'+n.word+'"')||r.highlight.toLowerCase().includes(('data-word="'+n.word+'"').toLowerCase()),n.word);
 vm.runInContext(`showWord(${JSON.stringify(n.word)},false);globalThis.luk5Card=$('word').innerHTML;`,context);
 assert(context.luk5Card.includes('上下文词义与翻译'),n.verse);
 for(const [field,label] of [['literal','字面拆解'],['modern','现代英语怎么说'],['contrast','近义词'],['grammar','语法拆解'],['example','日常英语例句']])if(n[field])assert(context.luk5Card.includes(label),n.verse+' '+label);
}
vm.runInContext("book='LUK';chapter=5;globalThis.luk5Quiz=quizPool();",context);
assert.equal(context.luk5Quiz.length,new Set(luk5.map(n=>n.word.toLowerCase().replace(/’/g,"'"))).size);
console.log('PASS: all Luke 5 verses, flexible fields, focus rendering and quiz pool; actual card total '+all.length+'; source match '+(hasChapter5?'checked':'generated source absent'));

vm.runInContext(`book='MAT';chapter=1;active='18';rows=[{n:'18',en:[{n:'18',text:'Mary was engaged to Joseph.'}],cn:[]}];draw();globalThis.unified=$('verses').innerHTML;globalThis.flex=focusCard({context:'实际含义',meaning:'测试',word:'test'});`,context);
assert.equal((context.unified.match(/data-study="18"/g)||[]).length,1);
assert(!context.unified.includes('data-lesson="18"'));
assert(context.flex.includes('实际含义')&&!context.flex.includes('现代英语怎么说')&&!context.flex.includes('近义词')&&!context.flex.includes('日常英语例句'));
console.log('PASS: single verse study entry and genuinely optional focused explanation fields.');

// Matthew 2: the full expression is primary, while elementary component
// suggestions are suppressed even on cached chapter data produced by an older compiler.
vm.runInContext(`
book='MAT';chapter=2;active='1';books=[{id:'MAT',zh:'马太福音',en:'Matthew',chapters:28,testament:'NT'}];
rows=[{n:'1',en:[{n:'1',text:'Now when Jesus was born in Bethlehem of Judea in the days of King Herod, behold, wise men from the east came to Jerusalem, saying,'}],cn:[]}];
studyRules={vocab:[{label:'men',meaning:'人，男子'},{label:'days',meaning:'日，天'},{label:'came',meaning:'来'},{label:'behold',meaning:'看哪',form:'感叹词'}],grammar:[]};
studyData={'1':{words:[[0,'men'],[1,'days'],[2,'came'],[3,'behold']],grammar:[],segments:[rows[0].en[0].text],quiz:null}};
globalThis.magiTokens=tokens(rows[0].en[0].text,'1');
openStudy('1');globalThis.magiStudy=$('word').innerHTML;
showWord('wise men',false);globalThis.magiCard=$('word').innerHTML;
globalThis.otherWise=PhraseFocus.matches('The wise man gives advice.')[0];
globalThis.basicExamples=quizWords('men man days came behold');
`,context);
assert(context.magiTokens.includes('data-word="wise men"'));
assert(context.magiStudy.includes('东方博士')&&context.magiStudy.includes('in the days of'));
for(const w of ['men','days','came'])assert(!context.magiStudy.includes('class="study-word" data-study-word="'+w+'"'));
assert(context.magiStudy.includes('data-study-word="behold"'));
assert(context.magiCard.includes('Magi')&&context.magiCard.includes('不是现代获得博士学位的人')&&context.magiCard.includes('data-study-word="men"'));
assert(context.otherWise.meaning.includes('有智慧的人'));
assert.deepEqual(Array.from(context.basicExamples),['behold']);
assert.deepEqual(Array.from(all.filter(n=>n.book==='MAT'&&n.chapter===2&&n.word==='wise men').map(n=>n.verse)),[1,7,16]);
console.log('PASS: context-specific Magi, generic wise man, full phrase priority and suppression of easy standalone words.');
