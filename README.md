# Bible English · 每日圣经英语

为中文母语者设计的圣经英语学习网站。第一章全部 80 节、9 个单元、91 个词汇精讲、18 道随堂测试。响应式布局，支持手机、iPad 和电脑。

- 英文经文可逐节或全段朗读；点词可发音、收藏。内置词汇有美式 IPA、词性、上下文解释、词义辨析和例句；其它词可发音并查询外部词典/AI。
- 简体中文对照为学习辅助自译，每节有语法讲解。
- 收藏、测试和完成进度储存在当前浏览器，可导出 JSON 并恢复到另一设备。
- 内置问答是关键词匹配，不冒充 AI；可选配置 Ollama 真实 AI，也可以把经文和问题带到 ChatGPT。
- 英文源为 [World English Bible Updated](https://ebible.org/engwebu/LUK01.htm)，[公版许可](https://ebible.org/bible/details.php?id=engwebu)。未复制 NIV 全章。

## Debian Docker 部署

先确认 Debian 已安装 Docker Engine 和 Docker Compose v2（命令为 docker compose）。在 Debian 终端执行：

```bash
git clone https://github.com/delanochen/bible-english.git
cd bible-english
cp .env.example .env
chmod 600 .env
docker compose up -d --build
docker compose ps
curl http://127.0.0.1:8088/health
```

默认绑定 Debian 主机的 loopback（不占用 80/443，不直接暴露公网）。如果 8088 已被占用，可调整 .env 中 BIBLE_PORT；容器端口始终为 8080。健康接口应返回 {"ok":true}。可通过 SSH 端口转发本地浏览器访问，例如 ssh -L 8088:127.0.0.1:8088 用户名@Debian地址。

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

学习记录保存在浏览器的 localStorage，与 Docker 的重建无关。但清理浏览器数据、换域名或换设备会影响记录，请用网站的备份功能定期导出。关闭 Tunnel 可使用 docker compose --profile tunnel down。没有 Cloudflare 端实测前，不能视为域名已成功上线。
