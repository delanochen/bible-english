// Original teaching outline. Curated headings only for chapters with reviewed outlines;
// other chapters get clearly labeled verse ranges, not fabricated topical headings.
const ChapterSections=(()=>{
 const outlines={
 'LUK:1':[[1,4,'路加写作的目的'],[5,12,'祭司撒迦利亚'],[13,17,'约翰的出生预告'],[18,25,'疑惑与应验'],[26,38,'天使向马利亚报信'],[39,45,'马利亚探望伊利莎白'],[46,56,'马利亚的颂歌'],[57,66,'约翰出生'],[67,80,'撒迦利亚的预言']],
 'LUK:2':[[1,7,'耶稣降生'],[8,20,'牧羊人听见佳音'],[21,24,'献于圣殿'],[25,35,'西面称颂神'],[36,38,'女先知亚拿'],[39,40,'耶稣成长'],[41,52,'十二岁的耶稣']],
 'LUK:3':[[1,6,'约翰预备道路'],[7,14,'悔改的果子'],[15,20,'约翰的见证'],[21,22,'耶稣受洗'],[23,38,'耶稣的家谱']],
 'LUK:4':[[1,13,'旷野中的试探'],[14,21,'在会堂宣读经文'],[22,30,'家乡人的反应'],[31,37,'在迦百农的教导'],[38,44,'医治与传道']],
 'LUK:5':[[1,11,'呼召最初的门徒'],[12,16,'洁净麻风病人'],[17,26,'医治瘫痪病人并赦罪'],[27,32,'呼召利未与共席'],[33,39,'禁食与新酒新皮袋']],
 'MAT:1':[[1,17,'耶稣基督的家谱'],[18,25,'耶稣基督的降生']]
 };
 function forChapter(book,chapter,rows){
   const nums=rows.filter(r=>r.en?.length).map(r=>Number(r.n)).filter(Number.isFinite);
   if(!nums.length)return [];
   const outline=outlines[book+':'+chapter];
   if(outline&&nums.every(v=>outline.some(([a,b])=>a<=v&&b>=v)))return outline.map(([start,end,title])=>({start,end,title,curated:true}));
   const result=[];for(let i=0;i<nums.length;i+=10){const start=nums[i],end=nums[Math.min(i+9,nums.length-1)];result.push({start,end,title:start===end?'第 '+start+' 节':'第 '+start+'–'+end+' 节',curated:false})}return result;
 }
 return {forChapter};
})();
