/* Regression: a highlighted phrase must not hide its component words, and each
   choice saves independently using the existing account vocabulary API. */
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');
const root=path.join(__dirname,'../site');
(async()=>{
 const nodes=new Map(),writes=[],store=new Map();
 const node=id=>{if(!nodes.has(id))nodes.set(id,{hidden:false,disabled:false,textContent:'',innerHTML:'',classList:{add(){},remove(){},toggle(){}},querySelectorAll(){return[]},replaceChildren(){this.innerHTML=''}});return nodes.get(id)};
 const ctx=vm.createContext({document:{getElementById:node,querySelectorAll:()=>[]},localStorage:{getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,v)},fetch:()=>new Promise(()=>{}),window:{},history:{replaceState(){}},console,writes});
 for(const file of ['verses.js','lessons.js','vocab.js','luke-lessons.js','context-lessons.js','phrase-focus.js','word-forms.js','dictionary.js','reading-position.js','chapter-sections.js','bible.js'])vm.runInContext(fs.readFileSync(path.join(root,file),'utf8'),ctx);
 vm.runInContext(`
 book='MAT';chapter=1;active='25';books=[{id:'MAT',zh:'马太福音',en:'Matthew',chapters:28}];
 rows=[{n:'25',en:[{n:'25',text:'and didn’t know her sexually until she had given birth to her firstborn son.'}],cn:[]}];
 user={id:123};saved=[];speak=()=>{};
 request=async(path,p)=>{if(path==='progress'){writes.push(p.saved.add[0]);return {saved:[...writes]}}return {}};
 showWord('didn’t know her sexually',false);
 globalThis.picked=()=>word;
 globalThis.clickComponent=(part,phrase)=>$('word').onclick({target:{closest:selector=>selector==='[data-study-word]'?{dataset:{studyWord:part,parentPhrase:phrase}}:null}});
 `,ctx);
 assert(node('word').innerHTML.includes('data-study-word="sexually"'));
 assert(node('word').innerHTML.includes('data-parent-phrase="didn’t know her sexually"'));
 assert(!node('study-actions').hidden&&node('save').textContent.includes('词组'));
 // Save whole phrase, then save the selected component, rather than a duplicate phrase.
 await node('save').onclick();
 ctx.clickComponent('sexually','didn’t know her sexually');
 assert.equal(ctx.picked(),'sexually');
 assert(node('word').innerHTML.includes('副词')&&node('word').innerHTML.includes('在性方面')&&node('word').innerHTML.includes('返回词组'));
 assert(node('save').textContent.includes('收藏单词')&&!node('save').disabled);
 await node('save').onclick();
 assert.deepEqual(writes,["didn't know her sexually",'sexually']);
 assert(node('save').textContent.includes('已收藏')&&node('save').disabled);
 ctx.clickComponent('didn’t know her sexually','');
 assert(node('save').textContent.includes('已收藏'));
 // All phrase members can be clicked, even if they are not in the word list.
 vm.runInContext("showWord('unlisted example',false);",ctx);
 assert(node('word').innerHTML.includes('data-study-word="unlisted"'));
 ctx.clickComponent('unlisted','unlisted example');
 assert.equal(ctx.picked(),'unlisted');
 await node('save').onclick();
 assert.equal(writes.at(-1),'unlisted');
 vm.runInContext("showPanel('quiz')",ctx);assert(node('study-actions').hidden);
 vm.runInContext("user=null;saved=[];showWord('sexually',false)",ctx);
 await node('save').onclick();
 assert(JSON.parse(store.get('bible-english-v1')).saved.includes('sexually'));
 const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
 assert(html.indexOf('id="study-actions"')<html.indexOf('id="study-view"'));
 assert(html.includes('/bible.js?v=1.14.2'));
 assert(html.includes('/voice.js?v=1.13.4'));
 assert.equal(html,fs.readFileSync(path.join(root,'bible.html'),'utf8'));
 console.log('PASS: individual phrase words, independent phrase/word account saves, guest saves, unknown words and fixed toolbar.');
})().catch(e=>{console.error(e);process.exitCode=1});
