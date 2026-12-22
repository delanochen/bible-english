const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert');const root=path.join(__dirname,'../site');
const nodes=new Map(),node=id=>{if(!nodes.has(id))nodes.set(id,{hidden:false,innerHTML:'',textContent:'',classList:{add(){},remove(){},toggle(){}},replaceChildren(){},querySelectorAll(){return[]}});return nodes.get(id)};
const ctx=vm.createContext({document:{getElementById:node,querySelectorAll:()=>[]},localStorage:{getItem:()=>null,setItem(){}},window:{},history:{replaceState(){}},fetch:()=>new Promise(()=>{}),console});
for(const file of ['verses.js','lessons.js','vocab.js','luke-lessons.js','context-lessons.js','phrase-focus.js','word-forms.js','dictionary.js','reading-position.js','chapter-sections.js','bible.js'])vm.runInContext(fs.readFileSync(path.join(root,file),'utf8'),ctx);
for(const file of ['account.js','history-location.js','bible.js'])new vm.Script(fs.readFileSync(path.join(root,file),'utf8'));
vm.runInContext(`book='LUK';chapter=5;active='5';rows=[{n:'5',en:[{text:'at your word I will let down the net'}],cn:[]},{n:'6',en:[{text:'They caught many fish and the net was breaking'}],cn:[]}];globalThis.q=makeQuickQuiz(rows[0].en[0].text,rows,notesAt('5'));globalThis.stop=quizWords('and the that where of');`,ctx);
assert.equal(ctx.stop.length,0);assert(ctx.q.options.includes(ctx.q.answer));assert.equal(new Set(ctx.q.options.map(x=>x.toLowerCase())).size,ctx.q.options.length);assert(ctx.q.prompt.includes('_____'));assert(ctx.q.options.length>=2);
vm.runInContext(`
 const makeQuestion=(answer,prompt)=>({quiz:{answer,prompt,options:[answer,'promised','appointed']}});
 const family="Abraham became the father of Isaac. Isaac became the father of Jacob.";
 globalThis.genealogyQuick=makeQuickQuiz(family,[{en:[{text:family},{text:'The governor appointed a servant.'}]}],[]);
 const mary={n:'18',en:[{n:'18',text:'After Mary was engaged to Joseph, she went to see Elizabeth.'}]};
 const prophecy={n:'22',en:[{n:'22',text:'All this happened that it might be fulfilled which was spoken by the Lord.'}]};
 globalThis.preposition=makeQuickQuiz(mary.en[0].text,[mary],[]);
 globalThis.verbForm=grammarCloze('She was found pregnant by the Holy Spirit.')[0];
 globalThis.clauses=grammarCloze(prophecy.en[0].text);
 globalThis.structuredRound=chapterClozeQuestions({'18':makeQuestion('Joseph','Mary was engaged to _____.' )},10,[mary,prophecy]);
 globalThis.uniqueQuestions=chapterClozeQuestions({
   '2':makeQuestion('father','Abraham became the _____ of Isaac.'),
   '3':makeQuestion('became','Judah _____ the father of Perez.'),
   '4':makeQuestion('Perez','Judah became the father of _____.'),
   '5':makeQuestion('prayed','They prayed before he _____.'),
   '18':makeQuestion('conceived','She _____ a child.'),
   '20':makeQuestion('conceive','She will _____ a child.'),
   '22':makeQuestion('fulfilled','It was _____ by the Lord.'),
   '23':makeQuestion('fulfilled','This _____ the promise.')
 });
`,ctx);
assert.equal(ctx.genealogyQuick,null);
assert.equal(ctx.preposition.answer,'to');
assert(ctx.preposition.prompt.includes('engaged _____ Joseph'));
assert.equal(ctx.verbForm.answer,'found');
assert(ctx.verbForm.options.includes('finding'));
assert(ctx.clauses.some(q=>q.answer==='that it might be fulfilled' && q.explanation));
assert(ctx.clauses.some(q=>q.answer==='which was spoken'));
assert.equal(ctx.structuredRound.length,2);
assert.equal(ctx.structuredRound.find(([v])=>v==='18')[1].quiz.answer,'to');
assert.equal(ctx.uniqueQuestions.length,2);
assert(ctx.uniqueQuestions.some(([,study])=>study.quiz.answer==='fulfilled'));
assert(ctx.uniqueQuestions.some(([,study])=>['conceived','conceive'].includes(study.quiz.answer)));
console.log('PASS: quiz ignores function words, valid randomized options, no duplicate answers.');
