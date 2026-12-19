const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.join(__dirname,'..','site');
(async()=>{
 const nodes=new Map(),calls=[],writes=[],handlers={};let viewportVerse='19';
 const books=[{id:'GEN',chapters:50,zh:'创世记',en:'Genesis',testament:'OT'},{id:'MAT',chapters:28,zh:'马太福音',en:'Matthew',testament:'NT'},{id:'LUK',chapters:24,zh:'路加福音',en:'Luke',testament:'NT'}];
 const node=id=>{if(!nodes.has(id))nodes.set(id,{hidden:false,checked:true,innerHTML:'',textContent:'',classList:{add(){},remove(){},toggle(){}},replaceChildren(){this.innerHTML=''},setAttribute(){},removeAttribute(){},querySelectorAll(){return[]},scrollIntoView(){calls.push(id)},dataset:{verse:id.slice(1)},getBoundingClientRect(){return {top:100,bottom:300}}});return nodes.get(id)};
 const data={en:Array.from({length:40},(_,i)=>({n:String(i+1),text:'This is the verse.'})),cn:[]};
 const responses={'/library-data/index.json':{books},'/api/me':{user:{id:1,username:'reader'},state:{saved:[],verse:9,theme:'dark',fontSize:24}},'/api/library':{last:{book:'MAT',chapter:5,verse:'19'},done:[]},'/api/config':{ai:false},'/library-data/MAT/5.json':data};
 const ctx=vm.createContext({console,document:{getElementById:node,querySelector:()=>null,querySelectorAll:()=>[node('v'+viewportVerse)],hidden:false,documentElement:{dataset:{},style:{setProperty(){}}}},window:{innerHeight:800,addEventListener:(k,f)=>handlers[k]=f},location:{hash:'',replace(x){calls.push(x)}},history:{replaceState(a,b,h){calls.push(h)}},localStorage:{getItem:()=>null,setItem(){}},fetch:async(url,opt)=>{if(opt?.method==='POST')writes.push([url,JSON.parse(opt.body)]);return {ok:true,json:async()=>responses[url]||{}}},requestAnimationFrame:f=>f(),setTimeout,clearTimeout});
 for(const name of ['verses.js','lessons.js','vocab.js','luke-lessons.js','context-lessons.js','phrase-focus.js','word-forms.js','reading-position.js','chapter-sections.js','bible.js'])vm.runInContext(fs.readFileSync(path.join(root,name),'utf8'),ctx);
 await new Promise(r=>setTimeout(r,500));assert(calls.includes('#MAT/5/19')&&calls.includes('v19'),calls);assert.equal(writes.find(x=>x[0]==='/api/library')[1].verse,'19');
 viewportVerse='30';handlers.scroll();await new Promise(r=>setTimeout(r,500));assert(calls.includes('#MAT/5/30'),calls);assert.equal(writes.filter(x=>x[0]==='/api/library').at(-1)[1].verse,'30');
 console.log('PASS: reader startup restores account chapter and scrolls to verse; reading scroll saves new bookmark.');
})().catch(e=>{console.error(e);process.exitCode=1});
