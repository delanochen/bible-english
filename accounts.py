"""SQLite account/session and learning history storage. No external dependencies."""
import os, json, sqlite3, secrets, hashlib, hmac, time, re, threading
from pathlib import Path
from contextlib import contextmanager
from http.cookies import SimpleCookie

DB = Path(os.getenv('BIBLE_DB_PATH','data/bible.sqlite3'))
SIGNUP = os.getenv('BIBLE_SIGNUP_CODE','')
DEFAULT = {'unit':0,'verse':1,'done':[],'saved':[],'reviews':{},'answers':{},'showCN':True,'speed':.85,'fontSize':24,'theme':'system'}
SESSION_AGE = 30*86400
LOCK=threading.Lock()
ATTEMPTS={}

def now(): return int(time.time())
def digest(t): return hashlib.sha256(t.encode()).hexdigest()
@contextmanager
def db():
    con=sqlite3.connect(DB,timeout=15)
    con.row_factory=sqlite3.Row
    con.execute('PRAGMA foreign_keys=ON')
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback(); raise
    finally: con.close()

def init():
    DB.parent.mkdir(parents=True,exist_ok=True)
    with db() as c:
        c.execute('PRAGMA journal_mode=WAL')
        c.executescript('''
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, salt TEXT NOT NULL, password TEXT NOT NULL, created_at INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, expires INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS progress(user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE, state TEXT NOT NULL, updated_at INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, kind TEXT NOT NULL, verse INTEGER, item TEXT, details TEXT, seconds INTEGER NOT NULL DEFAULT 0, created_at INTEGER NOT NULL);
        CREATE INDEX IF NOT EXISTS events_user_date ON events(user_id,created_at DESC);
        ''')
        # Additive migration: legacy verse-only rows remain intact.
        columns={row[1] for row in c.execute("PRAGMA table_info(events)")}
        for name,kind in (("book","TEXT"),("chapter","INTEGER"),("verse_ref","TEXT")):
            if name not in columns:c.execute(f"ALTER TABLE events ADD COLUMN {name} {kind}")
        c.execute("""CREATE TABLE IF NOT EXISTS quiz_attempts(
          user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
          attempt_id TEXT NOT NULL,book TEXT NOT NULL,chapter INTEGER NOT NULL,
          kind TEXT NOT NULL,correct INTEGER NOT NULL,total INTEGER NOT NULL,
          created_at INTEGER NOT NULL,PRIMARY KEY(user_id,attempt_id))""")
        c.execute("CREATE INDEX IF NOT EXISTS quiz_attempts_user_date ON quiz_attempts(user_id,created_at DESC)")
        import management
        management.init(c)
        import word_explain
        word_explain.init(c)
        c.execute('DELETE FROM sessions WHERE expires<=?',(now(),))

def hashpw(p,s): return hashlib.pbkdf2_hmac('sha256',p.encode(),bytes.fromhex(s),600000).hex()
def auth(c,username,password,code=None,registration=False):
    if not isinstance(username,str) or not isinstance(password,str): raise ValueError('请输入账号和密码')
    username=username.strip().lower()
    if not re.fullmatch(r'[a-z0-9_.@-]{3,64}',username) or not 8<=len(password)<=128: raise ValueError('账号需3–64位字母、数字或 . _ @ -；密码需8–128位')
    if registration:
        import management
        invite=management.consume(c,code)
        salt=secrets.token_hex(16)
        status='pending' if invite['approval'] else 'active'
        try:
            uid=c.execute('INSERT INTO users(username,salt,password,created_at,status,group_id) VALUES(?,?,?,?,?,?)',(username,salt,hashpw(password,salt),now(),status,invite['group_id'])).lastrowid
        except sqlite3.IntegrityError: raise ValueError('账号无法注册，请换一个账号或登录')
        c.execute('INSERT INTO progress VALUES(?,?,?)',(uid,json.dumps(DEFAULT),now()))
        if status=='pending':return {'id':uid,'username':username,'status':'pending'},None
    else:
        u=c.execute('SELECT * FROM users WHERE username=?',(username,)).fetchone()
        salt=u['salt'] if u else '0'*32
        derived=hashpw(password,salt)
        if not u or not hmac.compare_digest(derived,u['password']): raise ValueError('账号或密码错误')
        if u['status']!='active': raise ValueError('账号等待审核' if u['status']=='pending' else '账号已停用')
        uid=u['id']
    c.execute('UPDATE users SET last_login=? WHERE id=?',(now(),uid))
    c.execute('DELETE FROM sessions WHERE expires<=?',(now(),))
    token=secrets.token_urlsafe(32)
    c.execute('INSERT INTO sessions VALUES(?,?,?)',(digest(token),uid,now()+SESSION_AGE))
    return dict(c.execute('SELECT id,username,role,status,group_id,must_change FROM users WHERE id=?',(uid,)).fetchone()),token

