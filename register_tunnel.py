#!/usr/bin/env python3
"""Register a dedicated remote-managed Cloudflare Tunnel; never print the token."""
import getpass, json, os, sys, urllib.request, urllib.error, urllib.parse, tempfile
from pathlib import Path
DOMAIN="prasinospower.com"
HOST="bible."+DOMAIN
NAME="bible"
SERVICE="http://bible:8080"
BASE="https://api.cloudflare.com/client/v4"
TOKEN=""

def call(method,path,payload=None):
    req=urllib.request.Request(BASE+path,headers={"Authorization":"Bearer "+TOKEN,"Content-Type":"application/json"},method=method,data=json.dumps(payload).encode() if payload is not None else None)
    try:
        with urllib.request.urlopen(req,timeout=30) as resp: data=json.load(resp)
    except urllib.error.HTTPError as exc:
        try: err=json.load(exc); msg="; ".join(str(x.get("message","")) for x in err.get("errors",[]))
        except Exception: msg=""
        raise RuntimeError(f"Cloudflare HTTP {exc.code}: {msg}") from None
    if not data.get("success"): raise RuntimeError("Cloudflare error: "+"; ".join(str(x.get("message","")) for x in data.get("errors",[])))
    return data["result"]

def query(path,**params): return path+"?"+urllib.parse.urlencode(params)

def save_token(token):
    p=Path(__file__).resolve().parent/".env"
    old=p.read_text() if p.exists() else (p.parent/".env.example").read_text()
    lines=old.splitlines()
    existing=[line.split("=",1)[1].strip().strip('"\'') for line in lines if line.startswith("TUNNEL_TOKEN=")]
    if any(v and v!=token for v in existing):
        raise RuntimeError(".env 已包含不同的 TUNNEL_TOKEN，为避免替换现有通道，请先在本地核对并清空该字段。")
    lines=[line for line in lines if not line.startswith("TUNNEL_TOKEN=")]
    lines.append("TUNNEL_TOKEN="+token)
    fd,name=tempfile.mkstemp(prefix=".env-tunnel-",dir=p.parent,text=True)
    try:
        os.fchmod(fd,0o600)
        with os.fdopen(fd,"w") as f: f.write("\n".join(lines)+"\n")
        os.replace(name,p)
    finally:
        if os.path.exists(name): os.unlink(name)

def main():
    global TOKEN
    TOKEN=os.getenv("CLOUDFLARE_API_TOKEN") or getpass.getpass("Cloudflare API token（仅本地输入，不显示）: ")
    if not TOKEN: raise RuntimeError("缺少 API token")
    zones=call("GET",query("/zones",name=DOMAIN))
    if len(zones)!=1: raise RuntimeError("未找到唯一的 "+DOMAIN+" Zone，请检查令牌的 Zone Read 权限")
    zone=zones[0]; zid=zone["id"]; aid=zone["account"]["id"]
    if zone.get("status")!="active": raise RuntimeError("域名 Zone 并非 active，停止")
    root=f"/accounts/{aid}/cfd_tunnel"
    candidates=[]
    for name in (NAME,HOST):
        results=call("GET",query(root,name=name,is_deleted="false"))
        candidates.extend(t for t in results if t.get("name")==name and not t.get("deleted_at"))
    if len(candidates)>1: raise RuntimeError("发现多个可能的 Bible Tunnel，请在 Dashboard 人工确认")
    dns=call("GET",query(f"/zones/{zid}/dns_records",name=HOST))
    t=candidates[0] if candidates else None
    if dns and (not t or len(dns)!=1 or dns[0]["type"]!="CNAME" or dns[0]["content"].rstrip(".")!=t["id"]+".cfargotunnel.com" or not dns[0].get("proxied")):
        raise RuntimeError("子域名已有不同 DNS 记录，未修改；请先在 Dashboard 确认")
    if t:
        if t.get("config_src")!="cloudflare": raise RuntimeError("同名 Tunnel 不是远程管理模式，停止")
        print("找到已有 Bible Tunnel，不重复创建。")
    else:
        t=call("POST",root,{"name":NAME,"config_src":"cloudflare"});print("Bible Tunnel 已创建。")
    tid=t["id"]; path=f"{root}/{tid}"
    conf=call("GET",path+"/configurations")
    config=conf.get("config") or {}
    ingress=config.get("ingress") or []
    route=[r for r in ingress if r.get("hostname")==HOST]
    if route and (len(route)!=1 or route[0].get("service")!=SERVICE or route[0].get("path")):
        raise RuntimeError("已有不同的 Bible 路由，未覆盖；请在 Dashboard 确认")
    if not route:
        # Only maintain a dedicated tunnel; do not rewrite unrelated routes/defaults.
        if any(r.get("hostname") or r.get("service")!="http_status:404" or r.get("path") for r in ingress):
            raise RuntimeError("同名 Tunnel 有其他路由，未修改；请使用专用 Tunnel")
        catch=ingress[-1] if ingress else {"service":"http_status:404"}
        config["ingress"]=[{"hostname":HOST,"service":SERVICE},catch]
        call("PUT",path+"/configurations",{"config":config})
        print("已配置 "+HOST+" → "+SERVICE)
    if not dns:
        call("POST",f"/zones/{zid}/dns_records",{"type":"CNAME","name":HOST,"content":tid+".cfargotunnel.com","proxied":True,"ttl":1})
        print("已创建代理 CNAME。")
    token=call("GET",path+"/token")
    if not isinstance(token,str) or not token: raise RuntimeError("未取得运行 token")
    save_token(token)
    print("运行 token 已安全写入 .env（权限 600）。请执行 docker compose --profile tunnel up -d --build；再核对健康状态。")
if __name__=="__main__":
    try: main()
    except Exception as exc:
        print("注册未全部完成："+str(exc)+"\n已成功的 Cloudflare 步骤不会自动回滚。排查后可重试。",file=sys.stderr)
        sys.exit(1)
