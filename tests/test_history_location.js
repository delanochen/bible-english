const fs=require('fs'),vm=require('vm'),path=require('path'),assert=require('assert');const ctx=vm.createContext({});
vm.runInContext(fs.readFileSync(path.join(__dirname,'../site/history-location.js'),'utf8')+';globalThis.get=HistoryLocation.get;',ctx);
assert.equal(ctx.get({book:'MAT',chapter:1,verse_ref:'19'}).href,'/#MAT/1/19');
assert.equal(ctx.get({book:'PSA',chapter:119,verse_ref:'176'}).href,'/#PSA/119/176');
assert.equal(ctx.get({verse:7}).href,'/#LUK/1/7');assert.equal(ctx.get({item:'unknown'}),null);
assert.equal(ctx.get({book:'<x>',chapter:1,verse_ref:'1'}),null);
console.log('PASS: exact book/chapter/verse links and legacy-only fallback.');
