"""Original teaching rules; no dictionary/database content copied.
Rules describe only the matched expression, not a verified whole-verse interpretation.
"""
# pattern | label | form | meaning | distinction | usage example | translation
VOCAB = r"""\b(in the beginning)\b|in the beginning|时间短语|在起初|at the beginning 常指某件事开始时；in the beginning 常指最初阶段。|In the beginning, the work was difficult.|刚开始时工作很难。
\b(bear fruit|bears fruit|bearing fruit|brought forth fruit|produce fruit)\b|bear fruit|动词短语|结果实；产生结果|fruit 可指果实或比喻成果；result 泛指结果。|Good habits bear fruit over time.|好习惯久而久之会产生效果。
\b(cast lots|draw lots|by lot)\b|cast lots / by lot|固定搭配|抽签；以抽签方式|a lot of 是许多；lot 在这个固定表达中指签。|We drew lots to decide who would go first.|我们抽签决定谁先开始。
\b(gave birth|give birth|giving birth)\b|give birth|动词短语|分娩，生育|conceive 是受孕；pregnant 是怀孕的状态；be born 从孩子角度说出生。|She gave birth to a son.|她生了一个儿子。
\b(according to)\b|according to|介词短语|按照，根据|depending on 表取决于；in accordance with 较正式。|Follow the instructions according to the manual.|依照手册说明操作。
\b(look(?:ed|ing|s)? for)\b|look for|短语动词|寻找|find 强调找到；search for 强调搜寻。|I'm looking for my keys.|我正在找钥匙。
\b(give thanks|gave thanks|giving thanks)\b|give thanks|动词短语|感谢，感恩|thank 后直接接人；be grateful for 后接感谢的原因。|We gave thanks for the meal.|我们为这顿饭感恩。
\b(be afraid|was afraid|were afraid|are afraid|is afraid)\b|be afraid|系表结构|害怕，担心|afraid 常作表语；terrified 语气更强；anxious 偏担忧。|Don't be afraid to ask questions.|不要害怕提出问题。
\b(behold)\b|behold|书面动词／感叹词|看哪，注意|现代口语中常用 look 或 notice；圣经保留郑重的语气。|Look at what happened next.|看看后来发生了什么。
\b(forever|for ever)\b|forever|副词|永远|ever 在疑问句中常指曾经；forever 表无尽或很长时间。|I will remember this forever.|我会永远记住这件事。
\b(covenant|covenants)\b|covenant|名词 /ˈkʌvənənt/|约，盟约|agreement 是一般协议；contract 通常是具有法律效力的合同；covenant 较郑重。|They made a lasting agreement.|他们达成了长期协议。
\b(mercy|mercies)\b|mercy|名词 /ˈmɜːrsi/|怜悯，宽恕|mercy 强调宽恕或免予严厉对待；compassion 强调体恤痛苦。|The judge showed mercy.|法官表现出宽容。
\b(compassion)\b|compassion|名词 /kəmˈpæʃən/|怜悯，同情|empathy 强调理解他人感受；compassion 常含帮助的意愿。|She showed compassion to her neighbor.|她关怀邻居。
\b(grace)\b|grace|名词 /ɡreɪs/|恩典，优雅|圣经中常指恩典；日常也可指优雅，不能机械套用。|She handled the situation with grace.|她得体地处理了这个情况。
\b(righteousness)\b|righteousness|名词 /ˈraɪtʃəsnəs/|公义，正直|justice 强调公正；honesty 强调诚实。|He acted with honesty and fairness.|他行事诚实公正。
\b(righteous)\b|righteous|形容词 /ˈraɪtʃəs/|公义的，正直的|right 可指正确的；upright 表正直的品格。|She is an upright and honest person.|她是一位正直诚实的人。
\b(wickedness)\b|wickedness|名词 /ˈwɪkɪdnəs/|邪恶，恶行|evil 可作名词或形容词；wickedness 强调恶的性质或行为。|The story contrasts kindness with evil.|这个故事将善良与邪恶作对比。
\b(wicked)\b|wicked|形容词 /ˈwɪkɪd/|邪恶的|bad 泛指不好；wicked 道德色彩更强。|The story warns against wicked deeds.|这个故事警告人不要做恶事。
\b(iniquity|iniquities)\b|iniquity|名词 /ɪˈnɪkwəti/|罪孽，不义|sin 是罪；wrongdoing 是不当行为；iniquity 更书面。|The report exposed serious wrongdoing.|报告揭露了严重不当行为。
\b(transgression|transgressions)\b|transgression|名词 /trænzˈɡreʃən/|过犯，违犯|violation 强调违反规则；transgression 常见于道德或宗教语境。|The rule violation was investigated.|违规行为受到调查。
\b(repentance)\b|repentance|名词 /rɪˈpentəns/|悔改|regret 是后悔；remorse 强调懊悔；repentance 强调转变。|True repentance involves change.|真正的悔改包含改变。
\b(repent|repents|repented|repenting)\b|repent|动词 /rɪˈpent/|悔改|regret 表遗憾；repent 更郑重、常带有道德转变含义。|He regretted his mistake and changed his behavior.|他为错误后悔并改变了自己的行为。
\b(forgive|forgives|forgave|forgiven|forgiving)\b|forgive|动词 /fərˈɡɪv/|宽恕，原谅|pardon 可指正式赦免；excuse 可指宽容小过失。|Please forgive me for being late.|请原谅我迟到。
\b(salvation)\b|salvation|名词 /sælˈveɪʃən/|救恩，拯救|rescue 指具体救援；salvation 常带有宗教色彩。|The rescuers arrived just in time.|救援人员及时赶到。
\b(redeem|redeemed|redeems|redeeming)\b|redeem|动词 /rɪˈdiːm/|赎回，救赎|rescue 指救出；redeem 也可指兑换券或挽回。|You can redeem the coupon online.|你可以在线兑换优惠券。
\b(redemption)\b|redemption|名词 /rɪˈdempʃən/|救赎，赎回|ransom 指赎金；rescue 指救援。|The story is about redemption and hope.|故事讲述救赎与希望。
\b(deliverance)\b|deliverance|名词 /dɪˈlɪvərəns/|解救，脱离|delivery 常指递送；deliverance 强调脱离困境。|They hoped for relief from their troubles.|他们盼望摆脱困境。
\b(deliver|delivers|delivered|delivering)\b|deliver|动词 /dɪˈlɪvər/|交付，递送；解救|deliver from 表从某处解救；deliver to 表递交目的地。|Please deliver the package to my office.|请把包裹送到我的办公室。
\b(bless|blesses|blessed|blessing)\b|bless|动词 /bles/|赐福，祝福；称颂|hope 表希望；praise 表称赞；bless 在圣经里有不同用法。|May God bless your family.|愿神赐福你的家庭。
\b(blessings)\b|blessings|复数名词 /ˈblesɪŋz/|祝福，恩惠|benefits 指益处；blessing 可指令人感恩的福分。|Count your blessings.|数算你的恩典。
\b(worship|worships|worshiped|worshiping|worshipped)\b|worship|动词或名词 /ˈwɜːrʃɪp/|敬拜，崇拜|respect 表尊重；admire 表欣赏；worship 宗教色彩更强。|They gathered to worship together.|他们聚集在一起敬拜。
\b(sacrifice|sacrifices|sacrificed|sacrificing)\b|sacrifice|名词或动词 /ˈsækrɪfaɪs/|祭物，献祭；牺牲|offering 指奉献物；give up 指放弃。|He made sacrifices for his family.|他为家庭作出牺牲。
\b(offering|offerings)\b|offering|名词 /ˈɔːfərɪŋ/|奉献物，祭物|gift 是礼物；donation 常指捐赠。|They made a donation to the charity.|他们向慈善机构捐了款。
\b(altar|altars)\b|altar|名词 /ˈɔːltər/|祭坛|altar 与 alter（改变）拼写不同，常同音。|The old church has a stone altar.|这座老教堂有一个石祭坛。
\b(priest|priests)\b|priest|名词 /priːst/|祭司，神父|pastor 常指牧师；priest 在圣经中常指祭司。|The priest led the service.|神父主持礼拜。
\b(prophet|prophets)\b|prophet|名词 /ˈprɑːfɪt/|先知|profit 是利润，发音相近；prediction 是预测。|The prophet spoke to the people.|先知向众人说话。
\b(prophecy|prophecies)\b|prophecy|名词 /ˈprɑːfəsi/|预言|prediction 是一般预测；prophesy 是动词。|The book records an ancient prophecy.|这本书记载了一则古老的预言。
\b(disciple|disciples)\b|disciple|名词 /dɪˈsaɪpəl/|门徒，追随者|student 泛指学生；follower 指追随者。|A disciple learns from a teacher.|门徒向老师学习。
\b(apostle|apostles)\b|apostle|名词 /əˈpɑːsəl/|使徒|messenger 指送信者；disciple 指门徒。|The letter was written by an apostle.|这封信由一位使徒写成。
\b(kingdom|kingdoms)\b|kingdom|名词 /ˈkɪŋdəm/|国，王国|nation 指民族或国家；kingdom 强调王权或管辖领域。|The ancient kingdom was large.|那个古老的王国很大。
\b(throne|thrones)\b|throne|名词 /θroʊn/|王位，宝座|chair 是椅子；throne 也比喻王权。|The king sat on his throne.|国王坐在宝座上。
\b(servant|servants)\b|servant|名词 /ˈsɜːrvənt/|仆人，服务者|employee 指雇员；slave 指奴隶；servant 依语境表示仆人或服事者。|A public servant works for the community.|公职人员为社区服务。
\b(bondage)\b|bondage|名词 /ˈbɑːndɪdʒ/|束缚，奴役|slavery 指奴隶制；captivity 指被囚禁状态。|The story describes freedom from bondage.|故事讲述从束缚中获得自由。
\b(captivity)\b|captivity|名词 /kæpˈtɪvəti/|被囚禁，俘虏状态|prison 指监狱；exile 指流亡或被放逐。|The animals were raised in captivity.|这些动物在圈养环境中长大。
\b(exile|exiles|exiled)\b|exile|名词或动词 /ˈeksaɪl/|流亡，放逐|migration 是迁移；exile 常含被迫离乡之意。|He lived in exile for years.|他流亡多年。
\b(wilderness)\b|wilderness|名词 /ˈwɪldərnəs/|旷野，荒野|desert 强调干旱；wilderness 不一定是沙漠。|They hiked in the wilderness.|他们在荒野徒步。
\b(tabernacle)\b|tabernacle|名词 /ˈtæbərnækəl/|会幕，帐幕|tent 是帐篷；tabernacle 在旧约常指会幕。|They pitched a tent near the river.|他们在河边搭了帐篷。
\b(sanctuary|sanctuaries)\b|sanctuary|名词 /ˈsæŋktʃueri/|圣所，庇护所|shelter 是避难处；sanctuary 可指神圣或安全的地方。|The refuge provided sanctuary for the birds.|保护区为鸟类提供栖息庇护。
\b(consecrate|consecrated|consecrating)\b|consecrate|动词 /ˈkɑːnsɪkreɪt/|分别为圣，奉献|dedicate 指奉献或专用于；consecrate 常用于宗教礼仪。|They dedicated the hall to community service.|他们将礼堂用于社区服务。
\b(holy|holiness)\b|holy / holiness|形容词或名词|圣洁的；圣洁|sacred 强调神圣；holy 常与宗教、神性有关。|The site is considered sacred.|这个地方被视为神圣。
\b(unclean)\b|unclean|形容词 /ʌnˈkliːn/|不洁净的|dirty 通常是物理脏污；unclean 在律法语境可指礼仪不洁。|The water is not clean enough to drink.|这水不够干净，不能饮用。
\b(purify|purified|purifying)\b|purify|动词 /ˈpjʊrəfaɪ/|净化，洁净|clean 泛指清洁；purify 强调去除杂质。|This filter purifies water.|这个过滤器净化水。
\b(atone|atonement)\b|atone / atonement|动词或名词|赎罪，补偿|apologize 指道歉；make amends 指弥补过错。|He tried to make amends for his mistake.|他努力弥补自己的过错。
\b(shepherd|shepherds)\b|shepherd|名词或动词 /ˈʃepərd/|牧羊人；牧养、带领|作名词指牧羊人；作动词指牧养、照管、引导。|The shepherd watched the flock.|牧羊人看守羊群。
\b(flock|flocks)\b|flock|名词 /flɑːk/|羊群，鸟群|herd 常指牛等大型动物群；flock 常用于羊、鸟。|A flock of birds flew overhead.|一群鸟从头顶飞过。
\b(harvest|harvests|harvested)\b|harvest|名词或动词 /ˈhɑːrvəst/|收获，收割|reap 是收割或收获成果；crop 指作物。|Farmers harvest wheat in summer.|农民在夏天收割小麦。
\b(sow|sows|sowed|sowing|sown)\b|sow|动词 /soʊ/|播种|plant 更泛指种植；sew 是缝纫，同音。|We sow seeds in spring.|我们春天播种。
\b(reap|reaps|reaped|reaping)\b|reap|动词 /riːp/|收割，收获|harvest 可作名词或动词；reap the benefits 指获得回报。|You may reap the benefits later.|你以后可能会获得回报。
\b(vineyard|vineyards)\b|vineyard|名词 /ˈvɪnjərd/|葡萄园|orchard 指果园；garden 指花园或菜园。|We visited a vineyard last summer.|去年夏天我们参观了葡萄园。
\b(vine|vines)\b|vine|名词 /vaɪn/|藤，葡萄树|branch 指枝条；root 指根；vine 指藤本植物。|The vine climbed over the fence.|藤蔓爬过了栅栏。
\b(fountain|fountains)\b|fountain|名词 /ˈfaʊntən/|泉源，喷泉|spring 可指天然泉水；fountain 也指喷泉装置。|There is a fountain in the park.|公园里有一个喷泉。
\b(pilgrimage)\b|pilgrimage|名词 /ˈpɪlɡrəmɪdʒ/|朝圣，旅程|journey 指旅程；pilgrimage 常有宗教或精神目的。|They went on a pilgrimage.|他们踏上朝圣之旅。
\b(vow|vows|vowed)\b|vow|名词或动词 /vaʊ/|誓言，许愿|promise 是承诺；oath 是郑重宣誓。|They made a solemn vow.|他们作出郑重誓言。
\b(oath|oaths)\b|oath|名词 /oʊθ/|誓言|vow 常是个人郑重承诺；oath 常指正式宣誓。|The witness took an oath.|证人宣了誓。
\b(commandment|commandments)\b|commandment|名词 /kəˈmændmənt/|诫命|command 指命令；instruction 指指示；commandment 常用于宗教戒律。|Follow the instructions carefully.|仔细遵循说明。
\b(statute|statutes)\b|statute|名词 /ˈstætʃuːt/|法规，条例|law 是法律总称；statute 强调成文法。|The statute sets out the requirements.|这项法规列出了要求。
\b(ordinance|ordinances)\b|ordinance|名词 /ˈɔːrdənəns/|条例，规定|rule 指通用规则；ordinance 常指正式条例。|The city passed a new ordinance.|市政府通过了一项新条例。
\b(precept|precepts)\b|precept|名词 /ˈpriːsept/|训则，准则|principle 指原则；instruction 指具体指示。|Honesty is an important principle.|诚实是一项重要原则。
\b(testimony|testimonies)\b|testimony|名词 /ˈtestəmoʊni/|见证，证词|evidence 指证据；testimony 指陈述或见证。|The witness gave testimony in court.|证人在法庭作证。
\b(witness|witnesses|witnessed)\b|witness|名词或动词 /ˈwɪtnəs/|见证人；亲眼看见|see 是一般看见；witness 强调亲历。|She witnessed the event.|她亲眼见证了这个事件。
\b(faithful)\b|faithful|形容词 /ˈfeɪθfəl/|忠心的，可靠的|reliable 强调可靠；loyal 强调忠诚。|She is faithful to her promises.|她信守承诺。
\b(faith)\b|faith|名词 /feɪθ/|信心，信仰|belief 指相信或信念；trust 指信任。|I have faith in your ability.|我相信你的能力。
\b(wisdom)\b|wisdom|名词 /ˈwɪzdəm/|智慧|knowledge 是知识；wisdom 强调判断和运用知识。|Age does not always bring wisdom.|年龄并不总能带来智慧。
\b(understanding)\b|understanding|名词或分词 /ˌʌndərˈstændɪŋ/|理解，领悟|knowledge 指知识；comprehension 强调理解。|We need a better understanding of the problem.|我们需要更深入地理解这个问题。
\b(discern|discerns|discerned)\b|discern|动词 /dɪˈsɜːrn/|辨别，识别|recognize 强调认出；distinguish 强调区分。|It is hard to discern the difference.|很难辨别两者差异。
\b(knowledge)\b|knowledge|名词 /ˈnɑːlɪdʒ/|知识，认识|knowledge 通常不可数；information 是信息；wisdom 是智慧。|She has extensive knowledge of history.|她有丰富的历史知识。
\b(folly)\b|folly|名词 /ˈfɑːli/|愚昧，愚行|foolishness 指愚蠢；mistake 指错误。|It was foolish to ignore the warning.|忽视警告是愚蠢的。
\b(prudence|prudent)\b|prudence / prudent|名词或形容词|谨慎，审慎的|caution 指小心；prudence 强调审慎判断。|It is prudent to save for emergencies.|为紧急情况存钱是审慎的。
\b(humble|humbled|humbles)\b|humble|形容词或动词 /ˈhʌmbəl/|谦卑；使谦卑|modest 常指不夸耀；humble 强调不自高。|She remained humble after her success.|成功之后她仍保持谦逊。
\b(exalt|exalts|exalted)\b|exalt|动词 /ɪɡˈzɔːlt/|高举，尊崇|praise 是称赞；elevate 指抬升。|The ceremony honored the volunteers.|仪式表彰了志愿者。
\b(glory|glorious)\b|glory / glorious|名词或形容词|荣耀；荣耀的|honor 强调尊荣；splendor 强调壮丽。|The morning sky was glorious.|清晨的天空极其壮丽。
\b(praise|praised|praises|praising)\b|praise|名词或动词 /preɪz/|赞美，称赞|compliment 常指具体赞美；thank 是感谢。|The manager praised the team.|经理称赞了团队。
\b(rejoice|rejoiced|rejoicing)\b|rejoice|动词 /rɪˈdʒɔɪs/|欢喜，喜乐|be glad 更日常；celebrate 指庆祝。|They rejoiced at the good news.|他们因好消息欢喜。
\b(sorrow|sorrows)\b|sorrow|名词 /ˈsɑːroʊ/|悲伤，忧愁|sadness 是一般悲伤；grief 常指深切悲痛。|She expressed sorrow for the loss.|她对损失表达悲伤。
\b(lament|lamented|lamentation)\b|lament|动词或名词 /ləˈment/|哀悼，悲叹|mourn 指哀悼；complain 指抱怨。|They mourned the loss of their friend.|他们哀悼失去的朋友。
\b(trouble|troubles|troubled)\b|trouble|名词或动词 /ˈtrʌbəl/|困难，烦扰|problem 指问题；distress 指严重痛苦。|I'm having trouble with my computer.|我的电脑遇到了问题。
\b(affliction|afflictions|afflicted)\b|affliction|名词或动词变形|苦难，受苦|suffering 泛指痛苦；hardship 指艰难处境。|The family endured great hardship.|这个家庭经历了很大的困难。
\b(tribulation|tribulations)\b|tribulation|名词 /ˌtrɪbjəˈleɪʃən/|患难，苦难|trouble 较日常；tribulation 较书面。|They endured many hardships.|他们忍受了许多艰难。
\b(endure|endures|endured|enduring)\b|endure|动词 /ɪnˈdʊr/|忍受，持续|tolerate 指容忍；persevere 指坚持努力。|This material can endure high temperatures.|这种材料能承受高温。
\b(perish|perishes|perished)\b|perish|动词 /ˈperɪʃ/|灭亡，死去|die 是一般死亡；perish 较书面。|Without water, the plants may perish.|没有水，植物可能枯死。
\b(dwell|dwells|dwelt|dwelling)\b|dwell|动词 /dwel/|居住，停留|live 最常见；reside 较正式；dwell on 意为反复思考。|They reside in a small town.|他们居住在一个小镇。
\b(abide|abides|abode|abiding)\b|abide|动词 /əˈbaɪd/|停留，常住；遵守|remain 表留下；abide by 指遵守。|We must abide by the rules.|我们必须遵守规则。
\b(seek|seeks|sought|seeking)\b|seek|动词 /siːk/|寻求，寻找|seek 较正式；look for 更口语；sought 是过去式。|We seek a solution to the problem.|我们寻求解决问题的方法。
\b(flee|flees|fled|fleeing)\b|flee|动词 /fliː/|逃离|escape 强调逃脱；run away 较口语；fled 是过去式。|People fled from the danger.|人们逃离危险。
\b(restore|restores|restored|restoring)\b|restore|动词 /rɪˈstɔːr/|恢复，归还|repair 指修理；restore 强调回到原有状态。|They restored the old building.|他们修复了旧建筑。
\b(establish|established|establishes)\b|establish|动词 /ɪˈstæblɪʃ/|建立，确立|set up 较口语；found 常指创立组织。|The company established a new office.|公司设立了新办公室。
\b(appoint|appointed|appoints)\b|appoint|动词 /əˈpɔɪnt/|任命，指定|assign 指分配任务；elect 指选举。|She was appointed team leader.|她被任命为团队负责人。
\b(inherit|inherits|inherited|inheritance)\b|inherit / inheritance|动词或名词|继承；产业、遗产|receive 指收到；inherit 强调通过继承获得。|She inherited her grandfather's house.|她继承了爷爷的房子。
\b(possess|possesses|possessed|possession)\b|possess / possession|动词或名词|拥有，占有；财产|own 强调所有权；have 更广泛。|He owns a small business.|他拥有一家小公司。
\b(abundance|abundant)\b|abundance / abundant|名词或形容词|丰盛；充足的|plenty 指很多或足够；abundant 较正式。|Fresh fruit is abundant in summer.|夏天新鲜水果很丰富。
\b(plague|plagues)\b|plague|名词或动词 /pleɪɡ/|灾祸，瘟疫；困扰|disease 指疾病；disaster 泛指灾难。|The project was plagued by delays.|这个项目一直受到延期困扰。
\b(famine|famines)\b|famine|名词 /ˈfæmɪn/|饥荒|hunger 指饥饿；famine 指大范围严重粮食短缺。|The region suffered a severe famine.|该地区遭受严重饥荒。
\b(drought)\b|drought|名词 /draʊt/|干旱|dryness 指干燥；drought 特指长期缺雨。|The drought damaged the crops.|干旱损害了庄稼。
\b(manna)\b|manna|名词 /ˈmænə/|吗哪|在圣经中为特定食物名称，现代英语也可比喻意外获得的恩惠。|The unexpected help was a gift.|意外的帮助是一份礼物。
\b(gentiles|gentile)\b|Gentile|名词或形容词 /ˈdʒentaɪl/|外邦人，非犹太人|foreigner 指外国人；Gentile 是特定宗教民族语境。|The text distinguishes Jews and Gentiles.|经文区分犹太人与外邦人。
\b(tribe|tribes)\b|tribe|名词 /traɪb/|支派，部族|clan 指家族或氏族；tribe 指较广的部族。|The book describes twelve tribes.|书中描述十二个支派。
\b(descendant|descendants)\b|descendant|名词 /dɪˈsendənt/|后裔|ancestor 是祖先；offspring 指后代，常作集合名词。|They are descendants of early settlers.|他们是早期定居者的后代。
\b(begot|begotten)\b|beget|动词 /bɪˈɡet/|生育，产生|begot 是过去式；begotten 是过去分词；现代日常多用 have a child。|They had three children.|他们有三个孩子。
\b(the son of|sons of|daughter of|daughters of)\b|son / daughter of|名词短语|……的儿子／女儿|descendant of 指后裔，不一定是一代；son/daughter of 描述亲子或身份关系。|She is the daughter of a teacher.|她是一位教师的女儿。
\b(pleased|well pleased)\b|pleased|形容词 /pliːzd/|高兴的，满意的|happy 强调快乐；satisfied 强调达到期待；pleased 常接 with 或 to do。|I'm pleased with the results.|我对结果满意。
\b(worthy|unworthy)\b|worthy / unworthy|形容词|值得、配得；不配|worth 后接名词或动名词；worthy 常接 of。|The idea is worthy of attention.|这个想法值得关注。
\b(authority|authorities)\b|authority|名词 /əˈθɔːrəti/|权柄，权限|power 强调力量或能力；permission 指许可。|She has authority to approve the request.|她有权批准申请。
\b(temptation|temptations)\b|temptation|名词 /tempˈteɪʃən/|试探，诱惑|trial 指考验或审判；test 指测试。|Resist the temptation to give up.|抵制放弃的诱惑。
\b(parable|parables)\b|parable|名词 /ˈpærəbəl/|比喻，寓言|analogy 指类比；parable 常指传达道理的故事。|The story illustrates a moral lesson.|这个故事说明一个道理。
\b(hypocrite|hypocrites|hypocrisy)\b|hypocrite / hypocrisy|名词|伪善者；伪善|pretend 是假装；hypocrisy 强调言行不一致。|His actions did not match his words.|他的行动与言语不一致。
\b(synagogue|synagogues)\b|synagogue|名词 /ˈsɪnəɡɑːɡ/|犹太会堂|temple 指圣殿或寺庙；church 指教会或礼拜堂。|They gathered in the synagogue.|他们在会堂聚集。
\b(sabbath)\b|Sabbath|名词 /ˈsæbəθ/|安息日|rest day 泛指休息日；Sabbath 是特定宗教节期称谓。|Sunday is a day of rest for many people.|星期日对许多人来说是休息日。
\b(passover)\b|Passover|名词 /ˈpæsoʊvər/|逾越节|festival 是节庆；Passover 是特定犹太节期。|The family observed Passover.|这家人守逾越节。
\b(baptize|baptized|baptism)\b|baptize / baptism|动词或名词|施洗，受洗；洗礼|wash 指清洗；baptism 是宗教用语。|She was baptized last year.|她去年受了洗。
\b(resurrection)\b|resurrection|名词 /ˌrezəˈrekʃən/|复活|revival 指复兴或恢复活力；resurrection 在圣经常指从死里复活。|The service celebrated the resurrection.|礼拜庆祝复活。
\b(eternal|everlasting)\b|eternal / everlasting|形容词|永恒的，永远的|permanent 强调长期固定；eternal 强调超越时间或无终止。|They hoped for lasting peace.|他们盼望持久和平。
\b(heavenly)\b|heavenly|形容词 /ˈhevənli/|天上的|celestial 多指天体；heavenly 在宗教中指属天的。|The view was heavenly.|风景美得令人陶醉。
\b(angel|angels)\b|angel|名词 /ˈeɪndʒəl/|天使|messenger 指传信者；angle 是角度，拼写不同。|She is an angel to her neighbors.|她待邻居非常善良。
\b(seal|sealed|seals)\b|seal|名词或动词 /siːl/|印，封印；密封|stamp 指盖章；seal 强调封闭或认证。|Seal the envelope before mailing it.|寄出前封好信封。
\b(scroll|scrolls)\b|scroll|名词或动词 /skroʊl/|书卷；滚动|book 指书；scroll 字面指卷轴，现代也指滚动屏幕。|Scroll down to read more.|向下滚动阅读更多。
\b(trumpet|trumpets)\b|trumpet|名词 /ˈtrʌmpɪt/|号角，小号|horn 指号角或动物的角；trumpet 指一种号类乐器。|He plays the trumpet.|他演奏小号。
\b(wrath)\b|wrath|名词 /ræθ/|忿怒|anger 是一般愤怒；wrath 更强烈、书面。|His anger faded after a while.|过了一会儿，他的怒气消了。
\b(judgment|judgments|judgement)\b|judgment|名词 /ˈdʒʌdʒmənt/|审判，判断|decision 是决定；verdict 指裁决；judgment 也指判断力。|Use good judgment when making decisions.|作决定时要运用良好判断力。
\b(condemn|condemned|condemnation)\b|condemn / condemnation|动词或名词|定罪，谴责|judge 可为中性判断；condemn 否定语气更强。|They condemned the harmful behavior.|他们谴责了有害行为。
\b(justify|justified|justification)\b|justify / justification|动词或名词|证明正当；称义|explain 解释；justify 提供正当理由，在宗教语境也有称义含义。|Can you justify the expense?|你能说明这项费用为何合理吗？
\b(obey|obeys|obeyed)\b|obey|动词 /əˈbeɪ/|遵守，服从|follow 指遵循；listen to 是倾听，不一定遵守。|Obey the safety instructions.|遵守安全说明。
\b(rebuke|rebuked|rebukes)\b|rebuke|动词或名词 /rɪˈbjuːk/|责备，斥责|criticize 指批评；rebuke 强调严厉责备。|The coach criticized the unsafe behavior.|教练批评了不安全的行为。
\b(deceive|deceived|deceit)\b|deceive / deceit|动词或名词|欺骗；诡诈|mislead 指误导；lie 指撒谎。|Don't deceive your customers.|不要欺骗客户。
\b(trust|trusts|trusted|trusting)\b|trust|名词或动词 /trʌst/|信任，倚靠|believe 指相信；rely on 强调依赖。|I trust your judgment.|我相信你的判断。
\b(peace)\b|peace|名词 /piːs/|平安，和平|quiet 指安静；piece 是一块，同音但词义不同。|We hope for peace.|我们盼望和平。
\b(neighbor|neighbors|neighbour|neighbours)\b|neighbor|名词 /ˈneɪbər/|邻舍，邻居|neighbor 字面指邻居，也可广义指身边的人；relative 指亲属。|I helped my neighbor with the groceries.|我帮邻居搬杂货。
\b(heart|hearts)\b|heart|名词 /hɑːrt/|心，心灵|heart 可指器官，也常比喻情感或内心；mind 强调思维。|She spoke from her heart.|她发自内心地说话。
\b(soul|souls)\b|soul|名词 /soʊl/|灵魂，心灵；人|spirit 与 soul 均可用于宗教语境，不应无条件等同；body 指身体。|Music can touch the soul.|音乐可以触动心灵。
\b(spirit|spirits)\b|spirit|名词 /ˈspɪrɪt/|灵，精神|Holy Spirit 是圣灵；team spirit 指团队精神，按语境选义。|The team showed great spirit.|团队展现了良好精神风貌。
\b(pray|prays|prayed|praying)\b|pray|动词 /preɪ/|祷告，祈求|ask 是一般请求；pray 通常是向神祷告；prey 是猎物，同音。|We prayed for peace.|我们为和平祷告。
\b(prayer|prayers)\b|prayer|名词 /prer/|祷告|request 指请求；prayer 指祷告或祈求。|She said a short prayer.|她作了简短祷告。
\b(gospel)\b|gospel|名词 /ˈɡɑːspəl/|福音|good news 为好消息；Gospel 也指福音书。|They shared the good news.|他们分享了好消息。
\b(truth)\b|truth|名词 /truːθ/|真理，事实|fact 指事实；truth 强调真实或真理。|Please tell me the truth.|请告诉我真相。
\b(law|laws)\b|law|名词 /lɔː/|法律，律法|rule 指规则；law 在圣经也可指律法整体。|Everyone must follow the law.|每个人都必须遵守法律。
\b(serve|serves|served|serving)\b|serve|动词 /sɜːrv/|服事，服务|work for 指为某人工作；serve 强调提供服务或服从。|She serves her community.|她为社区服务。
\b(assembly|assemblies)\b|assembly|名词 /əˈsembli/|会众，集会|meeting 指会议；assembly 指集合的群体或集会。|The school held an assembly.|学校举行了集会。
\b(congregation)\b|congregation|名词 /ˌkɑːŋɡrəˈɡeɪʃən/|会众，聚集的人群|audience 指听众；congregation 常指宗教聚会的会众。|The congregation sang together.|会众一起唱歌。
\b(remember|remembered|remembers)\b|remember|动词 /rɪˈmembər/|记得，记念|remember to do 指记得去做；remember doing 指记得做过。|Remember to turn off the lights.|记得关灯。
\b(consider|considered|considers)\b|consider|动词 /kənˈsɪdər/|考虑，仔细想|think about 更口语；evaluate 指评估。|Please consider the alternatives.|请考虑其他方案。
\b(know|knows|knew|known)\b|know|动词 /noʊ/|知道，认识|know 表知道；learn 指学习或得知；recognize 指认出。|I knew the answer.|我知道答案。
\b(hear|hears|heard|hearing)\b|hear|动词 /hɪr/|听见，听闻|hear 指听到；listen to 指主动倾听。|I heard a sound outside.|我听到外面有声音。
\b(speak|speaks|spoke|spoken|speaking)\b|speak|动词 /spiːk/|说话，讲话|say 强调说的内容；tell 强调告诉某人；speak 强调讲话行为。|She spoke clearly at the meeting.|她在会上讲得很清楚。
\b(said|says|say)\b|say|动词 /seɪ/|说，表达|say 后常接内容；tell 常接人和内容；speak 指讲话。|He said that he was ready.|他说自己准备好了。
\b(took|taken|take|takes)\b|take|动词 /teɪk/|拿，带，取；承担|bring 强调向说话地点带来；take 常指拿走或带去，也有其他用法。|Take your umbrella with you.|带上你的雨伞。
\b(give|gave|given|gives)\b|give|动词 /ɡɪv/|给，给予|provide 表提供；offer 指提出或主动给予。|She gave me a book.|她给了我一本书。
\b(come|came|comes|coming)\b|come|动词 /kʌm/|来，到来|come 常指向相关地点而来；go 常指离开或前往。|Please come to the office.|请来办公室。
\b(went|go|gone|goes)\b|go|动词 /ɡoʊ/|去，前往|come 表来；leave 表离开；went 为过去式。|We went to the store.|我们去了商店。
\b(made|make|makes)\b|make|动词 /meɪk/|制作，使得；作出|do 强调行动；make 常强调结果或造成某状态。|She made a plan.|她制定了一个计划。
\b(found|find|finds)\b|find|动词 /faɪnd/|找到，发现|look for 指寻找过程；find 强调结果。|I found my keys.|我找到了钥匙。
\b(put|puts)\b|put|动词 /pʊt/|放置|place 较正式；lay 强调放下；put 原形、过去式同形。|Put the book on the table.|把书放在桌上。
\b(stand|stood|stands)\b|stand|动词 /stænd/|站立，立场|sit 指坐；stand for 可指代表；stood 为过去式。|He stood by the door.|他站在门旁。
\b(hand|hands)\b|hand|名词或动词 /hænd/|手；交给|arm 是手臂；in someone's hand 可比喻由某人掌握。|She handed me the document.|她把文件递给我。
\b(day|days)\b|day|名词 /deɪ/|日，天|date 指日期；day 可指一天或时期，按上下文辨认。|We worked for three days.|我们工作了三天。
\b(house|houses)\b|house|名词 /haʊs/|房屋，家族|home 强调家；house 在圣经可指家族或家室。|They bought a house last year.|他们去年买了一栋房子。
\b(land|lands)\b|land|名词 /lænd/|土地，地方|country 指国家或乡间；land 强调陆地或领土。|The land is suitable for farming.|这片土地适合耕作。
\b(people|peoples)\b|people|名词 /ˈpiːpəl/|人们，民族|person 单数；people 通常为复数；peoples 指多个民族。|People from many countries attended.|许多国家的人参加了。
\b(name|names)\b|name|名词或动词 /neɪm/|名字，命名|title 指头衔；surname 指姓。|What is your family name?|你姓什么？
\b(man|men)\b|man / men|名词|人，男子；men 为复数|person 指个人；humankind 指全人类；依上下文理解。|Two men were waiting outside.|两名男子在外面等待。
\b(woman|women)\b|woman / women|名词|女人；women 为复数|woman /ˈwʊmən/；women /ˈwɪmɪn/ 发音不同。|Three women joined the team.|三位女性加入了团队。
\b(child|children)\b|child / children|名词|孩子；children 为不规则复数|kid 较口语；child 更中性。|The children are playing outside.|孩子们在外面玩。
\b(earth)\b|earth|名词 /ɜːrθ/|大地，地球|ground 指地面；world 指世界；earth 依语境选义。|The earth revolves around the sun.|地球围绕太阳运行。
\b(waters|water)\b|water|名词 /ˈwɔːtər/|水；waters 可指水域|water 一般不可数；waters 常用于特定水域。|The water is cold.|水很冷。
\b(mountain|mountains|hill|hills)\b|mountain / hill|名词|高山／丘陵|mountain 通常比 hill 更高更大。|We climbed a hill.|我们爬了一座小山。
\b(river|rivers)\b|river|名词 /ˈrɪvər/|河流|stream 常指小溪；lake 是湖泊。|The river flows through the town.|河流穿过小镇。
\b(city|cities)\b|city|名词 /ˈsɪti/|城市|town 常指规模较小的城镇；village 指村庄。|She lives in a large city.|她住在大城市。
\b(son|sons)\b|son|名词 /sʌn/|儿子|sun 指太阳，同音；child 性别不限。|His son is at school.|他的儿子在学校。
\b(father|fathers)\b|father|名词 /ˈfɑːðər/|父亲，祖先|parent 泛指父母一方；ancestor 指祖先。|My father taught me to drive.|我父亲教我开车。
\b(mother|mothers)\b|mother|名词 /ˈmʌðər/|母亲|parent 指家长；mother 也可作动词表示母亲般照料。|Her mother lives nearby.|她的母亲住在附近。
\b(brother|brothers|brethren)\b|brother / brethren|名词|兄弟，弟兄|sibling 性别不限；brethren 是较古老或宗教性的复数形式。|I have two brothers.|我有两个兄弟。
\b(sister|sisters)\b|sister|名词 /ˈsɪstər/|姐妹|sibling 包括兄弟姐妹；sister 也可称团体中的姐妹。|My sister is a nurse.|我姐姐是护士。
\b(king|kings)\b|king|名词 /kɪŋ/|君王|ruler 泛指统治者；king 特指国王。|The king ruled the country.|国王统治这个国家。
\b(lord)\b|Lord / lord|名词 /lɔːrd/|主，君主|译本大写 LORD 在旧约是特定称谓；lord 也可指主人或爵位。|The title Lord appears in the document.|文件中出现 Lord 这一称号。
\b(god|gods)\b|God / god|名词 /ɡɑːd/|神，神明|大写 God 通常指神；小写 god 可指神明，按原文辨认。|The word God is written with a capital G.|God 的首字母大写。
\b(love|loves|loved|loving)\b|love|名词或动词 /lʌv/|爱，喜爱|like 表喜欢；care for 表关心；love 可作动词或名词。|She loves her family.|她爱自己的家庭。
\b(life|lives)\b|life|名词 /laɪf/|生命，生活|live 是动词；lives 也可为 live 的第三人称形式，须看语境。|Life is full of changes.|生活充满变化。
\b(death)\b|death|名词 /deθ/|死亡|die 是动词；dead 是形容词。|The book discusses life and death.|这本书讨论生命与死亡。
\b(light|lights)\b|light|名词、形容词或动词 /laɪt/|光；轻的；点燃|light 作名词指光；bright 是明亮的；注意多词性。|Turn on the light.|打开灯。
\b(darkness)\b|darkness|名词 /ˈdɑːrknəs/|黑暗|dark 是形容词或名词；darkness 强调黑暗状态。|The room was filled with darkness.|房间里一片黑暗。
\b(fire|fires)\b|fire|名词或动词 /faɪər/|火；开火、解雇|flame 指火焰；fire 作动词另有解雇等含义。|Keep away from the fire.|远离火源。
\b(work|works|worked)\b|work|名词或动词 /wɜːrk/|工作，行为，作品|job 指具体工作岗位；work 常不可数，works 可指作品或行为。|We have a lot of work to do.|我们有许多工作要做。
\b(word|words)\b|word|名词 /wɜːrd/|词，话语|sentence 指句子；message 指信息。|Please read the words aloud.|请大声读出这些词。
\b(way|ways)\b|way|名词 /weɪ/|道路，方式|road 指实际道路；method 指方法；way 两种常见意义均可表达。|There is another way to solve it.|还有另一种解决方法。
\b(hope|hopes|hoped)\b|hope|名词或动词 /hoʊp/|盼望，希望|wish 可表达难实现的愿望；hope 通常期待可能发生的事。|I hope you feel better soon.|希望你早日好起来。
\b(fear|fears|feared|fearing)\b|fear|名词或动词 /fɪr/|害怕，敬畏|be afraid 表害怕；reverence 表敬畏，圣经中的 fear 需结合语境。|She overcame her fear of heights.|她克服了恐高。
\b(good|better|best)\b|good / better / best|形容词|好的；更好；最好|good 是原级，better 比较级，best 最高级。|This is a better solution.|这是更好的解决办法。
\b(evil)\b|evil|名词或形容词 /ˈiːvəl/|邪恶的；恶|bad 泛指不好；evil 道德色彩更强。|The story contrasts good and evil.|故事对比善与恶。
\b(great|greater|greatest)\b|great|形容词 /ɡreɪt/|伟大的，大的|big 偏大小；great 也可强调重要性。|It was a great honor.|这是一项莫大的荣誉。
\b(little|less|least)\b|little / less / least|形容词或限定词|少的；更少；最少、最小；地位最低的|little 可指小或少；least 也可指重要性、地位最低；数量与地位要结合上下文区分。|We have little time left.|我们剩下的时间不多。
\b(many|more|most)\b|many / more / most|限定词等|许多；更多；最多|many 接可数复数；much 接不可数；more 两者均可。|Many people came to help.|许多人前来帮忙。
\b(all|every|each)\b|all / every / each|限定词|全部；每一|all 可接复数；every/each 常接单数，each 强调个体。|Each student received a book.|每个学生收到一本书。
\b(bread)\b|bread|名词 /bred/|面包，粮食|bread 通常不可数；a loaf of bread 指一条面包。|We bought some bread.|我们买了些面包。
\b(wine)\b|wine|名词 /waɪn/|葡萄酒|juice 指果汁；wine 通常不可数。|The menu lists different wines.|菜单列出各种葡萄酒。
\b(gold|silver)\b|gold / silver|名词或形容词|金／银|money 指钱；gold/silver 指金属，也可表颜色。|The ring is made of silver.|这个戒指是银制的。
\b(stone|stones)\b|stone|名词 /stoʊn/|石头|rock 指岩石或较大的石块；stone 常指石头或石材。|They built a stone wall.|他们建了一道石墙。
\b(wood)\b|wood|名词 /wʊd/|木材；树林|tree 指树；wood 常指木材，woods 指树林。|The table is made of wood.|桌子是木制的。
\b(horse|horses|chariot|chariots)\b|horse / chariot|名词|马／战车|chariot 是古代两轮车；carriage 泛指马车。|The horse pulled a cart.|马拉着一辆车。
\b(army|armies)\b|army|名词 /ˈɑːrmi/|军队|soldier 指士兵；troops 指部队。|The army crossed the bridge.|部队穿过了桥。
\b(enemy|enemies)\b|enemy|名词 /ˈenəmi/|敌人|opponent 指对手；rival 指竞争者，不一定是敌人。|They became friends rather than enemies.|他们成了朋友而不是敌人。
\b(battle|battles|war|wars)\b|battle / war|名词|战斗／战争|battle 通常指一场战斗；war 指更长的战争。|The war lasted several years.|战争持续数年。
\b(heartily|wholeheartedly)\b|heartily / wholeheartedly|副词|热诚地，全心地|sincerely 指真诚；wholeheartedly 指全心投入。|I wholeheartedly support the idea.|我全心支持这个想法。
\b(poor|rich)\b|poor / rich|形容词|贫穷的／富有的|poor 也指质量差；rich 也指丰富；勿机械选义。|The charity helps poor families.|慈善机构帮助贫困家庭。
\b(generations|generation)\b|generation|名词 /ˌdʒenəˈreɪʃən/|世代，一代人|ancestor 指祖先；descendant 指后代。|Three generations live in the same house.|三代人住在同一栋房子里。
\b(wise man|wise men)\b|wise man / wise men|名词短语|有智慧的人；智者、谋士|wise 指智慧和良好判断，不等于 smart（聪明）。马太福音2章特指来自东方的博士（Magi），不是现代博士学位。其他经文须按实际语境区别。|My grandfather is a wise man.|我祖父是个有智慧的人。
\b(in the days of)\b|in the days of|时间搭配|在……的年代；……在位期间|days 此处可以表示一段历史时期，不是几天；during the reign of 适用于君主在位的语境。|Many changes took place in the days of Queen Victoria.|许多变化发生在维多利亚女王时代。
\b(chief priest|chief priests)\b|chief priest / chief priests|宗教身份名词短语|祭司长|chief 表首要或高级；priest 是祭司。chief priests 指高级祭司群体，不等于现代普通牧师。|The chief priests served in the temple.|祭司长在圣殿服事。
\b(son of man)\b|son of man|名词短语|人子；人的儿子|福音书常是耶稣使用的称谓；在其他书卷也可指凡人或对人的称呼，必须按语境区别。|The Gospel uses the title Son of Man.|福音书使用“人子”这一称谓。
\b(man of God|men of God)\b|man of God|名词短语|神人；属神的人|这里不是简单的“男人”，而是对事奉神或代表神之人的称呼；具体身份按经文确定。|The story describes a man of God.|这个故事描述了一位神人。
\b(bring me word|bring him word|bring her word|bring us word|bring them word)\b|bring someone word|动词搭配|把消息告诉某人；向某人报信|word 在这里指消息，不是一个单词；现代日常可说 let someone know 或 report back。|Please let me know what you find.|请把你发现的情况告诉我。
\b(fall down|falls down|fell down|fallen down|falling down)\b|fall down|短语动词|跌倒；俯伏|字面可指摔倒；敬拜、行礼语境可指俯伏或下拜，不能在所有地方都译成摔跤。|He fell down on the slippery floor.|他在湿滑的地板上摔倒了。
\b(in no way)\b|in no way|固定副词短语|绝不；丝毫不；决不是|not at all 强调完全否定；in no way 更郑重，放在句首时常需要倒装。|This in no way changes our agreement.|这丝毫不会改变我们的协议。
\b(?:(?<=shall )|(?<=will )|(?<=to )|(?<=must )|(?<=can )|(?<=should ))shepherd\b|shepherd|动词 /ˈʃepərd/|牧养；带领、照管|shall shepherd 中 shepherd 是动词原形，不是牧羊人（名词）；可比喻引导、照顾一群人。|She shepherded the new team through the transition.|她带领新团队顺利度过过渡期。
\b(prince|princes)\b|prince / princes|名词 /prɪns/；复数 princes /ˈprɪnsɪz/|王子；诸侯、首领、统治者|在历史和圣经语境中，prince 可指掌权的首领，未必是国王的儿子；现代常指王子。|The princes ruled different regions.|这些首领分别治理不同地区。"""
# pattern | label | teaching cue | example | Chinese
GRAMMAR = r"""\b(?:shall|will)\s+(?:not\s+)?be\s+\w+(?:ed|en)\b|将来／情态被动|注意 shall/will + be + 过去分词；具体动词是否为被动需结合句意。|The report will be approved tomorrow.|报告明天将获得批准。
\b(?:was|were|is|are|am|been|be)\s+(?:not\s+)?(?:called|given|made|sent|written|done|taken|seen|heard|known|born|built|opened|closed|destroyed|blessed|saved|forgiven|chosen|appointed|filled|raised|killed|judged|delivered|fulfilled|revealed|found|washed|baptized)\b|被动形式|be + 过去分词通常表示被动，也可能表示结果状态。辨认谁接受这个动作。|The door was opened by the guard.|门被保安打开了。
\b(?:have|has|had)\s+(?:not\s+)?been\b|完成时结构|have/has/had + been 表完成时，可接形容词、名词或其他分词。|She has been busy all day.|她一整天都很忙。
\b(?:have|has|had)\s+(?:not\s+)?(?:done|seen|heard|known|given|taken|made|gone|come|said|spoken|written|eaten|drunk|chosen|lived|finished|worked|called|received|found|sent|sinned|believed|kept)\b|完成时|have/has + 过去分词为现在完成时；had + 过去分词为过去完成时，留意动作的时间关系。|I have finished my work.|我已经完成工作。
\b(?:was|were|is|are|am)\s+(?:not\s+)?[a-z]+ing\b|进行时线索|be + -ing 通常表示正在进行的动作，也可能是形容词用法；结合上下文确认。|They were waiting for the bus.|他们当时正在等公交车。
\b(?:shall|will|must|may|might|can|could|should|would)\s+not\b|情态否定|情态动词 + not 后接动词原形，表示否定、预期或禁止。|You must not touch the equipment.|你不得触碰设备。
\b(?:shall|will|must|may|might|can|could|should|would)\b|情态动词|留意情态动词之后的动词原形；shall 可表示规定或郑重的将来，may 可表示许可或可能。|You should check the instructions.|你应该检查说明。
\b(?:do|does|did)\s+not\b|助动词否定|do/does/did + not 后接动词原形；时态由助动词表示。|He did not see the message.|他没看到消息。
\b(?:don’t|don't|doesn’t|doesn't|didn’t|didn't)\b|缩写否定|don't/doesn't/didn't 分别是 do/does/did not 的缩写，后接动词原形。|She doesn't know the answer.|她不知道答案。
\bthere\s+(?:is|are|was|were|will be)\b|存在句|there + be 引出存在的人或事物，注意真正主语通常位于 be 后。|There were three people in the room.|房间里有三个人。
\b(?:if|unless)\b|条件线索|if 表如果，unless 通常表除非；读完条件部分再找结果。|Unless you hurry, you will be late.|除非你抓紧，否则会迟到。
\b(?:because|for this reason)\b|原因线索|because 引出原因；for this reason 表因此。区分原因与结果。|I stayed home because it was raining.|因为下雨，我待在家里。
\b(?:therefore|thus|hence|so that)\b|推论／结果线索|therefore/ thus 表因此；so that 常引出目的或结果。|It was late; therefore, we left.|天晚了，所以我们离开了。
\b(?:although|though|even though)\b|让步线索|although/though 表虽然，连接让步从句；英语主句通常不再加 but。|Although it rained, we went out.|虽然下雨，我们还是出去了。
\b(?:when|whenever|while|until|before|after)\b|时间线索|这些词可表示时间关系，也可能是介词或其他用法；找出前后动作发生的顺序。|Wait until the light turns green.|等到绿灯亮。
\b(?:who|whom|whose|which)\b|从句线索|who/whom/whose/which 可引导关系从句，也可用于提问；检查它是否修饰前面的名词。|The person who called you is here.|给你打电话的人在这里。
\bthat\b|that 用法线索|that 可能引导宾语从句、定语从句，也可作指示词；根据它后面的句子结构确定。|I know that she is ready.|我知道她准备好了。
\b(?:whoever|whatever|whichever)\b|复合关系词|whoever 可指任何人；whatever 指任何事物；整个结构可能作主语、宾语或让步状语。|Whoever arrives first can start.|谁先到谁就可以开始。
\b(?:both|either|neither)\b|并列搭配线索|both ... and; either ... or; neither ... nor 是常见配对，先确认原文是否成对出现。|Both the manager and the worker agreed.|经理和工人都同意。
\b(?:not only|as well as)\b|并列线索|not only ... but also 强调递进；as well as 表以及。|She speaks English as well as Spanish.|她会说英语和西班牙语。
\b(?:more|less|greater|better|worse|higher|lower)\s+than\b|比较级|比较级 + than 引出比较对象。注意比较双方是否一致。|This room is larger than that one.|这个房间比那个大。
\bas\s+[a-z]+\s+as\b|as ... as 线索|as + 形容词/副词原级 + as 用于同等程度比较；某些固定表达需另辨。|He is as tall as his brother.|他和哥哥一样高。
\b(?:in order to|so as to)\b|目的不定式|这些表达通常表示为了做某事，后接动词原形。|She left early in order to catch the train.|她提早离开以赶上火车。
\b(?:to be|to have|to make|to give|to take|to see|to go|to come|to hear|to know|to do|to keep|to speak|to serve|to bring|to teach|to save|to find|to follow|to obey|to worship)\b|不定式线索|to + 动词原形可作目的、宾语或补语；不能仅凭形式确定具体功能。|He came to help us.|他来帮助我们。
\b(?:having|being)\s+[a-z]+\b|分词结构线索|having + 过去分词可表示较早完成；being + 形容词或过去分词可说明状态或被动。|Having finished the task, she went home.|完成任务后，她回家了。
\b(?:let us|let him|let her|let them|let me|let’s|let's)\b|let 结构|let + 宾语 + 动词原形，常用于建议、许可或祈愿。|Let's take a break.|我们休息一下吧。
\b(?:do not|don't|don’t)\s+[a-z]+\b|否定祈使／陈述线索|如果位于句首且未另有主语，Do not + 动词原形常为否定祈使句；否则可能为陈述否定。|Don't forget your keys.|别忘了钥匙。
\b(?:according to|in front of|because of|in the midst of|in spite of|instead of)\b|复合介词|把这些固定搭配作为一个整体读，后通常接名词或动名词。|The event was canceled because of rain.|由于下雨，活动取消了。
\b(?:said to|said unto|spoke to|answered)\b|引语线索|先辨认说话者和听话者，再看冒号、引号内的直接引语；said 是 say 的过去式。|She said to him, “Thank you.”|她对他说：“谢谢。”
\b(?:and|but|or|nor)\b|并列连词|and 表并列或承接，but 表转折，or 表选择，nor 表否定并列；先找它连接的两个部分。|The work was hard, but we finished it.|工作很难，但我们完成了。
\b(?:of|from|to|with|in|on|at|by|for|through|over|under|among|between)\b|介词短语线索|介词往往与后面的名词短语构成整体；to 也可能是不定式标记，按后接内容区分。|She walked through the park.|她穿过公园。
\b(?:[a-z]+’s|[a-z]+'s)\b|所有格或缩写线索|名词 + 's 可表所属；代词或名词后的 's 也可能缩写 is/has，须由后续成分辨别。|This is my brother's book.|这是我哥哥的书。
\b(?:this|that|these|those)\b|指示词线索|this/that 常为单数，these/those 为复数；that 也可能连接从句。|These books are useful.|这些书很有用。
\b(?:he|she|they|it|we|you|I)\b|代词指代|代词往往指向前文的人或事物；先在相邻经节确认指代，不要孤立猜测。|She called her friend.|她给朋友打电话。
\b(?:one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand)\b|数字与数量|读清数量词和后接的名词；hundred/thousand 前有具体数字时通常不用复数。|Three hundred people came.|三百人来了。"""
