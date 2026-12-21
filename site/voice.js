// Shared device speech engine. No AI service or paid speech API is called by this app.
const BibleVoice=(()=>{
  const engine=window.speechSynthesis,key='bible-voice-v1';
  let pref={voice:'',rate:0.95},generation=0,current=null;
  try{const p=JSON.parse(localStorage.getItem(key)||'{}');if(typeof p.voice==='string')pref.voice=p.voice;if([.7,.85,.95,1,1.1].includes(p.rate))pref.rate=p.rate}catch{}
  const list=()=>engine?engine.getVoices().filter(v=>/^en(?:[-_]|$)/i.test(v.lang)):[];
  const score=v=>(/natural|neural|premium|enhanced/i.test(v.name)?100:0)+(/google|aria|jenny|guy|ava|allison|samantha|daniel|serena/i.test(v.name)?20:0)+(/^en[-_]US$/i.test(v.lang)?15:0)+(v.default?1:0);
  const voices=()=>list().sort((a,b)=>score(b)-score(a)||a.name.localeCompare(b.name));
  const selected=()=>voices().find(v=>v.voiceURI===pref.voice)||voices()[0];
  function stop(){generation++;if(engine)engine.cancel();current=null}
  const letter=c=>/[A-Za-z]/.test(c||'');
  // Keep contractions/possessives; drop decorative quotes that iOS may vocalize by name.
  function speakable(input){
    const src=String(input||'').replace(/["\u201C\u201D\u00AB\u00BB\u201E\u201F]/g,'');
    let open=0,out='';
    for(let i=0;i<src.length;i++){
      const ch=src[i],prev=src[i-1],next=src[i+1];
      if(ch!=="'"&&ch!=='\u2018'&&ch!=='\u2019'){out+=ch;continue}
      if(letter(prev)&&letter(next)){out+=ch;continue}
      const opening=ch==='\u2018'||((!prev||/[\s(\[{]/.test(prev))&&letter(next));
      if(opening){open++;continue}
      if(open){open--;continue}
      if(letter(prev)&&!letter(next)){out+=ch;continue}
    }
    return out.replace(/\s+/g,' ').trim();
  }
  function speechParts(input){
    const text=speakable(input);
    // Keep closing brackets with the sentence so ). ] never become standalone utterances.
    return (text.match(/[^.!?;]+(?:[.!?;]+[)\]}]*)?|[.!?;]+[)\]}]*/g)||[]).map(p=>p.trim()).filter(p=>/[A-Za-z0-9]/.test(p));
  }
  function speak(input,report=()=>{}){
    if(!engine){report('此浏览器不支持设备语音朗读。');return}
    stop();const run=generation,v=selected();
    const parts=speechParts(input);
    let i=0;
    function next(){
      if(run!==generation||i>=parts.length){if(run===generation)current=null;return}
      const text=parts[i++];
      if(!text){next();return}
      const u=new SpeechSynthesisUtterance(text);current=u;u.lang=v?.lang||'en-US';if(v)u.voice=v;u.rate=pref.rate;u.pitch=1;
      u.onend=next;u.onerror=e=>{if(run===generation&&e.error!=='interrupted'&&e.error!=='canceled'){current=null;report('语音服务不可用，请在语音设置中更换声音。')}};
      engine.speak(u);
    }
    next();
  }
  function setup(){
    const s=document.getElementById('voice-choice'),r=document.getElementById('voice-rate'),p=document.getElementById('voice-preview'),hint=document.getElementById('voice-hint');
    if(!s||!r||!p||!hint)return;
    function save(){try{localStorage.setItem(key,JSON.stringify(pref))}catch{}}
    function refresh(){
      s.replaceChildren(new Option('自动优选（设备可用声音）',''));
      for(const v of voices()) s.add(new Option(v.name+' · '+v.lang,v.voiceURI));
      s.value=voices().some(v=>v.voiceURI===pref.voice)?pref.voice:'';
      hint.textContent=engine?'当前：'+(selected()?.name||'系统默认英文声音')+'。自然度取决于设备；可在系统辅助功能中下载增强语音。':'浏览器不支持系统语音。';
    }
    r.value=String(pref.rate);s.onchange=()=>{pref.voice=s.value;save();refresh()};r.onchange=()=>{pref.rate=Number(r.value);save()};
    p.onclick=()=>speak('Good morning. Let us read and learn together. Take your time, and listen carefully.',m=>hint.textContent=m);
    refresh();engine?.addEventListener('voiceschanged',refresh);
  }
  document.addEventListener('DOMContentLoaded',setup);
  return {speak,stop};
})();
