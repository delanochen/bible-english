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
 // A quiz never sits above the AI conversation. Switching to AI and back
 // retains the in-progress local question, and the two AI modes stay separate.
 vm.runInContext("startLocalQuiz('original');$('quizbox').innerHTML='Question 3';",ctx);
 assert(!node('quizbox').hidden&&node('tutor-section').hidden&&node('study-view').hidden);
 vm.runInContext("gotoTutor('quiz')",ctx);
 assert(node('quizbox').hidden&&!node('tutor-section').hidden&&!node('quiz-options').hidden);
 assert(node('tutor-mode').hidden&&node('quiz-restart').hidden);
 vm.runInContext("selectQuiz('original')",ctx);
 assert.equal(node('quizbox').innerHTML,'Question 3');
 assert(!node('quizbox').hidden&&node('tutor-section').hidden);
 vm.runInContext("gotoTutor('dialogue')",ctx);
 assert(node('quiz-options').hidden&&node('quizbox').hidden&&!node('tutor-mode').hidden&&!node('tutor-section').hidden);
 vm.runInContext("showPanel('study')",ctx);
 assert(!node('study-view').hidden&&node('quizbox').hidden&&node('tutor-section').hidden);
 vm.runInContext("gotoTutor('quiz');request=async()=>({answer:'**One task** <script>unsafe</script>'});globalThis.start=()=>submitTutor('automatic starter',true)",ctx);
 await ctx.start();
 assert(!node('tutor-messages').innerHTML.includes('automatic starter'));
 assert(node('tutor-messages').innerHTML.includes('<strong>One task</strong>'));
 assert(!node('tutor-messages').innerHTML.includes('<script>'));
 assert.equal(vm.runInContext("tutorHistory(tutorThread())[0].content",ctx),'automatic starter');
 // Both reader entry points have exactly the same controls.
 const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
 assert.equal(html,fs.readFileSync(path.join(root,'bible.html'),'utf8'));
 for(const id of ['panel','tab-study','tab-quiz','tab-tutor','quiz-options','quizbox','tutor-section','tutor-messages','askform','close'])assert.equal((html.match(new RegExp('id="'+id+'"','g'))||[]).length,1);
 assert(!html.includes('tutor-mode-hint')&&!html.includes('AI 英语老师</h3>'));
 console.log('PASS: contextual tutoring, safe rendering, separate quiz/dialogue panes, preserved progress, and concise AI entry.');
})().catch(e=>{console.error(e);process.exitCode=1});
