// Only validated reference fields produce navigable links. Legacy explicit verse entries
// belong to the original Luke 1 course; unidentified history remains unidentified.
const HistoryLocation=(()=>{
 function get(r){
  if(typeof r.book==='string'&&/^[A-Z0-9]{3}$/.test(r.book)&&Number.isInteger(r.chapter)&&r.chapter>0&&r.chapter<=150&&typeof r.verse_ref==='string'&&/^\d{1,3}(?:-\d{1,3})?$/.test(r.verse_ref)){
   return {label:r.book+' '+r.chapter+':'+r.verse_ref,href:'/#'+r.book+'/'+r.chapter+'/'+r.verse_ref};
  }
  if(!r.book&&Number.isInteger(r.verse)&&r.verse>=1&&r.verse<=80)return {label:'路加福音 1:'+r.verse,href:'/#LUK/1/'+r.verse};
  return null;
 }
 return {get};
})();
