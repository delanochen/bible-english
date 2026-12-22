// Original compact offline verb-form lexicon. Only known bases generate forms;
// a suffix alone is NOT evidence that a word is a verb. No AI or network required.
const WordForms=(()=>{
  const basic=new Set('a an the and or but nor of to in on at for with by from as into onto upon through over under out up off down about after before between among than that this these those it its he she they them his her their we us our you your i me my him themselves ourselves yourself himself herself itself whom who which what where when'.split(' '));
  const irregular=`be|am,is,are|was,were|been|being|是，处于
have|has|had|had|having|有，拥有
do|does|did|done|doing|做
go|goes|went|gone|going|去
come|comes|came|come|coming|来
become|becomes|became|become|becoming|成为
begin|begins|began|begun|beginning|开始
bring|brings|brought|brought|bringing|带来
buy|buys|bought|bought|buying|购买
build|builds|built|built|building|建造
break|breaks|broke|broken|breaking|打破
bear|bears|bore|borne,born|bearing|承担，承受；生育
beat|beats|beat|beaten|beating|击打
bind|binds|bound|bound|binding|捆绑
bite|bites|bit|bitten|biting|咬
bleed|bleeds|bled|bled|bleeding|流血
blow|blows|blew|blown|blowing|吹
cast|casts|cast|cast|casting|投，抛，掷
catch|catches|caught|caught|catching|抓住
choose|chooses|chose|chosen|choosing|选择
cling|clings|clung|clung|clinging|紧紧抓住
cost|costs|cost|cost|costing|花费
cut|cuts|cut|cut|cutting|切
deal|deals|dealt|dealt|dealing|处理
dig|digs|dug|dug|digging|挖
draw|draws|drew|drawn|drawing|拉，画，抽取
drink|drinks|drank|drunk|drinking|喝
drive|drives|drove|driven|driving|驾驶，驱赶
eat|eats|ate|eaten|eating|吃
fall|falls|fell|fallen|falling|落下
feed|feeds|fed|fed|feeding|喂养
feel|feels|felt|felt|feeling|感觉
fight|fights|fought|fought|fighting|战斗
find|finds|found|found|finding|找到，发现
flee|flees|fled|fled|fleeing|逃离
fly|flies|flew|flown|flying|飞
forbid|forbids|forbade|forbidden|forbidding|禁止
forget|forgets|forgot|forgotten|forgetting|忘记
forgive|forgives|forgave|forgiven|forgiving|原谅
forsake|forsakes|forsook|forsaken|forsaking|离弃
freeze|freezes|froze|frozen|freezing|冻结
get|gets|got|got,gotten|getting|获得，变得
give|gives|gave|given|giving|给予
grow|grows|grew|grown|growing|成长
hang|hangs|hung,hanged|hung,hanged|hanging|悬挂；绞死
hear|hears|heard|heard|hearing|听见
hide|hides|hid|hidden|hiding|隐藏
hit|hits|hit|hit|hitting|击中
hold|holds|held|held|holding|握住，保持
hurt|hurts|hurt|hurt|hurting|伤害
keep|keeps|kept|kept|keeping|保持
kneel|kneels|knelt,kneeled|knelt,kneeled|kneeling|跪下
know|knows|knew|known|knowing|知道
lay|lays|laid|laid|laying|放置
lead|leads|led|led|leading|引领
leave|leaves|left|left|leaving|离开，留下
lend|lends|lent|lent|lending|借出
let|lets|let|let|letting|让，允许
lie|lies|lay|lain|lying|躺，位于
lose|loses|lost|lost|losing|失去
make|makes|made|made|making|制造，使
mean|means|meant|meant|meaning|意思是
meet|meets|met|met|meeting|遇见
overcome|overcomes|overcame|overcome|overcoming|克服
pay|pays|paid|paid|paying|支付
put|puts|put|put|putting|放
read|reads|read|read|reading|阅读
rend|rends|rent|rent|rending|撕裂
ride|rides|rode|ridden|riding|骑
rise|rises|rose|risen|rising|升起，起来
run|runs|ran|run|running|跑
say|says|said|said|saying|说
see|sees|saw|seen|seeing|看见
seek|seeks|sought|sought|seeking|寻求
sell|sells|sold|sold|selling|卖
send|sends|sent|sent|sending|发送，差遣
set|sets|set|set|setting|设置，安放
shake|shakes|shook|shaken|shaking|摇动
shine|shines|shone,shined|shone,shined|shining|照亮，发光
shoot|shoots|shot|shot|shooting|射击
show|shows|showed|shown,showed|showing|展示
shut|shuts|shut|shut|shutting|关闭
sing|sings|sang|sung|singing|唱
sink|sinks|sank|sunk|sinking|下沉
sit|sits|sat|sat|sitting|坐
slay|slays|slew|slain|slaying|杀死
sleep|sleeps|slept|slept|sleeping|睡觉
smite|smites|smote|smitten|smiting|击打
sow|sows|sowed|sown,sowed|sowing|播种
speak|speaks|spoke|spoken|speaking|说话
spend|spends|spent|spent|spending|花费
spread|spreads|spread|spread|spreading|传播
spring|springs|sprang|sprung|springing|跃起，涌出
stand|stands|stood|stood|standing|站立
steal|steals|stole|stolen|stealing|偷窃
stick|sticks|stuck|stuck|sticking|粘住
strike|strikes|struck|struck,stricken|striking|打击
swear|swears|swore|sworn|swearing|发誓
sweep|sweeps|swept|swept|sweeping|扫
swim|swims|swam|swum|swimming|游泳
take|takes|took|taken|taking|拿，带走
teach|teaches|taught|taught|teaching|教导
tear|tears|tore|torn|tearing|撕
tell|tells|told|told|telling|告诉
think|thinks|thought|thought|thinking|思考，认为
throw|throws|threw|thrown|throwing|扔
tread|treads|trod|trodden,trod|treading|踩踏
understand|understands|understood|understood|understanding|理解
undertake|undertakes|undertook|undertaken|undertaking|着手，承担
uphold|upholds|upheld|upheld|upholding|支持
wake|wakes|woke,waked|woken,waked|waking|醒来
wear|wears|wore|worn|wearing|穿戴
weep|weeps|wept|wept|weeping|哭泣
win|wins|won|won|winning|赢
withdraw|withdraws|withdrew|withdrawn|withdrawing|撤回
write|writes|wrote|written|writing|写
arise|arises|arose|arisen|arising|起来，出现
awake|awakes|awoke|awoken|awaking|醒来`;
  const regular=`accept 接受
accompany 陪伴
accuse 指控
acknowledge 承认
act 行动
add 增加
admit 承认
adopt 收养，采用
advise 建议
afflict 折磨
agree 同意
allow 允许
anoint 膏立
answer 回答
appear 出现
appoint 任命
approach 接近
approve 批准
argue 争论
arrange 安排
arrest 逮捕
ask 询问，请求
assemble 聚集
attack 攻击
attend 出席
avoid 避免
baptize 施洗
beg 恳求
believe 相信
betray 背叛
bless 祝福
boast 自夸
borrow 借入
bow 鞠躬
burn 燃烧
bury 埋葬
call 呼叫，称呼
care 关心
carry 携带，搬运
cause 导致
celebrate 庆祝
change 改变
charge 指控，负责，收费
chase 追赶
clean 清洁
cleanse 洁净
climb 攀登
close 关闭
collect 收集
command 命令
compare 比较
compel 强迫
complain 抱怨
complete 完成
conceive 怀孕，构想
condemn 定罪，谴责
confess 承认
confirm 确认
conquer 征服
consecrate 分别为圣
consider 考虑
continue 继续
correct 纠正
count 数算
cover 覆盖
create 创造
cross 穿过
crucify 钉十字架
cry 哭喊
curse 咒诅
dance 跳舞
deceive 欺骗
declare 宣告
dedicate 奉献
defend 防守
deliver 交付，解救
deny 否认
depart 离开
depend 依赖
descend 下来
destroy 毁坏
determine 决定
devote 奉献
die 死亡
direct 指引
divide 分开
dwell 居住
earn 赚取
eat 吃
encourage 鼓励
end 结束
engage 使参与；订婚
enroll 登记
enter 进入
establish 建立
exalt 高举
examine 检查
exchange 交换
exile 放逐
expect 期待
explain 解释
fail 失败
fast 禁食
fear 害怕
fetch 取来
fill 填满
finish 完成
follow 跟随
form 形成
found 建立
fulfill 实现，应验
gather 聚集
glorify 荣耀
grant 准予
greet 问候
guard 守护
guide 引导
handle 处理
happen 发生
hate 恨
heal 医治
help 帮助
honor 尊敬
hope 希望
hunger 饥饿
identify 识别
imprison 监禁
increase 增加
inherit 继承
inquire 询问
instruct 指示
intend 打算
invite 邀请
join 加入
judge 审判
justify 证明正当，称义
kill 杀死
kiss 亲吻
knock 敲
labor 劳作
lack 缺乏
lament 哀叹
laugh 笑
learn 学习
lift 举起
listen 听
live 居住，生活
look 看
love 爱
magnify 颂扬，放大
marry 结婚
measure 测量
mention 提及
miss 错过
mock 嘲笑
move 移动
multiply 增多
murmur 抱怨
name 命名
need 需要
notice 注意
obey 顺从
object 反对
observe 观察，遵守
offer 提供，献上
open 打开
order 命令
organize 组织
pass 经过
perceive 察觉
perform 执行
permit 允许
persecute 迫害
persuade 劝说
place 放置
plan 计划
plant 种植
please 使满意
pledge 保证，许诺
pour 倾倒
praise 赞美
pray 祷告
preach 传道
prepare 准备
present 呈现
preserve 保存
proceed 前进
proclaim 宣告
produce 生产
promise 承诺
prophesy 预言
protect 保护
provide 提供
publish 发布
punish 惩罚
purify 洁净
question 询问
raise 举起，养育
reach 到达
receive 接受
reconcile 和解
recover 恢复
redeem 救赎
refuse 拒绝
reign 统治
reject 拒绝
rejoice 喜乐
release 释放
remain 留下
remember 记得
remind 提醒
remove 移除
repent 悔改
report 报告
request 请求
require 要求
rescue 营救
resist 抵抗
rest 休息
restore 恢复
return 返回
reveal 揭示
revive 复兴
roll 滚动
rule 统治
sacrifice 献祭，牺牲
satisfy 满足
save 拯救
saw 锯
scatter 分散
search 搜寻
separate 分离
serve 服事
settle 定居
share 分享
shepherd 牧养，带领
shout 喊叫
sign 签署
sin 犯罪
slip 滑倒
smile 微笑
sound 发声
stir 搅动，激起
stop 停止
strengthen 加强
study 学习
submit 提交，顺服
suffer 受苦
summon 召唤
supply 供应
support 支持
surround 包围
suspect 怀疑
talk 交谈
taste 品尝
tempt 试探
test 测试
testify 作见证
thank 感谢
touch 触摸
trace 追溯
train 训练
travel 旅行
tremble 颤抖
trust 信任
try 尝试
turn 转动，转向
unite 联合
use 使用
visit 拜访
wait 等待
walk 行走
want 想要
warn 警告
wash 清洗
watch 观看，看守
welcome 欢迎
wish 希望
witness 作见证
wonder 感到惊奇
work 工作
worship 敬拜
wound 伤害
yield 让步，产生`;
  const roots=new Map(),forms=new Map();
  function add(base,third,past,part,ing,meaning){
    if(roots.has(base))return;
    const r={base,third,past,part,ing,meaning};roots.set(base,r);
    for(const [type, str] of [['原形',base],[base==='be'?'现在时（am/is/are）':'第三人称单数',third],['过去式',past],['过去分词',part],['现在分词／动名词形式',ing]])for(const form of str.split(',')){
      const a=forms.get(form)||[];let hit=a.find(x=>x.root===r);if(!hit){hit={root:r,types:[]};a.push(hit);forms.set(form,a)}hit.types.push(type);
    }
  }
  irregular.split('\n').forEach(l=>add(...l.split('|')));
  const spellingDouble=new Set('admit beg compel drop permit plan regret sin slip stir stop submit'.split(' '));
  regular.split('\n').forEach(l=>{
    const [b,...m]=l.split(' '),y=/[^aeiou]y$/.test(b),e=b.endsWith('e'),double=spellingDouble.has(b),stem=double?b+b.at(-1):b;
    add(b,y?b.slice(0,-1)+'ies':/(s|sh|ch|x|z|o)$/.test(b)?b+'es':b+'s',y?b.slice(0,-1)+'ied':e?b+'d':stem+'ed',y?b.slice(0,-1)+'ied':e?b+'d':stem+'ed',b.endsWith('ie')?b.slice(0,-2)+'ying':e&&!/(ee|ye|oe)$/.test(b)?b.slice(0,-1)+'ing':stem+'ing',m.join(' '));
  });
  // Common variant spellings and same-spelling verb senses.
  function alias(surface,base,type){const root=roots.get(base);const a=forms.get(surface)||[];if(!a.some(x=>x.root===root)){a.push({root,types:[type]});forms.set(surface,a)}}
  alias('worshipped','worship','过去式／过去分词');alias('worshipping','worship','现在分词／动名词形式');
  alias('burnt','burn','过去式／过去分词');alias('learnt','learn','过去式／过去分词');alias('dwelt','dwell','过去式／过去分词');
  alias('travelled','travel','过去式／过去分词');alias('traveling','travel','现在分词／动名词形式');alias('traveled','travel','过去式／过去分词');
  const norm=w=>String(w).toLowerCase().replace(/’/g,"'");
  const isaBasic=w=>basic.has(norm(w));
  function get(w){return forms.get(norm(w))||[]}
  // Only assert a contextual sense when a specific attested construction matches.
  function contextual(w,text){
    const x=norm(w),t=norm(text||'');
    if(x==='engaged'&&/\b(?:was|were|is|are|been) engaged to\b/.test(t))return {title:'本节用法：be engaged to somebody',message:'与某人订婚。engaged 源自动词 engage 的过去分词，这里作形容词，描述已经订婚的状态，不是单纯的一般过去时。',example:'She is engaged to James.',translation:'她和詹姆斯订婚了。',ipa:'/ɪnˈɡeɪdʒd/'};
    if(x==='carrying'&&/\bcarrying away\b/.test(t))return {title:'本节用法：carrying away',message:'carry away 表带走、迁走；the carrying away 指迁移或被掳这件事。这里 carrying 是动名词形式。',example:'The workers are carrying away the old boxes.',translation:'工人们正在把旧箱子搬走。'};
    if(x==='became'&&/\bbecame the father of\b/.test(t))return {title:'本节用法：became the father of',message:'成为……的父亲；在家谱中表示生了某人。became 是 become 的不规则过去式。',example:'He became a father last year.',translation:'他去年当了父亲。'};
    return null;
  }
  function render(w,text,esc,button){
    const hits=get(w);if(!hits.length||isaBasic(w))return '';
    const c=contextual(w,text),surface=norm(w);
    let h='<section class="morph-card" style="margin:12px 0;padding:12px;border:1px solid var(--line,#d5e1da);border-radius:10px"><h4 style="margin:0 0 8px">词形还原</h4>';
    if(c)h+='<p><strong>'+esc(c.title)+'</strong></p>'+(c.ipa?'<p class="ipa">'+esc(c.ipa)+'</p>':'')+'<p>'+esc(c.message)+'</p><p>'+esc(c.example)+' '+button(c.example)+'</p><p class="muted">'+esc(c.translation)+'</p>';
    if(hits.length>1)h+='<p class="muted">此拼写对应多个可能的原形，请结合上下文判断。</p>';
    for(const {root:r,types} of hits){
      h+='<div style="margin:8px 0"><strong>'+esc(surface)+' → '+esc(r.base)+'</strong> '+button(r.base)+'<p>'+esc(types.join(' / '))+' · '+esc(r.meaning)+'</p><div style="font-size:.94em;line-height:1.7">原形：'+esc(r.base)+'<br>'+(r.base==='be'?'现在时：':'第三人称单数：')+esc(r.third.replaceAll(',',' / '))+'<br>过去式：'+esc(r.past.replaceAll(',',' / '))+'<br>过去分词：'+esc(r.part.replaceAll(',',' / '))+'<br>现在分词：'+esc(r.ing.replaceAll(',',' / '))+'</div></div>';
    }
    h+='<p class="muted" style="font-size:.82em">离线词形库；词形不等于本句时态。同一形式还可能充当名词、形容词等。</p></section>';
    return h;
  }
  return {get,isaBasic,contextual,render,rootCount:roots.size};
})();
