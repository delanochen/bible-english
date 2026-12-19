// Shared routing for the unified reader. Explicit chapter links override saved progress;
// a plain home URL always resumes the most recent account bookmark.
const ReadingPosition=(()=>{
  function valid(p,books){return !!p&&books.some(b=>b.id===p.book&&Number.isInteger(p.chapter)&&p.chapter>=1&&p.chapter<=b.chapters)&&(!p.verse||/^\d{1,3}(?:-\d{1,3})?$/.test(String(p.verse)))}
  function start(hash,books,last,legacy){
    const m=String(hash||'').match(/^#([A-Z0-9]{3})\/(\d+)(?:\/(\d{1,3}(?:-\d{1,3})?))?$/);
    const linked=m?{book:m[1],chapter:Number(m[2]),verse:m[3]||(last?.book===m[1]&&last?.chapter===Number(m[2])?last.verse:'1')}:null;
    if(valid(linked,books))return linked;
    if(valid(last,books))return {...last,verse:String(last.verse||1)};
    if(legacy&&(legacy.verse>1||legacy.done?.length||Object.keys(legacy.answers||{}).length)){
      const old={book:'LUK',chapter:1,verse:String(legacy.verse||1)};if(valid(old,books))return old;
    }
    return {book:books[0].id,chapter:1,verse:'1'};
  }
  const hash=p=>'#'+p.book+'/'+p.chapter+'/'+p.verse;
  return {start,hash};
})();