def token_from(headers):
    try:
        cookies=SimpleCookie(headers.get('Cookie',''))
        return cookies['bible_session'].value if 'bible_session' in cookies else ''
    except Exception: return ''
def user(c,headers):
    token=token_from(headers)
    if not token or len(token)>128: return None
    u=c.execute("SELECT users.id,username,role,status,group_id,must_change FROM sessions JOIN users ON sessions.user_id=users.id WHERE token=? AND expires>? AND status='active'",(digest(token),now())).fetchone()
    return dict(u) if u else None

def allowed_attempt(key,limit=10):
    with LOCK:
        t=now()
        for k in list(ATTEMPTS):
            if ATTEMPTS[k][0]<t-300: del ATTEMPTS[k]
        start,count=ATTEMPTS.get(key,(t,0))
        if count>=limit: return False
        ATTEMPTS[key]=(start,count+1)
        return True

def state(c,uid):
    row=c.execute('SELECT state FROM progress WHERE user_id=?',(uid,)).fetchone()
    return {**DEFAULT,**json.loads(row['state'])} if row else dict(DEFAULT)

def patch(c,uid,p):
    if not isinstance(p,dict): raise ValueError('进度格式错误')
    c.execute('BEGIN IMMEDIATE')
    s=state(c,uid)
    for k in ('done','saved'):
        current=set(s[k]); ops=p.get(k,{})
        if not isinstance(ops,dict): raise ValueError('进度格式错误')
        for operation in ('add','remove'):
            entries=ops.get(operation,[])
            if not isinstance(entries,list) or len(entries)>1000: raise ValueError('记录数量过多')
            if k=='done': entries=[x for x in entries if type(x) is int and 1<=x<=80]
            else: entries=[x.strip().lower() for x in entries if isinstance(x,str) and 0<len(x.strip())<=100]
            if operation=='add': current.update(entries)
            else: current.difference_update(entries)
        if len(current)>5000: raise ValueError('生词数量超过限制')
        s[k]=sorted(current)
    reviews = p.get('reviews', {})
    if not isinstance(reviews, dict) or len(reviews) > 5000:
        raise ValueError('复习记录格式错误')
    if reviews:
        current = dict(s['reviews'])
        for word, review in reviews.items():
            if not 0 < len(word) <= 100 or not isinstance(review, dict):
                raise ValueError('复习记录格式错误')
            step, reviewed, due = (review.get(key) for key in ('step', 'reviewed', 'due'))
            if not (all(type(value) is int for value in (step, reviewed, due))
                    and -1 <= step <= 6 and 0 < reviewed < due <= 2**53 - 1):
                raise ValueError('复习记录格式错误')
            if reviewed > current.get(word, {}).get('reviewed', 0):
                current[word] = {'step': step, 'reviewed': reviewed, 'due': due}
        if len(current) > 5000:
            raise ValueError('复习记录已达上限')
        s['reviews'] = current
    answers=p.get('answers',{})
    if not isinstance(answers,dict): raise ValueError('测试格式错误')
    for k,v in answers.items():
        if re.fullmatch(r'\d{1,2}',k) and 0<=int(k)<18:
            if v is None: s['answers'].pop(k,None)
            elif type(v) is int and 0<=v<=3: s['answers'][k]=v
    for k,valid in {'unit':range(9),'verse':range(1,81),'speed':(.65,.85,1,1.15),'fontSize':(18,21,24,27,30),'theme':('system','light','dark')}.items():
        if k in p and p[k] in valid: s[k]=p[k]
    if type(p.get('showCN')) is bool: s['showCN']=p['showCN']
    c.execute('INSERT INTO progress VALUES(?,?,?) ON CONFLICT(user_id) DO UPDATE SET state=excluded.state,updated_at=excluded.updated_at',(uid,json.dumps(s,ensure_ascii=False),now()))
    return s

