"""Chapter progress uses additive migration and a separate per-user table."""
import json,re,os,time
from pathlib import Path
import accounts
ROOT=Path(os.getenv('BIBLE_LIBRARY_ROOT',str(Path(__file__).parent/'site'/'library-data')))
def catalog():
    p=ROOT/'index.json'
    return json.loads(p.read_text())['books'] if p.exists() else []
def valid(book,chapter):
    return isinstance(book,str) and type(chapter) is int and any(b['id']==book and 1<=chapter<=b['chapters'] for b in catalog())
def init(c):
    c.execute('CREATE TABLE IF NOT EXISTS reading(user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, book TEXT NOT NULL, chapter INTEGER NOT NULL, verse TEXT NOT NULL DEFAULT "1", done INTEGER NOT NULL DEFAULT 0, updated INTEGER NOT NULL, PRIMARY KEY(user_id,book,chapter))')
def state(c,uid):
    rows=[dict(r) for r in c.execute('SELECT book,chapter,verse,done,updated FROM reading WHERE user_id=? ORDER BY updated DESC,rowid DESC',(uid,))]
    return {'last':rows[0] if rows else None,'done':[r['book']+':'+str(r['chapter']) for r in rows if r['done']], 'recent':rows[:30]}
def update(c,uid,p):
    b,ch,v=p.get('book'),p.get('chapter'),p.get('verse','1')
    if not valid(b,ch) or not isinstance(v,str) or not re.fullmatch(r'\d{1,3}(?:-\d{1,3})?',v):raise ValueError('经文位置无效')
    done=p.get('done')
    if done is not None and type(done) is not bool:raise ValueError('学习状态无效')
    c.execute('INSERT INTO reading VALUES(?,?,?,?,?,?) ON CONFLICT(user_id,book,chapter) DO UPDATE SET verse=excluded.verse,done=CASE WHEN ? IS NULL THEN reading.done ELSE excluded.done END,updated=excluded.updated',(uid,b,ch,v,int(bool(done)),time.time_ns()//1000000,done))
    return state(c,uid)
