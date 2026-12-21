"""Bible English service: public lessons, private accounts and optional Ollama."""
import json, os, re, threading, urllib.request, urllib.error, sqlite3, hmac, gzip, hashlib, io, ipaddress
from functools import lru_cache
import accounts, management, reader, tutor, word_explain
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

SITE = Path(__file__).parent / "site"
VERSES = json.loads((SITE / "verses.js").read_text().split("=", 1)[1].strip().rstrip(";"))
AI=tutor.AI
MODEL=tutor.MODEL
LOCK=threading.BoundedSemaphore(3)

def trusted_networks(value):
    nets=[]
    for item in value.split(","):
        try:nets.append(ipaddress.ip_network(item.strip(),strict=False))
        except ValueError:continue
    return tuple(nets)

PROXY_NETS=trusted_networks(os.getenv("BIBLE_TRUSTED_PROXY_CIDRS",""))

def login_peer(peer,forwarded,networks=PROXY_NETS):
    try:addr=ipaddress.ip_address(peer)
    except ValueError:return peer
    if any(addr.version==n.version and addr in n for n in networks):
        try:return str(ipaddress.ip_address(forwarded.strip()))
        except (ValueError,AttributeError):return None
    return str(addr)

TEXT_SUFFIXES={".html",".js",".css",".json",".webmanifest",".svg",".txt"}

def gzip_allowed(header):
    enc={}
    for part in header.split(","):
        name,*params=part.strip().lower().split(";")
        q=1.0
        for param in params:
            if param.strip().startswith("q="):
                try:q=float(param.strip()[2:])
                except ValueError:q=0.0
        enc[name.strip()]=q
    return enc.get("gzip",enc.get("*",0))>0