def event(c,uid,p):
    if not isinstance(p,dict): raise ValueError('活动格式错误')
    kind=p.get('kind'); verse=p.get('verse'); item=p.get('item',''); details=p.get('details',''); seconds=p.get('seconds',0)
    if kind not in {'visit','word','quiz','review','ask','time'}: raise ValueError('未知活动')
    book,chapter,verse_ref=p.get('book'),p.get('chapter'),p.get('verse_ref')
    if any(x is not None for x in (book,chapter,verse_ref)):
        import reader
        if not reader.valid(book,chapter) or not isinstance(verse_ref,str) or not re.fullmatch(r'\d{1,3}(?:-\d{1,3})?',verse_ref):
            raise ValueError('无效经文出处')
        try:
            data=json.loads((reader.ROOT/book/f'{chapter}.json').read_text())
            found=any(str(v['n'])==verse_ref or str(v['n']).split('-')[0]==verse_ref for lang in ('en','cn') for v in data.get(lang,[]))
        except (OSError,ValueError,KeyError):found=False
        if not found:raise ValueError('该经文不存在')
        verse=None # old column identifies only the legacy Luke 1 page
    elif verse is not None and (type(verse) is not int or not 1<=verse<=80): raise ValueError('无效节号')
    if not isinstance(item,str) or len(item)>1500 or not isinstance(details,str) or len(details)>16000: raise ValueError('活动内容过长')
    if kind=='time': seconds=max(0,min(30,seconds)) if type(seconds) is int else 0
    else: seconds=0
    c.execute('INSERT INTO events(user_id,kind,verse,item,details,seconds,created_at,book,chapter,verse_ref) VALUES(?,?,?,?,?,?,?,?,?,?)',(uid,kind,verse,item,details,seconds,now(),book,chapter,verse_ref))

def quiz_result(c,uid,p):
    import reader
    attempt,book,chapter,kind,correct,total=(p.get(k) for k in ("attempt_id","book","chapter","kind","correct","total"))
    if not isinstance(attempt,str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,80}',attempt) or not reader.valid(book,chapter) or kind not in ("lesson","original","cloze","legacy") or type(correct) is not int or type(total) is not int or not 0<=correct<=total<=200 or total<1:
        raise ValueError("无效测验成绩")
    c.execute("BEGIN IMMEDIATE")
    record=(book,chapter,kind,correct,total)
    existing=c.execute("SELECT book,chapter,kind,correct,total FROM quiz_attempts WHERE user_id=? AND attempt_id=?",(uid,attempt)).fetchone()
    if existing:
        if tuple(existing)!=record:raise ValueError("测验编号已存在")
    else:c.execute("INSERT INTO quiz_attempts VALUES(?,?,?,?,?,?,?,?)",(uid,attempt,*record,now()))
    return {"ok":True}

def quiz_history(c,uid,limit=True):
    sql="SELECT attempt_id,book,chapter,kind,correct,total,created_at FROM quiz_attempts WHERE user_id=? ORDER BY created_at DESC,rowid DESC"
    if limit:sql+=" LIMIT 100"
    return [dict(r) for r in c.execute(sql,(uid,))]

def history(c,uid):
    rows=c.execute("SELECT kind,verse,item,details,seconds,created_at,book,chapter,verse_ref FROM events WHERE user_id=? AND kind!='time' ORDER BY id DESC LIMIT 100",(uid,)).fetchall()
    words=c.execute("SELECT item AS word,count(*) AS count FROM events WHERE user_id=? AND kind='word' GROUP BY item ORDER BY count DESC LIMIT 10",(uid,)).fetchall()
    total=c.execute('SELECT COALESCE(sum(seconds),0) FROM events WHERE user_id=?',(uid,)).fetchone()[0]
    dates=c.execute("SELECT DISTINCT date(created_at,'unixepoch') AS day FROM events WHERE user_id=? ORDER BY day DESC LIMIT 365",(uid,)).fetchall()
    # Existing events and saved bookmarks provide observable reading coverage.
    # Count each location once; opening a chapter is not completing it.
    coverage=c.execute("""WITH locations AS (
        SELECT book, chapter, verse_ref AS verse FROM events
        WHERE user_id=? AND kind IN ('visit','word','review','ask') AND book IS NOT NULL AND verse_ref IS NOT NULL
        UNION
        SELECT 'LUK', 1, CAST(verse AS TEXT) FROM events
        WHERE user_id=? AND kind IN ('visit','word','review','ask') AND book IS NULL AND verse IS NOT NULL
        UNION
        SELECT book, chapter, verse FROM reading WHERE user_id=?
    ), normalized AS (
        SELECT DISTINCT book, chapter, CASE WHEN instr(verse,'-')>0 THEN substr(verse,1,instr(verse,'-')-1) ELSE verse END AS verse
        FROM locations
    )
    SELECT COUNT(*) AS verses, COUNT(DISTINCT book || ':' || chapter) AS chapters FROM normalized""",(uid,uid,uid)).fetchone()
    return {'recent':[dict(r) for r in rows],'words':[dict(r) for r in words],'totalSeconds':total,'activeDays':[r[0] for r in dates],'quizResults':quiz_history(c,uid),'readingCoverage':dict(coverage)}
