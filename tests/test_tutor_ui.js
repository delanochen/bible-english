const fs=require('fs'),vm=require('vm'),path=require('path'),assert=require('assert');const root=path.join(__dirname,'../site');
(async()=>{
 const nodes=new Map(),calls=[],node=id=>{if(!nodes.has(id))nodes.set(id,{hidden:true,value:'',innerHTML:'',textContent:'',classList:{add(){},remove(){},toggle(){}},replaceChildren(){},querySelectorAll(){return[]}});return nodes.get(id)};
 const ctx=vm.createContext({document:{getElementById:node,querySelectorAll:()=>[]},localStorage:{getItem:()=>null,setItem(){}},window:{},history:{replaceState(){}},fetch:()=>new Promise(()=>{}),console,calls});
 for(const file of ['verses.js','lessons.js','vocab.js','luke-lessons.js','context-lessons.js','phrase-focus.js','word-forms.js','reading-position.js','chapter-sections.js','bible.js'])vm.runInContext(fs.readFileSync(path.join(root,file),'utf8'),ctx);
 vm.runInContext(`book='LUK';chapter=5;active='5';user={id:1};ai=true;tutorMode='dialogue';tutorQuota={limit:10,remaining:10};request=async(path,p)=>{calls.push(p);return {answer:'<script>no</script> Try a sentence.',quota:{limit:10,remaining:8}}};globalThis.run=t=>submitTutor(t);`,ctx);
 await ctx.run('Start');await ctx.run('My answer');
 assert.equal(calls.length,2);assert.equal(calls[1].history.length,2);assert.equal(calls[1].mode,'dialogue');assert.equal(calls[1].book,'LUK');assert.equal(calls[1].verse,5);assert(!('user' in calls[1]));
 assert(node('tutor-messages').innerHTML.includes('&lt;script&gt;')&&!node('tutor-messages').innerHTML.includes('<script>'));
 vm.runInContext("active='6';refreshTutor();globalThis.newThread=tutorThreads.get(tutorKey());",ctx);
 assert.equal(ctx.newThread,undefined);assert.equal(node('tutor-messages').innerHTML,'');
 vm.runInContext(`globalThis.practice=makePractice({en:[{text:'a real verse'}],cn:[]},[{word:'word',meaning:'词义',context:'actual context'}],0);`,ctx);
 assert(ctx.practice.question.includes('word')&&!ctx.practice.answer.includes('undefined'));
 console.log('PASS: contextual multi-turn tutoring, safe rendering, separated verse history and flexible practice.');
})().catch(e=>{console.error(e);process.exitCode=1});
