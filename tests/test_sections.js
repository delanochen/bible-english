const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const ctx=vm.createContext({});vm.runInContext(fs.readFileSync(path.join(__dirname,'../site/chapter-sections.js'),'utf8')+';globalThis.s=ChapterSections;',ctx);
const rows=n=>Array.from({length:n},(_,i)=>({n:String(i+1),en:[{n:String(i+1),text:'verse'}]}));
const s=ctx.s.forChapter('LUK',1,rows(80));assert.equal(s.length,9);assert.equal(s[0].title,'路加写作的目的');assert.equal(s.at(-1).end,80);
const mat=ctx.s.forChapter('MAT',1,rows(25));assert.equal(mat[1].start,18);assert.equal(mat[1].title,'耶稣基督的降生');
const gen=ctx.s.forChapter('GEN',1,rows(31));assert.equal(gen.length,4);assert(gen.every(x=>!x.curated));assert.equal(gen.at(-1).end,31);
assert.equal(ctx.s.forChapter('GEN',1,[]).length,0);
console.log('PASS: curated topic headings, all-chapter range fallback, no missing verses.');
