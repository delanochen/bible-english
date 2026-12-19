const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const root=path.join(__dirname,'..','site'),ctx=vm.createContext({});
vm.runInContext(fs.readFileSync(path.join(root,'reading-position.js'),'utf8')+';globalThis.r=ReadingPosition;',ctx);
const books=[{id:'GEN',chapters:50},{id:'MAT',chapters:28},{id:'LUK',chapters:24}];
const eq=(a,b)=>assert.deepStrictEqual(JSON.parse(JSON.stringify(a)),b);
const saved={book:'MAT',chapter:5,verse:'19'};
eq(ctx.r.start('',books,saved,{verse:37}),saved);
eq(ctx.r.start('#MAT/5',books,saved,null),saved);
eq(ctx.r.start('#MAT/5/22',books,saved,null),{book:'MAT',chapter:5,verse:'22'});
eq(ctx.r.start('#LUK/7',books,saved,null),{book:'LUK',chapter:7,verse:'1'});
eq(ctx.r.start('#XXX/99/1',books,saved,null),saved);
eq(ctx.r.start('',books,null,{verse:37}),{book:'LUK',chapter:1,verse:'37'});
eq(ctx.r.start('',books,null,{}),{book:'GEN',chapter:1,verse:'1'});
assert.equal(ctx.r.hash(saved),'#MAT/5/19');
for(const file of ['index.html','bible.html']){const html=fs.readFileSync(path.join(root,file),'utf8');assert(html.includes('/bible.js'));assert(!html.includes('路加精讲')&&!html.includes('路加福音第一章精讲'));assert(html.includes('/learning.html#profile'));}
const account=fs.readFileSync(path.join(root,'account.js'),'utf8');assert(account.includes("location.replace('/')"));
console.log('PASS: account bookmark precedence, explicit links, legacy fallback, default start, and unified menus.');