@lru_cache(maxsize=64)
def static_bytes(path,mtime,size,compress):
    raw=Path(path).read_bytes()
    data=gzip.compress(raw,mtime=0) if compress else raw
    return data,'"'+hashlib.sha256(data).hexdigest()+'"'


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE), **kwargs)

    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("X-Frame-Options", "DENY")
        path=urlsplit(self.path).path
        self.send_header("Cache-Control", "no-store" if path.startswith("/api/") or path=="/health" else "no-cache")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        super().end_headers()

    def send_head(self):
        # Only public files below SITE can be served. API responses never use this path.
        path=Path(self.translate_path(self.path)).resolve()
        if not path.is_relative_to(SITE.resolve()):
            self.send_error(404);return None
        if path.is_dir():
            if not urlsplit(self.path).path.endswith("/"):
                return super().send_head()
            path=(path/"index.html").resolve()
            if not path.is_relative_to(SITE.resolve()):
                self.send_error(404);return None
        if not path.is_file():
            self.send_error(404);return None
        if path.suffix.lower() not in TEXT_SUFFIXES:
            return super().send_head()
        try:
            st=path.stat()
            compress=st.st_size>=256 and gzip_allowed(self.headers.get("Accept-Encoding",""))
            data,etag=static_bytes(str(path),st.st_mtime_ns,st.st_size,compress)
        except OSError:
            self.send_error(404);return None
        supplied=[x.strip().removeprefix("W/") for x in self.headers.get("If-None-Match","").split(",")]
        unchanged=etag in supplied or "*" in supplied
        self.send_response(304 if unchanged else 200)
        self.send_header("ETag",etag)
        self.send_header("Vary","Accept-Encoding")
        if compress:self.send_header("Content-Encoding","gzip")
        if not unchanged:
            self.send_header("Content-Type",self.guess_type(str(path)))
            self.send_header("Content-Length",str(len(data)))
            self.send_header("Last-Modified",self.date_time_string(st.st_mtime))
        self.end_headers()
        return None if unchanged else io.BytesIO(data)

    def do_HEAD(self):
        if urlsplit(self.path).path.startswith("/api/"):
            self.send_response(405);self.send_header("Allow","GET, POST");self.end_headers();return
        super().do_HEAD()

    def send_json(self, value, status=200, cookie=None):
        raw = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        if cookie is not None: self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(raw)

    def session_cookie(self, token="", age=0):
        secure = os.getenv("BIBLE_COOKIE_SECURE","auto") == "true" or (
            os.getenv("BIBLE_COOKIE_SECURE","auto") == "auto" and self.headers.get("X-Forwarded-Proto","").lower()=="https")
        return f"bible_session={token}; Path=/; Max-Age={age}; HttpOnly; SameSite=Strict" + ("; Secure" if secure else "")

    def do_GET(self):
        path=urlsplit(self.path).path
        if path=="/api/config":
            with accounts.db() as c:
                u=accounts.user(c,self.headers)
                self.send_json({"ai":AI,"provider":tutor.PROVIDER,"model":MODEL if AI else None,"quota":management.ai_quota(c,u) if u and not u["must_change"] else None,"signup":management.signup(c),"version":"1.13.3"})
        elif path=="/health":
            with accounts.db() as c: c.execute("SELECT 1")
            self.send_json({"ok":True})
        elif path=="/api/word-explain":
            with accounts.db() as c:
                u=accounts.user(c,self.headers)
            if not u:return self.send_json({"error":"请先登录"},401)
            if u["must_change"]:return self.send_json({"error":"请先修改临时密码"},403)
            if not accounts.allowed_attempt("word-cache:"+str(u["id"]),300):
                return self.send_json({"error":"查词过于频繁，请稍后重试"},429)
            try:
                query=urlsplit(self.path).query
                if len(query)>1024:raise ValueError()
                q=parse_qs(query,strict_parsing=True,max_num_fields=4)
                if set(q)!={"word","book","chapter","verse_ref"} or any(len(v)!=1 for v in q.values()):raise ValueError()
                payload={k:v[0] for k,v in q.items()}
                payload["chapter"]=int(payload["chapter"])
            except ValueError:
                return self.send_json({"error":"查词参数无效"},400)
            return self.word_explanation(payload,u,False)
        elif path in ("/api/me","/api/progress","/api/history","/api/admin","/api/library"):
            with accounts.db() as c:
                u=accounts.user(c,self.headers)
                if path=="/api/me":
                    return self.send_json({"user":u,"signup":management.signup(c),"announcement":management.setting(c,"announcement"),"state":accounts.state(c,u["id"]) if u and not u["must_change"] else None})
                if not u: return self.send_json({"error":"请先登录"},401)
                if u["must_change"]: return self.send_json({"error":"请先修改临时密码"},403)
                if path=="/api/library": return self.send_json(reader.state(c,u["id"]))
                if path=="/api/admin":
                    if not management.admin(u): return self.send_json({"error":"无管理权限"},403)
                    return self.send_json(management.dashboard(c,u))
                self.send_json(accounts.state(c,u["id"]) if path=="/api/progress" else accounts.history(c,u["id"]))
        elif path.startswith("/api/"):
            self.send_json({"error":"Not found"},404)
        else: super().do_GET()

    def word_explanation(self,payload,u,generate):
        try:
            ctx=word_explain.context(payload)
            result=word_explain.explain(ctx,u,LOCK) if generate else word_explain.lookup(ctx)
            return self.send_json(result)
        except word_explain.APIError as e:
            return self.send_json({"error":str(e)},e.status)
        except ValueError:
            return self.send_json({"error":"单词或经文位置无效"},400)
        except (OSError,sqlite3.Error,KeyError):
            return self.send_json({"error":"语境讲解暂不可用，仍可查看离线词典"},503)

    def list_directory(self, path):
        self.send_error(404)

    def do_POST(self):
        path=urlsplit(self.path).path
        if not path.startswith("/api/"): return self.send_json({"error":"接口不存在"},404)
        if self.headers.get("Content-Type","").split(";")[0].strip()!="application/json":
            return self.send_json({"error":"请求格式错误"},415)
        origin=self.headers.get("Origin")
        if self.headers.get("Sec-Fetch-Site")=="cross-site" or (origin and urlsplit(origin).netloc.lower()!=self.headers.get("Host","").lower()):
            return self.send_json({"error":"拒绝跨站请求"},403)
        try:
            size=int(self.headers.get("Content-Length","0"))
            if not 0<size<=262144: return self.send_json({"error":"请求大小不合法"},413)
            payload=json.loads(self.rfile.read(size))
            if not isinstance(payload,dict): raise ValueError()
        except (ValueError,TypeError): return self.send_json({"error":"请求格式错误"},400)
        if path in ("/api/login","/api/register"):
            key=str(payload.get("username","")).strip().casefold()[:64]
            # The forwarded IP is trusted only from explicitly configured proxy addresses.
            peer=login_peer(self.client_address[0],self.headers.get("CF-Connecting-IP"))
            if not accounts.allowed_attempt("user:"+key) or (peer is not None and not accounts.allowed_attempt("peer:"+peer,120)):
                return self.send_json({"error":"尝试次数过多，请5分钟后重试"},429)
            try:
                with accounts.db() as c:
                    u,token=accounts.auth(c,payload.get("username"),payload.get("password"),payload.get("code"),path=="/api/register")
                    s=accounts.state(c,u["id"]) if token and not u["must_change"] else None
                if not token: return self.send_json({"pending":True,"message":"注册申请已提交，请等待管理员审核。"},202)
                return self.send_json({"user":u,"state":s},cookie=self.session_cookie(token,accounts.SESSION_AGE))
            except ValueError as e: return self.send_json({"error":str(e)},400)
        with accounts.db() as c:
            u=accounts.user(c,self.headers)
        if not u: return self.send_json({"error":"请先登录"},401)
        uid=u["id"]
        if path=="/api/logout":
            with accounts.db() as c:
                c.execute("DELETE FROM sessions WHERE token=?",(accounts.digest(accounts.token_from(self.headers)),))
            return self.send_json({"ok":True},cookie=self.session_cookie())
        if path=="/api/change-password":
            old,new=payload.get("old"),payload.get("new")
            if not isinstance(old,str) or not isinstance(new,str) or not 8<=len(new)<=128 or len(old)>128 or old==new:
                return self.send_json({"error":"新密码需8–128位，且不同于旧密码"},400)
            if not accounts.allowed_attempt("password:"+str(uid)): return self.send_json({"error":"尝试过多，请稍后重试"},429)
            with accounts.db() as c:
                c.execute("BEGIN IMMEDIATE")
                fresh=accounts.user(c,self.headers)
                if not fresh: return self.send_json({"error":"请重新登录"},401)
                row=c.execute("SELECT salt,password FROM users WHERE id=?",(uid,)).fetchone()
                if not hmac.compare_digest(accounts.hashpw(old,row["salt"]),row["password"]): return self.send_json({"error":"当前密码错误"},400)
                import secrets
                salt=secrets.token_hex(16)
                c.execute("UPDATE users SET salt=?,password=?,must_change=0 WHERE id=?",(salt,accounts.hashpw(new,salt),uid))
                c.execute("DELETE FROM sessions WHERE user_id=? AND token!=?",(uid,accounts.digest(accounts.token_from(self.headers))))
            return self.send_json({"ok":True})
        if u["must_change"]: return self.send_json({"error":"请先修改临时密码"},403)
        if path=="/api/word-explain":return self.word_explanation(payload,u,True)
        if path=="/api/library":
            try:
                with accounts.db() as c: result=reader.update(c,uid,payload)
                return self.send_json(result)
            except ValueError as e: return self.send_json({"error":str(e)},400)
        if path=="/api/admin":
            if not management.admin(u): return self.send_json({"error":"无管理权限"},403)
            try:
                with accounts.db() as c:
                    result=management.action(c,u,payload)
                return self.send_json(result)
            except PermissionError as e: return self.send_json({"error":str(e)},403)
            except (ValueError,TypeError,sqlite3.IntegrityError) as e: return self.send_json({"error":str(e)},400)
        if path in ("/api/progress","/api/event","/api/quiz-result","/api/clear-history","/api/delete-account","/api/export"):
            try:
                with accounts.db() as c:
                    if path=="/api/progress": result=accounts.patch(c,uid,payload)
                    elif path=="/api/event": accounts.event(c,uid,payload); result={"ok":True}
                    elif path=="/api/quiz-result": result=accounts.quiz_result(c,uid,payload)
                    elif path=="/api/clear-history": c.execute("DELETE FROM events WHERE user_id=?",(uid,)); c.execute("DELETE FROM quiz_attempts WHERE user_id=?",(uid,)); result={"ok":True}
                    elif path=="/api/delete-account":
                        if u["role"]=="owner": raise ValueError("超级管理员账号不可自助删除")
                        row=c.execute("SELECT salt,password FROM users WHERE id=?",(uid,)).fetchone()
                        pw=payload.get("password")
                        if not isinstance(pw,str) or len(pw)>128 or not hmac.compare_digest(accounts.hashpw(pw,row["salt"]),row["password"]): raise ValueError("密码错误")
                        c.execute("DELETE FROM users WHERE id=?",(uid,)); result={"ok":True}
                    else:
                        rows=c.execute("SELECT kind,verse,item,details,seconds,created_at,book,chapter,verse_ref FROM events WHERE user_id=? ORDER BY id",(uid,)).fetchall()
                        result={"version":2,"username":u["username"],"state":accounts.state(c,uid),"history":[dict(r) for r in rows],"library":reader.state(c,uid),"quizResults":accounts.quiz_history(c,uid,False)}
                return self.send_json(result,cookie=self.session_cookie() if path=="/api/delete-account" else None)
            except ValueError as e: return self.send_json({"error":str(e)},400)
        if path!="/api/ask": return self.send_json({"error":"接口不存在"},404)
        if not AI: return self.send_json({"error":"AI 老师尚未配置"},503)
        question,verse=payload.get("question"),payload.get("verse")
        if not isinstance(question,str) or not question.strip() or len(question)>1500 or type(verse) is not int or not 1<=verse<=176:
            return self.send_json({"error":"缺少有效问题或经文节号"},400)
        mode=payload.get("mode","explain")
        try:
            if not isinstance(mode,str) or mode not in tutor.MODES: raise ValueError("无效学习模式")
            history=tutor.history_from(payload.get("history"))
        except ValueError as e: return self.send_json({"error":str(e)},400)
        book,chapter=payload.get("book"),payload.get("chapter")
        if book is not None:
            if not reader.valid(book,chapter): return self.send_json({"error":"经文位置无效"},400)
            try:data=json.loads((reader.ROOT/book/f"{chapter}.json").read_text())
            except (OSError,ValueError):return self.send_json({"error":"经文文件不可用"},404)
            text=next((v["text"] for v in data["en"] if v["n"].split("-")[0]==str(verse)),None)
            if not text: return self.send_json({"error":"该节无英文经文"},400)
            ref=f"{book} {chapter}:{verse}"
            event_verse=None
        else:
            if verse>80:return self.send_json({"error":"经文位置无效"},400)
            text=VERSES[verse-1]["en"]
            ref=f"Luke 1:{verse}"
            event_verse=verse
        if not LOCK.acquire(blocking=False):
            return self.send_json({"error": "AI 老师当前请求较多，请稍后重试"}, 429)
        try:
            with accounts.db() as c:
                if not management.reserve_ai(c,u): return self.send_json({"error":"今日 AI 问答额度已用完"},429)
            answer=tutor.ask(ref,text,question.strip(),mode,history)
            with accounts.db() as c:
                accounts.event(c,uid,{"kind":"ask","verse":event_verse,"item":question,"details":(ref+" · "+mode+"\n"+answer)[:16000],**({"book":book,"chapter":chapter,"verse_ref":str(verse)} if book is not None else {})})
                quota=management.ai_quota(c,u)
            self.send_json({"model":MODEL,"provider":tutor.PROVIDER,"answer":answer,"quota":quota,"ref":ref})
        except (OSError,ValueError,KeyError,TypeError,IndexError,RuntimeError,urllib.error.URLError):
            # Do not expose provider response bodies, API keys or private network details.
            self.send_json({"error":"AI 老师暂时无法回答，请稍后重试；如持续失败，请联系管理员"},502)
        finally:
            LOCK.release()

if __name__ == "__main__":
    if os.getenv("BIBLE_REQUIRE_DICTIONARY") == "1":
        import bible_dictionary
        try:
            bible_dictionary.verify(reader.ROOT, full=True)
        except (OSError, ValueError, KeyError) as e:
            raise SystemExit("Missing or invalid Bible dictionary; run python3 scripts/build_bible_dict.py: "+str(e))
    accounts.init()
    with accounts.db() as c: reader.init(c)
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
