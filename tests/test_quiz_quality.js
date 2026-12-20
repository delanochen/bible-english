const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');const root=path.join(__dirname,'../site');
const nodes=new Map(),node=id=>{if(!nodes.has(id))nodes.set(id,{hidden:false,innerHTML:'',textContent:'',classList:{add(){},remove(){},toggle(){}},replaceChildren(){},querySelectorAll(){return[]}});return nodes.get(id)};
const ctx=vm.createContext({document:{getElementById:node,querySelectorAll:()=>[]},localStorage:{getItem:()=>null,setItem(){}},window:{},history:{replaceState(){}},fetch:()=>new Promise(()=>{}),console});
for(const file of ['verses.js','lessons.js','vocab.js','luke-lessons.js','context-lessons.js','phrase-focus.js','word-forms.js','reading-position.js','chapter-sections.js','bible.js'])vm.runInContext(fs.readFileSync(path.join(root,file),'utf8'),ctx);
for(const file of ['account.js','history-location.js','bible.js'])new vm.Script(fs.readFileSync(path.join(root,file),'utf8'));
vm.runInContext(`book='LUK';chapter=5;active='5';rows=[{n:'5',en:[{text:'at your word I will let down the net'}],cn:[]},{n:'6',en:[{text:'They caught many fish and the net was breaking'}],cn:[]}];globalThis.q=makeQuickQuiz(rows[0].en[0].text,rows,notesAt('5'));globalThis.stop=quizWords('and the that where of');`,ctx);
assert.equal(ctx.stop.length,0);assert(ctx.q.options.includes(ctx.q.answer));assert.equal(new Set(ctx.q.options.map(x=>x.toLowerCase())).size,ctx.q.options.length);assert(ctx.q.prompt.includes('_____'));assert(ctx.q.options.length>=2);
console.log('PASS: quiz ignores function words, valid randomized options, no duplicate answers.');
