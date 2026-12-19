/* No network, no browser dependency: validate lesson data and reader rendering. */
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const root=path.join(__dirname,'..','site'), nodes=new Map();
function node(id){if(!nodes.has(id))nodes.set(id,{hidden:false,innerHTML:'',textContent:'',classList:{add(){},remove(){},toggle(){}},replaceChildren(){this.innerHTML=''},querySelectorAll(){return []}});return nodes.get(id)}
const context=vm.createContext({document:{getElementById:node,querySelectorAll:()=>[]},localStorage:{getItem:()=>null,setItem(){}},fetch:()=>new Promise(()=>{}),window:{},console});
for(const name of ['vocab.js','luke-lessons.js','bible.js'])vm.runInContext(fs.readFileSync(path.join(root,name),'utf8'),context);
vm.runInContext(`
  globalThis.testNotes=LUKE_NOTES;
  globalThis.validate=(ch,v,term)=>{book='LUK';chapter=ch;active=String(v);rows=[{n:String(v),en:[{n:String(v),text:term}],cn:[]}];drawLesson();showWord(term,false);return {highlight:tokens(term,String(v)),card:$('word').innerHTML,overview:$('chapter-lesson').innerHTML};};
`,context);
const entries=context.testNotes;assert.equal(entries.length,153);
for(let ch=2;ch<=24;ch++){
 const list=entries.filter(n=>n.chapter===ch);assert.equal(list.length,ch===2?52:ch===3?38:3);
 assert.equal(new Set(list.map(n=>n.verse)).size,list.length);
 for(const n of list){
  for(const k of ['word','ipa','pos','meaning','context','contrast','grammar','example','translation'])assert(n[k],ch+' '+k);
  const r=context.validate(ch,n.verse,n.word);
  assert(r.highlight.includes('lesson-token'));assert(r.card.includes('语法拆解'));assert(r.card.includes('预设精讲'));assert(r.overview.includes(n.word));
 }
}
console.log('PASS: 23 chapters, 153 notes, full verse coverage for Luke 2–3, phrase highlighting, lesson cards and chapter outlines.');
