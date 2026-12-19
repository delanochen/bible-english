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
  function speak(input,report=()=>{}){
    if(!engine){report('此浏览器不支持设备语音朗读。');return}
    stop();const run=generation,v=selected();
    const parts=String(input).trim().match(/[^.!?;]+[.!?;]*|[.!?;]+/g)||[];
    let i=0;
    function next(){
      if(run!==generation||i>=parts.length){if(run===generation)current=null;return}
      const u=new SpeechSynthesisUtterance(parts[i++].trim());current=u;u.lang=v?.lang||'en-US';if(v)u.voice=v;u.rate=pref.rate;u.pitch=1;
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
