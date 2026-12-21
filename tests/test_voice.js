const assert=require('assert'),vm=require('vm'),fs=require('fs'),path=require('path');
let spoken=[],cancelled=0;
const voices=[{name:'Basic',lang:'en-US',voiceURI:'basic'},{name:'Ava Premium',lang:'en-US',voiceURI:'premium'},{name:'Chinese',lang:'zh-CN',voiceURI:'zh'}];
const engine={getVoices:()=>voices,speak:u=>spoken.push(u),cancel:()=>cancelled++};
const ctx=vm.createContext({window:{speechSynthesis:engine},document:{addEventListener(){}},localStorage:{getItem:()=>null},SpeechSynthesisUtterance:function(t){this.text=t}});
vm.runInContext(fs.readFileSync(path.join(__dirname,'../site/voice.js'),'utf8')+'\nglobalThis.voice=BibleVoice;',ctx);
ctx.voice.speak('Hello there. Good morning!');
assert.equal(spoken.length,1);assert.equal(spoken[0].voice.voiceURI,'premium');assert.equal(spoken[0].rate,.95);
spoken[0].onend();assert.equal(spoken.length,2);assert.equal(spoken[1].text,'Good morning!');
ctx.voice.stop();spoken[1].onend();assert.equal(spoken.length,2);assert(cancelled>=2);

function utterances(text){
  spoken=[];
  ctx.voice.speak(text);
  const out=[];
  for(let n=0;n<80&&out.length<spoken.length;n++){
    out.push(spoken[out.length].text);
    spoken[out.length-1].onend();
  }
  return out;
}
function assertSpeakable(parts,label){
  assert(parts.length,label+' should produce speech');
  for(const part of parts){
    assert(/[A-Za-z0-9]/.test(part),label+' produced a punctuation-only utterance: '+JSON.stringify(part));
    assert(!/[“”"«»]/.test(part),label+' kept a decorative double quote: '+JSON.stringify(part));
  }
}

const matthew220='“Arise and take the young child and his mother, and go into the land of Israel, for those who sought the young child’s life are dead.”';
const matt=utterances(matthew220);
assertSpeakable(matt,'Matthew 2:20');
assert.equal(matt.length,1);
assert(matt[0].includes('child’s')||matt[0].includes("child's"));
assert(matt[0].includes('dead.'));
assert(!matt[0].includes('”')&&!matt[0].includes('“'));
assert(!matt.some(p=>p==='”'||p==='“'||p==='"'||p==="'"||p==='’'));

const nested=utterances('He will go before him, ‘to turn the hearts of the fathers to the children,’ and shall name him ‘Jesus.’”');
assertSpeakable(nested,'nested quotes');
assert(nested.join(' ').includes('Jesus.'));
assert(!nested.some(p=>/^[‘’'"”]+$/.test(p)));
assert(nested.every(p=>!/[‘’]/.test(p.replace(/[A-Za-z][‘’'][A-Za-z]/g,''))));

const wrapped=utterances("She said, 'Don't go.' Then she left.");
assertSpeakable(wrapped,'ASCII quote wrapping');
assert(wrapped.some(p=>/Don't/.test(p)));
assert(wrapped.every(p=>!p.includes("'Don't")&&!p.endsWith("go.'")));

const parens=utterances('(as he spoke by the mouth of his holy prophets who have been from of old.) Then they waited.');
assertSpeakable(parens,'parentheses');
assert(parens[0].includes('old.)')||parens[0].includes('old.'));
assert(!parens.some(p=>p===')'||p==='.)'));

const brackets=utterances('See the note [keep this.] Next verse.');
assertSpeakable(brackets,'brackets');
assert(!brackets.some(p=>p===']'||p==='['||p==='].'));

const punct=utterances('“” ’ \' ... ??? !!!');
assert.equal(punct.length,0);

const multi=utterances('There was a priest named Zacharias. He had a wife, and her name was Elizabeth. They were both righteous!');
assertSpeakable(multi,'multi-sentence');
assert.equal(multi.length,3);
assert.equal(multi[0],'There was a priest named Zacharias.');
assert.equal(multi[1],'He had a wife, and her name was Elizabeth.');
assert.equal(multi[2],'They were both righteous!');

const pauses=utterances('Jesus said: Follow me; do not wait, please.');
assertSpeakable(pauses,'pauses');
assert(pauses[0].includes('said:'));
assert(pauses.join(' ').includes(','));

const possessives=utterances("Israel's child don’t wait. The disciples' nets were empty. Moses’ law remains.");
assertSpeakable(possessives,'possessives');
assert(possessives.join(' ').includes("Israel's"));
assert(possessives.join(' ').includes('don’t')||possessives.join(' ').includes("don't"));
assert(possessives.join(' ').includes("disciples'"));
assert(possessives.join(' ').includes('Moses’')||possessives.join(' ').includes("Moses'"));

console.log('PASS: enhanced English device voice selection, sentence queue and cancellation.');
console.log('PASS: trailing quotes, nested quotes, brackets, punctuation-only input and multi-sentence speech.');
