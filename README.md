# Bible English · 每日圣经英语

为中文母语者设计的全本圣经英语学习网站，覆盖66卷、1,189章、31,098个 WEB Updated 英文经节记录。逐节专属深度精讲持续建设，实际进度见 `LESSON_PROGRESS.md`；规则辅助精读不等于专属深度精讲。响应式布局支持手机、iPad 和电脑。

- 中英对照、逐节或全章朗读、固定搭配与词形识别、收藏、生词及测验。
- 登录后个人进度、学习历史、测试成绩在 SQLite 持久化；访客数据保存在本机。
- PWA 缓存公开静态资源与最近30个章节，可离线阅读已经缓存的经文，不离线修改账号记录。
- 英文经文源：[World English Bible Updated](https://ebible.org/engwebu/)，[公版许可](https://ebible.org/bible/details.php?id=engwebu)。中文使用公版对照译本。

## Debian Docker 部署

先确认 Debian 已安装 Docker Engine 和 Docker Compose v2（命令为 docker compose）。在 Debian 终端执行：

```bash
git clone https://github.com/delanochen/bible-english.git
cd bible-english
cp .env.example .env
chmod 600 .env
python3 import_bible.py
python3 scripts/build_bible_dict.py
python3 build_study.py
python3 scripts/build_bible_dict.py --verify-only
docker compose up -d --build
docker compose ps
curl http://127.0.0.1:8088/health
```

默认绑定 Debian 主机的 loopback（不占用 80/443，不直接暴露公网）。如果 8088 已被占用，可调整 .env 中 BIBLE_PORT；容器端口始终为 8080。健康接口应返回 {"ok":true}。可通过 SSH 端口转发本地浏览器访问，例如 ssh -L 8088:127.0.0.1:8088 用户名@Debian地址。

## 全本离线词典与 AI 语境讲解（V1.13）

- 查词顺序：手写上下文精讲／已有规则和通用词库 → 本地英汉词典（含词形原形）→ 可选 AI 本节讲解。内置规则不会被 AI 覆盖。
- 构建使用 [ECDICT MIT 词典](https://github.com/skywind3000/ECDICT/tree/39cfb9672c0906b63569e0453c2e6abfb9ab182a) 的 CSV 和许可证，补充原创词条及公版和合本 USFM 专名标签；不使用授权范围不同的 lemma.en.txt。源版本和 SHA-256 固定在 `scripts/ecdict.lock.json`，下载与构建只使用 Python 标准库。若上游源更新导致校验失败，需审核后更新锁文件，不跳过校验。
- 生成 26 份首字母 JSON，浏览器按需解析，PWA 在线安装时预缓存全部词典（不缓存私有 API）。全本实测 12,586 个不同词形、13,276 条含原形的词条，约 4.0 MB 原始、0.84 MB gzip。每个词形都有词卡；其中 801 个仅提供经文专名上下文，874 个是待校对候选专名，8,265 个词形有直接音标。不能把这些数字理解为所有专名已人工审校或都有音标。
- 更新已有部署：保留已有 `site/library-data/`，运行 `python3 scripts/build_bible_dict.py`（默认缓存源于 `data/ecdict/`；可指定 `--source-dir`），然后 `python3 scripts/build_bible_dict.py --verify-only`、`python3 build_study.py`、`docker compose up -d --build bible`。Docker 构建和启动都会验证生成物完整性、实际全本词形覆盖及哈希。不要把上游大 CSV 或 SQLite 用户库提交 Git。
- `GET /api/word-explain?word=...&book=...&chapter=...&verse_ref=...` 只查 SQLite 全站共享缓存；`POST /api/word-explain` 只允许已登录账号请求实际经文中的单词。首次成功生成才消耗 1 次每日额度，缓存命中和失败不扣额度。请求使用原有 AI 配置、共享 3 并发限制和速率限制；模型只收到公开经文与词汇，不收到用户身份、历史或 API 密钥。回答严格校验 JSON，网页转义后显示。
- 普通词典和词形匹配不需要联网 AI。首次安装或此前未下载的内容需要联网，离线模式不能生成新语境讲解。

## Cloudflare Tunnel：bible.prasinospower.com

1. 登录 [Cloudflare Dashboard](https://dash.cloudflare.com/)，确认 prasinospower.com 已由 Cloudflare 管理，且 bible 子域没有冲突记录。
2. 打开 Networking > Tunnels（或 Zero Trust > Networks > Tunnels），创建 Cloudflared 远程管理隧道，命名 bible（也可命名 bible.prasinospower.com）。
3. 在 Tunnel 的 Overview 复制 token。**只粘贴进 Debian 的 .env，不要发到聊天或提交 GitHub。**
4. 在 Tunnel 的 Routes / Public hostnames 添加 Published application：子域 bible，域 prasinospower.com，Service URL 填 **http://bible:8080**（同一个 Compose 网络的服务名）。
5. 在 Debian 执行：

```bash
nano .env
# 将 TUNNEL_TOKEN= 后填上 token，保存退出
docker compose --profile tunnel up -d --build
docker compose --profile tunnel ps
docker compose logs --tail=50 tunnel
```

Cloudflare Dashboard 确认 tunnel Healthy，浏览器访问 https://bible.prasinospower.com。注意：Cloudflare Tunnel 只负责转发，不等于访问授权。若仅供家人或教会小组使用，先创建 Cloudflare Access 自托管应用，仅允许指定邮箱。若启用 AI，强烈建议配置 Access，避免未知用户消耗模型资源。Token 泄漏应在 Cloudflare 立即轮换。

[Cloudflare 官方配置说明](https://developers.cloudflare.com/tunnel/get-started/) · [Tunnel token](https://developers.cloudflare.com/tunnel/reference/tunnel-tokens/)

## 可选：本地 Ollama AI

默认禁用，内置讲解可独立使用。确认 Ollama API 能从 bible 容器访问；若你的 Ollama 在另一个 Docker 网络，建议通过共享内部 Docker 网络访问或通过受防火墙保护的主机端口访问，不要将 11434 开放到公网。

编辑 .env：
```dotenv
OLLAMA_BASE_URL=http://host.docker.internal:11434
OLLAMA_MODEL=qwen3.5:9b
```

务必使用 ollama list 确认精确模型名称。若 Ollama 仅绑定 127.0.0.1，则容器无法直接访问；按你的实际 Docker 网络设置地址。配置完成后 docker compose --profile tunnel up -d --force-recreate bible。问答会显示实际模型名称。AI 输出需独立核实，不能替代经文原文。服务器限制一次同时处理一个模型请求和问题长度，仍建议使用 Cloudflare Access。

## 更新

```bash
cd bible-english
git pull
docker compose --profile tunnel up -d --build
```

登录账号的学习记录在 SQLite 数据卷中，访客记录在浏览器 localStorage。升级前请使用在线备份并核验数据库；不要删除数据卷。关闭 Tunnel 可使用 docker compose --profile tunnel down。没有 Cloudflare 端实测前，不能视为域名已成功上线。

## V1.1：个人账号、数据库与跨设备同步

本版新增 SQLite 持久化数据卷 `bible-english_bible_data`（实际卷名由 Compose 项目名决定，以 docker volume ls 为准）、独立个人账号、注册邀请码、登录会话、浏览到的经文位置、查词和复习活动、测试记录、内置/本地 AI 问答历史、估算学习时长、全量 JSON 导出与历史清除/账号删除。已登录用户的学习状态通过字段增量同步保存在数据库。未登录时仍保留 V1.0 的浏览器记录，登录可选择合并。经文及词库继续以公版静态文件提供，不把个人数据加入 Git。

升级流程（先备份 V1.0 浏览器记录）：

```bash
cd bible-english
git pull
# 编辑已有 .env，不要覆盖原有 TUNNEL_TOKEN
nano .env
# 新增 BIBLE_SIGNUP_CODE=你自己设定的强随机邀请码
# 可用 openssl rand -hex 24 生成，仅在本地保存
docker compose --profile tunnel up -d --build
```

打开网站 → 我的学习 → 注册，输入账号、密码及邀请码。注册所需邀请码仅管理员保管；注册完成后可将 BIBLE_SIGNUP_CODE 留空并重建 bible 容器，从而关闭新增注册，不影响既有登录。手机/iPad/电脑使用同一个账号即可同步。服务器端数据不要复制到公共 GitHub。登录后记录的是站内学习活动而不是系统/浏览器其他网页。有效学习时长按可见页面近期操作每30秒抽样估算，非精确计时。离线静态课程可阅读；登录状态的待提交更新只在当前页面保留，必须联网同步成功后再关闭。本地 AI 接口现在要求登录。

### SQLite 备份

在项目目录执行（SQLite 在线备份，不需要停止服务）：

```bash
docker compose exec -T bible python -c 'import sqlite3; s=sqlite3.connect("/app/data/bible.sqlite3"); t=sqlite3.connect("/app/data/backup.sqlite3"); s.backup(t); t.close(); s.close()'
docker compose cp bible:/app/data/backup.sqlite3 ./bible-backup.sqlite3
chmod 600 bible-backup.sqlite3
docker compose exec -T bible rm /app/data/backup.sqlite3
```

不要执行 `docker compose down -v`（会删除数据库卷）；正常 `up -d --build` 不会删除卷。定期离线保存备份。

### 自动注册 Cloudflare Tunnel（可选；代替手动步骤）

在 Cloudflare Dashboard 的 API Tokens 创建短期、限定资源的 token：
- Account → Cloudflare Tunnel → Edit（仅包含 prasinospower.com 所属账号）
- Zone → Zone → Read（仅 prasinospower.com）
- Zone → DNS → Edit（仅 prasinospower.com）

随后在 Debian 的项目目录运行：

```bash
python3 register_tunnel.py
docker compose --profile tunnel up -d --build
docker compose --profile tunnel ps
```

脚本会提示安全输入 API token（不会显示或提交到 GitHub），查找/创建专用 bible Tunnel，设置 bible.prasinospower.com 对应的服务及 CNAME，并把运行 token 写进本地 .env。它拒绝覆盖冲突的 DNS 记录或不同的现有路由；如果部分操作成功，可修正报错后重试。成功后可撤销短期 API token（隧道运行 token 独立）。不要将 API token 或 tunnel token 发给别人。实际 Cloudflare 注册需要你的授权，脚本本身不表示注册已完成。

## V1.2 用户管理

现有 SQLite 数据库自动迁移，不删除账号、学习记录或会话。迁移不会自动授予首个注册用户管理员权限；仅由部署者核验账号后明确授权。已授权的管理员登录后从「我的学习 → 用户管理后台」进入，或访问 `/admin.html`。

- 超级管理员：创建小组、生成/停用邀请码、审核或停用用户、分配小组与角色、重置密码、设置全站公告及每日 AI 额度。
- 小组管理员：仅管理所属小组的普通成员与邀请码。普通账号不能访问管理接口。
- 邀请码只显示一次，数据库存储摘要；使用次数、到期与审核均由服务器检查。旧环境变量中的通用邀请码首次迁移后仍有效，可在后台停用，不会因重启恢复。
- 重置密码会撤销现有会话；临时密码首次登录后必须修改。管理员只查看学习时长等汇总信息，不查看个人收藏、问答内容或查词明细。
- AI 额度以 UTC 日期计数，发起模型请求即计入，模型未配置时仍显示预设课程讲解。

升级前使用 SQLite online backup API 备份数据库；切勿执行 `docker compose down -v`。数据库备份应放在非公开目录且限制文件权限；恢复须停机并恢复数据库（包括清理旧 WAL/SHM），不提供网页一键恢复。

## V1.3 整本圣经

运行 `python3 import_bible.py`（需要访问 eBible.org），再执行 Docker build。导入器将英文 WEB Updated 与简体中文新标点和合本的官方公版 VPL 数据生成 66 卷、1189 章的独立 JSON 文件；生成数据不提交 Git，源压缩包保存在 data/bible-source（也可使用 --source 指定本地缓存）。英文原文不改写，中文合并节与版本分节差异保持原编号；页内标注译本与授权。版本来源：https://ebible.org/bible/details.php?id=engwebu 和 https://ebible.org/bible/details.php?id=cmn-cu89s 。

`/bible.html` 提供书卷/章节导航、点击发音、整章朗读、共享生词本、自动填空练习、章节完成标记与账号同步；原路加 1 精讲不改变。新章节只提供词库中已有词汇的基础释义，不冒充逐节语法精讲。真实 AI 接通 Ollama 后可以按当前章/节提问；未接通时明确提示不可用。通过 `index.json` 可检查来源文件 SHA256。

## V1.4 路加福音全卷精讲

路加福音第 2–24 章各新增 3 条预设精讲（共 69 条），与 WEB Updated 具体节号及原词组对应。包含音标、词性、上下文含义、近义词或用法辨析、语法拆解、双语日常例句、朗读、收藏和每章三道释义测试；保留第 1 章原精讲及其他书卷阅读功能。所有新增讲解为预设教学内容，不依赖 AI。AI 接口维持预留状态。

## V1.5 第一批逐节精讲

路加福音第2章52节与第3章38节，每节均有专属词汇卡、上下文含义、用法辨析、语法与例句；家谱段落重复句式逐节对应并共用语法知识点。相较V1.4新增84条，累计第2–24章153个知识点。每章精讲目录按实际覆盖节数显示，可折叠；测试每轮最多10题，每题最多4个不同选项，重复家谱词组不重复出题。第1章继续使用原有精讲页面，其他章仍为重点精讲。AI接口未启用。

## V1.6 全本圣经离线规则精读

先运行 `python3 import_bible.py`（或使用已有经文），构建并校验离线词典 `python3 scripts/build_bible_dict.py`，再运行 `python3 build_study.py`，然后重建 Docker。生成器在英语经文 JSON 中加入独立 `study` 字段，不改动英文或中文经文，保存每节的标点分组、原创词汇/搭配匹配、语法观察和原文填空。原始规则在 `study_rules.py`，生成器优先匹配原有规则及固定搭配，使用已生成的 ECDICT 离线词典从实际经文补足有效实词（按全本词原形频次排序、避开基础词及专名），不调用 AI。每节最多推荐 4 个实词槽位并增补最多 2 个短语槽位，不强行补满。生成的基础词列表供正文高亮和精读统一使用；所有正文单词仍可手动查询。统计写入 index.json，词汇规则和实际词形映射写入 study-rules.json。页面明确标为规则辅助精读，不代替人工上下文审校；未命中规则时仍可自动推荐有基础词典释义的实词；词典常见义不等于本节专属语境释义。原有路加人工精讲仍优先显示；没有声称全本逐节完成深度人工解释。

## V1.7 逐节精讲与声音设置

路加福音第4章新增41条原创预设精讲，覆盖全部44节；第2–4章逐节覆盖，第2–24章累计194条。词汇辨析、语法和双语例句均为具体经节编写，区别于规则辅助精读。朗读支持优选设备英文声音、试听、更换声音、统一语速和分句朗读，设置保存在当前浏览器；声音质量取决于设备实际安装的语音，不承诺真人或云端神经语音。AI 问答未启用。

## V1.8 动词词形还原与基础词过滤

离线原创词形库约400个动词原形，包含规则及不规则变形、中文常见义、原形发音按钮、词形与多义歧义提示。对马太1:18 的 engaged to 等特定搭配提供实际语境说明；未知词不凭后缀猜测。两种读经页面自动隐藏独立基础功能词（and、of、the 等）的点击入口，保留重点词组与深度精讲，规则辅助语法也过滤仅命中基础词的泛提示。词形库不是逐节深度精讲，不计入内容建设进度。

## V1.9 统一整本圣经入口与阅读续接

首页与 /bible.html 使用统一阅读器，主菜单不再单列某书卷；登录成功或从首页进入时，根据账号独立的 library 进度恢复最近书卷、章、节并滚动定位。阅读过程中滚动到新的经节会自动保存书签；显式经文链接 `/#MAT/5/19` 优先用于指定经节。无全书阅读记录时，仅在已有原课程学习记录的情况下续接原路加第一章，否则从目录首卷开始。游客只读本机记录，不覆盖账号记录；账号请求失败不写入访客位置。原路加第一章80条语法和原测试随对应章节展示，原完成标记、收藏、答案和历史数据均保留。个人中心、生词本迁至 /learning.html，旧 /#profile、/#words 链接继续兼容。规则精读与逐节预设精讲的完成度继续独立统计。

### V1.9.1 统一章节分段目录

选定章后，左侧收起书卷/章选择器，展示当前章的可点击分段目录并高亮正在读的段落。保留路加第一章原9个主题，用同一结构提供已有主题大纲，尚未编写专题标题的章按每10条英文经节分组（明确标为分段阅读）。移动端提供目录按钮，所有段落均链接到真实节号并保存当前阅读位置。

## V1.10 词组优先精讲与现代英语

- 新增 `site/context-lessons.js`，支持任意书卷同一经节的多个专属讲解卡。马太福音第一章25节共40卡，包括15条明确复用的家谱句型、重要词组专属讲解；总结构化覆盖219个不同经节、234卡（不含原路加第一章旧课程）。
- 全书新增18条原创可复用搭配规则（`site/phrase-focus.js`），对真经文词形整组标记。专属讲解优先，通用匹配明确标明不是经节专属审校。基本词义和规则分组收起在辅助精读内，不把 make、put 等从已识别的固定搭配中拆出重复讲解。
- 新课程按实际经文语境说明字面义、译法、现代英语是否常用及表达替代、近义义辨析、实际句法、原创双语例句；保留旧课程、发音、词形、词组收藏和测试。词组数量与独立经节数量分别计算，无实时AI请求。

## V1.11 路加福音第5章逐节词组精讲

- 全章39节、52张经节专属精讲卡，升级原有3卡并补齐36节；累计255个独立经节、283卡，剩余30,843节（不含旧路加第1章未重审课程）。
- 涵盖原文词组、IPA、词性及实际词形、字面与上下文义、现代用法、辨析、真正的语法结构与原创生活例句；特别注明5:25的WEB原文 laying 与标准现代英语 lying 的区别。
- 维护左侧5个真实主题分段、现有词义与原文练习。测试校验每节覆盖、卡片字段、词组原文（经文JSON已生成时）、渲染和题库；AI仍未启用，不改变语音或数据库。


## V1.12 第一批：性能、安全、测验与运维

- 公开文本资源使用 ETag、no-cache 与按需 gzip（Vary: Accept-Encoding）；私人 API 保持 no-store。
- PWA 经文目录、规则资料与最近30章采用缓存优先并后台更新，API 不进入缓存。
- 登录限流优先用户名及受信任代理所提供的真实客户端 IP。部署时在 `.env` 配置 `BIBLE_TRUSTED_PROXY_CIDRS` 为 cloudflared 的精确容器地址（IPv4 /32、IPv6 /128）或专用隔离代理网段。可用 `docker inspect` 确认 tunnel 的地址；代理重新创建后需重新核对，禁止信任整个任意私网。
- 学习活动记录新增书卷、章、节；旧数据保留，明确的旧路加第一章节号继续兼容。所有章节的已完成测试成绩写入 `quiz_attempts`，使用独立编号防止重试重复；成绩是学习用途的客户端自报结果。
- 规则填空排除独立功能词，优先核心实词或具备可选项的真实词组，随机抽题与洗牌；`python3 build_study.py` 重新生成规则资料，不改经文。
- GitHub Actions 在 push / PR 运行 Python 标准库与 Node 测试。生成经文未纳入仓库；部署时需完整导入并验证经文匹配。

### 定时在线备份（仅 Bible 数据卷）

```bash
python3 scripts/backup_sqlite.py --docker-volume bible-english_bible_data --output /opt/bible-english-backups --keep-days 30
```

使用 SQLite backup API、复制后完整性校验、原子写入和 0600 权限；只清理自动备份命名范围内超过保留期的文件。手动发布前备份用 `--prefix bible-before-release`，不会被自动清理。建议由 Debian systemd timer 每天运行；不要复制运行中 SQLite 文件替代在线备份。恢复前先停 Bible 服务、备份当前库、核验目标库并根据数据卷所有权恢复，严禁删除其他服务的数据。

Cloudflared 固定为已核验的 2026.10.7 镜像及摘要；单独更新 Bible 服务使用 `docker compose up -d --build --no-deps bible`，不重建 tunnel 或 Invoice。

### V1.12 统一精读、开放式练习与 AI 英语老师

每节仅有一个精读入口，优先展示有针对性的讲解，规则辅助收起在下方。可选现代英语、语法、辨析、例句字段仅在有真实内容时显示。开放式练习先自主作答，再展示参考答案或由 AI 老师点评，不要求逐字一致。

可选 DeepSeek 云端聊天接口，配置 `BIBLE_DEEPSEEK_BASE_URL`、`BIBLE_DEEPSEEK_MODEL`、`BIBLE_DEEPSEEK_API_KEY`（仅服务器 .env，不得提交 Git）。沿用现有登录、角色与每日 AI 额度，默认10次/日，支持3个并发。经文问答、情景对话及开放式测验可在当前页面多轮继续；最多传送近期8条对话消息及实际经文，不发送账号资料、发票数据或密钥内容（密钥只用于服务端 Authorization 请求头）。离线仍可学习和自评，不调用模型。AI 点评并非考试认证结果，需结合原文核实。

当前 Debian 部署已启用 `bible-english-backup.timer`，每天美国中部时间03:30运行，保留30天自动备份；发布前备份单独保留。首次自动备份已核验通过。V1.12 公网 API 和静态文件已核对，DeepSeek 真实两轮对话测试通过；GitHub CI 通过。


### V1.12.1 移动端学习助手

精读、随堂测试和 AI 对话独立切换；自主练习、原文测试、精讲测试、词组填空和 AI 测验通过一个选择器进入，不再上下堆叠。测试与 AI 会话各自保留当前页面中的进度。手机面板内只有当前内容区滚动，关闭按钮、测验选择器与 AI 输入框保持可见；AI 不重复显示服务商、模型与模式说明，保留简短隐私提醒和额度。AI 测验每轮只要求完成一个任务，避免长篇题干。
