// Reusable phrase guidance is deliberately separate from verse-specific authored notes.
// Matched surfaces come from the actual verse; meanings are candidates until reviewed in context.
const PhraseFocus=(()=>{
 const rules=[
 [/\bwise (?:man|men)\b/gi,'wise man / wise men','有智慧的人；智者、谋士','有智慧的人','wise 指经验、判断力和智慧。马太福音2章的 wise men 特指东方博士（Magi）；其他书卷可能只是智者或谋士。','','wise 强调智慧，smart 或 clever 强调聪明；PhD 是现代博士学位，并不是 wise man 的普通含义。','My grandfather is a wise man.','我祖父是个有智慧的人。'],
 [/\bin the days of\b/gi,'in the days of','在……的时代；……在位期间','在某人的年代里','days 可以表示历史时期，而非具体的几天。','指君主在位时，也可说 during the reign of；其他场合可说 in the time of。','in three days 表三天后；for three days 表持续三天。','In the days of Queen Victoria, industry changed rapidly.','维多利亚女王时代，工业迅速发展。'],
 [/\bchief priests?\b/gi,'chief priest / chief priests','祭司长','高级祭司','在圣经语境中指具有较高职权的祭司。','','priest 是祭司；pastor 是牧师；chief priests 不是一般的教会牧师。','The chief priests served in the temple.','祭司长在圣殿服事。'],
 [/\bson of man\b/gi,'son of man','人子；人的儿子','人的儿子','福音书常作耶稣使用的称谓；其他书卷也可用来称呼人或指凡人。','','不能把每个 son of man 都理解成同一称谓，须看经文。','The Gospel uses the title Son of Man.','福音书使用“人子”这一称谓。'],
 [/\b(?:man|men) of God\b/gi,'man of God','神人；属神的人','属神的人','可指事奉神或代表神的人，身份由具体经文确定。','','not merely a man，而是与神的关系相关的称呼。','The story describes a man of God.','这个故事描述了一位神人。'],
 [/\bbring (?:me|him|her|us|them) word\b/gi,'bring someone word','给某人报信；把消息告诉某人','把消息带给某人','word 在此指消息而非单独一个词。','日常用 let someone know 或 report back。','bring someone a letter 指带信件；bring someone word 指通报消息。','Please let me know what you find.','请把你发现的情况告诉我。'],
 [/\b(?:fall|falls|fell|fallen|falling) down\b/gi,'fall down','跌倒；俯伏、下拜','身体向下倒','可指意外摔倒，也可在敬拜、行礼语境中表示俯伏，须看上下文。','','fall down 本身不一定表示敬拜；worship 表敬拜。','He fell down on the slippery floor.','他在湿滑的地板上摔倒了。'],
 [/\b(?:make|makes|made|making) (?:an example of(?: (?:him|her|them|me|us|you))?|(?:him|her|them|me|us|you) a public example)\b/gi,'make an example of someone','以某人的处罚或公开示众警戒他人','使人成为一个例子','通常强调惩罚、警戒，有时在具体语境中涉及公开羞辱。不是树立好榜样。','现代常用 make an example of someone；若只表示公开羞辱，说 publicly shame someone。','set a good example 是树立好榜样；humiliate 是使人蒙羞。','They made an example of the rule breaker.','他们处罚了违反规定的人，以警戒其他人。'],
 [/\b(?:cast|casts|casting|drew|draw|draws|drawing) lots\b/gi,'cast / draw lots','抽签','投掷签或抽取签','lots 表示用来决定结果的签，而不是很多。','draw lots 是现代自然说法；cast lots 多见于历史、宗教叙述。','a lot of 表许多；lot 还可指一块地或命运。','We drew lots to decide who would go first.','我们抽签决定谁先来。'],
 [/\b(?:give|gives|gave|given|giving) birth to\b/gi,'give birth to','生育，产生','给予出生','用于生孩子，也可比喻产生新事物。','现代非常常用；have a baby 更口语。','be born 从出生者角度；conceive 表受孕。','The new technology gave birth to an industry.','这项新技术催生了一个行业。'],
 [/\b(?:be|is|was|were|are|been) with child\b/gi,'be with child','怀孕','怀着孩子','较古雅的怀孕表达；查阅具体上下文。','现代通常说 be pregnant 或 be expecting。','with a child 表和一个孩子在一起，意义不同。','She is expecting her second child.','她正怀着第二个孩子。'],
 [/\b(?:take|takes|took|taken|taking) heed\b/gi,'take heed','留心，认真注意','接受提醒','用于提醒别人注意风险或警告。','take heed 较正式；pay attention、be careful 更日常。','heed a warning 指听从警告；notice 指注意到。','Pay attention to the warning signs.','留意警示标志。'],
 [/\b(?:hold|holds|held|holding) (?:his|her|their|your|my) peace\b/gi,"hold one's peace",'保持沉默','保持自己的平静','指不开口，不一定是内心感到平静。','hold your peace 较书面；keep quiet 或 say nothing 更日常。','keep the peace 指维持和平；hold your tongue 指住口。','She chose to say nothing during the argument.','争吵时她选择保持沉默。'],
 [/\b(?:bear|bears|bore|borne|bearing) fruit\b/gi,'bear fruit','结出果实；取得成果','结出果子','既可字面指植物结果，也可比喻产生结果。','现代常用于努力产生效果的比喻。','yield results 强调产生结果；produce fruit 强调实际果实。','Our hard work finally bore fruit.','我们的努力终于有了成果。'],
 [/\b(?:come|comes|came|coming) to pass\b/gi,'come to pass','发生，成为现实','来到发生的阶段','叙事中表事情发生或预言成真。','比较文学化；现代日常用 happen 或 come true。','come true 指愿望或预言实现；occur 较正式。','Her dream finally came true.','她的梦想终于实现了。'],
 [/\bin the sight of\b/gi,'in the sight of','在……眼中；在……面前','在某人的视线之内','可能涉及评价或实际被看见，依上下文判断。','现代评价时常说 in the eyes of；实际可见可说 within sight of。','in front of 通常表位置；in the eyes of 表看法。','In the eyes of her colleagues, she was a good leader.','在同事眼里，她是一位优秀的领导。'],
 [/\b(?:make|makes|made|making) known\b/gi,'make known','告知，公布','使……为人所知','强调使某个情况被知晓。','现代仍可用；announce 或 let someone know 更日常。','reveal 强调揭示；announce 强调公开宣布。','Please let me know your decision.','请告诉我你的决定。'],
 [/\b(?:fall|falls|fell|fallen|falling) short of\b/gi,'fall short of','未达到，达不到标准','在距离目标还有差距时落下','通常指未达到要求或目标。','现代非常常见，可用于工作表现、目标、期望。','fail to meet 直接说未满足；be short of 表缺少。','The results fell short of our expectations.','结果没有达到我们的预期。'],
 [/\b(?:take|takes|took|taking) heart\b/gi,'take heart','振作，鼓起勇气','重新获得信心或勇气','鼓励人在困难中不要灰心。','现代仍用，较鼓励性的书面或演讲语气；do not lose heart 也常见。','take to heart 是认真对待或放在心上；两者不同。','Take heart; things will get better.','振作起来，事情会好起来的。'],
 [/\b(?:be|is|are|was|were) of good cheer\b/gi,'be of good cheer','振作起来，放心','处于良好心境','常用于安慰与鼓励。','原表达较古典；现代说 cheer up、take heart 或 do not worry。','cheer 表高兴或喝彩；cheer someone up 表使某人高兴。','Do not worry. We will get through this.','别担心，我们会渡过难关。'],
 [/\bin vain\b/gi,'in vain','徒劳，无结果地','以空无结果的方式','强调努力未产生期望结果。','现代自然，较书面；without success 也很常见。','vain 单作形容词也可指虚荣；vanity 指虚荣。','We searched for the keys in vain.','我们徒劳地寻找钥匙。'],
 [/\b(?:be|is|are|was|were) at hand\b/gi,'at hand','临近；在手边','在手可及之处','可指时间临近，也可指物品可获取。','现代 at hand 仍常用于 the task at hand（当前任务）或 close at hand（就在附近）。','on hand 指手头有、在场；nearby 指位置附近。','Keep the instructions close at hand.','把操作说明放在手边。'],
 [/\b(?:bow|bows|bowed|bowing) down\b/gi,'bow down','俯身，下拜','弯下身体','可能指身体俯伏、敬拜或表示屈服，视上下文判断。','现代也使用；bow 可礼貌鞠躬，kneel 强调跪下。','bow to pressure 指屈服于压力；bend down 指弯腰。','He bent down to pick up the book.','他弯腰捡起书。'],
 [/\b(?:bring|brings|brought|bringing) forth\b/gi,'bring forth','产生，生出，带出来','使某物出来','可能指生产、结出果实或提出某物，不可一律译作生育。','较正式或文学化；现代依语境用 produce、give birth to、bring out。','bring up 表养育或提出话题；bring about 表导致。','The discussion produced several new ideas.','讨论产生了几个新想法。'],
 [/\b(?:call|calls|called|calling) upon\b/gi,'call upon','呼求；请求，号召','向某人呼叫','宗教语境可指呼求，现代正式用法也可指请求某人行动。','call on/upon someone to do something 常见于新闻或正式场合。','call someone 指打电话或称呼；call for 指要求或需要。','The committee called upon everyone to cooperate.','委员会呼吁所有人合作。']
 ];
 function matches(text){const out=[];for(const [re,word,meaning,literal,context,modern,contrast,example,translation] of rules){for(const m of String(text).matchAll(re)){if(!out.some(x=>x.actual.toLowerCase()===m[0].toLowerCase()))out.push({word,actual:m[0],meaning,literal,context,modern,contrast,example,translation,form:'常见搭配',generic:true})}}return out}
 return {matches,count:rules.length};
})();
