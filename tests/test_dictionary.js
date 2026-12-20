const fs=require('fs'),vm=require('vm'),path=require('path'),assert=require('assert');
(async()=>{
 const root=path.join(__dirname,'../site'),calls=[];
 const data={
  c:{counselor:{word:'counselor',lemma:'counselor',phonetic:'ˈkaʊnsələr',pos:'n.',translation:'顾问',exchange:'s:counselors'},counselors:{word:'counselors',lemma:'counselor',translation:'顾问（复数）',pos:'n.',phonetic:'kaʊnsləz'}},
  m:{mourning:{word:'mourning',lemma:'mourn',phonetic:'ˈmɔːrnɪŋ',pos:'n.',translation:'悲哀',lemma_exchange:'p:mourned/i:mourning'}},
  a:{alpha:{word:'alpha',lemma:'alpha',translation:'希腊字母表的第一个字母',phonetic:'ˈælfə',pos:'n.'}},
  k:{king:{word:'king',lemma:'king',translation:'国王'}}
 };
 let fail=true;
 const ctx=vm.createContext({fetch:async url=>{calls.push(url);let l=url.slice(-6,-5);if(l==='a'&&fail)throw Error('offline');return {ok:true,json:async()=>data[l]||{}}}});
 vm.runInContext(fs.readFileSync(path.join(root,'word-forms.js'),'utf8'),ctx);vm.runInContext(fs.readFileSync(path.join(root,'dictionary.js'),'utf8')+';globalThis.D=BibleDictionary',ctx);
 const D=ctx.D;
 const results=await Promise.all([D.lookup('Counselor'),D.lookup('counselors')]);assert.equal(calls.length,1);assert.equal(results[0].translation,'顾问');assert.equal(results[1].lemma,'counselor');
 assert.equal((await D.lookup('mourning')).lemma,'mourn');assert(D.render(await D.lookup('mourning')).includes('原形：<strong>mourn'));
 assert.equal((await D.lookup('king')).lemma,'king');
 await assert.rejects(D.lookup('Alpha'));fail=false;assert.equal((await D.lookup('ALPHA')).translation,'希腊字母表的第一个字母');
 assert.equal(await D.lookup('../secret'),null);
 assert(!D.render({word:'evil',translation:'<img src=x>',phonetic:'<script>',pos:'n.'}).includes('<img'));
 assert(D.render({word:'abda',context_only:true,translation:'',source:'名字'},'押大生了儿子').includes('押大生了儿子'));
 console.log('PASS: lazy shard loading, concurrent de-duplication, dictionary case/lemma lookup, retry and HTML escaping.');
})().catch(e=>{console.error(e);process.exitCode=1});
