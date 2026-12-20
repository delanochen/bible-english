"""Server-enforced administration. Personal history content is never returned."""
import datetime, json, secrets, sqlite3
import accounts as a

def init(c):
    cols={r[1] for r in c.execute('PRAGMA table_info(users)')}
    for col,typ in [('role',"TEXT NOT NULL DEFAULT 'member'"),('status',"TEXT NOT NULL DEFAULT 'active'"),('group_id','INTEGER'),('last_login','INTEGER'),('must_change','INTEGER NOT NULL DEFAULT 0'),('ai_limit','INTEGER')]:
        if col not in cols:c.execute(f'ALTER TABLE users ADD COLUMN {col} {typ}')
    c.executescript("""
    CREATE TABLE IF NOT EXISTS groups(id INTEGER PRIMARY KEY,name TEXT UNIQUE NOT NULL,created_at INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS invites(id INTEGER PRIMARY KEY,hash TEXT UNIQUE NOT NULL,label TEXT NOT NULL,group_id INTEGER REFERENCES groups(id),max_uses INTEGER NOT NULL,used INTEGER NOT NULL DEFAULT 0,expires INTEGER,enabled INTEGER NOT NULL DEFAULT 1,approval INTEGER NOT NULL DEFAULT 0,created_at INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS admin_audit(id INTEGER PRIMARY KEY,actor INTEGER NOT NULL,action TEXT NOT NULL,target TEXT NOT NULL,created_at INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS ai_usage(user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,day TEXT NOT NULL,count INTEGER NOT NULL DEFAULT 0,PRIMARY KEY(user_id,day));
    CREATE TABLE IF NOT EXISTS ai_pending(token TEXT PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,day TEXT NOT NULL,expires INTEGER NOT NULL);
    CREATE INDEX IF NOT EXISTS ai_pending_user_day ON ai_pending(user_id,day,expires);
    """)
    # Import the old code once, not on every restart. It can be revoked in the dashboard.
    if not c.execute("SELECT 1 FROM settings WHERE key='legacy_invite_imported'").fetchone():
        if a.SIGNUP:
            c.execute("INSERT OR IGNORE INTO invites(hash,label,max_uses,enabled,approval,created_at) VALUES(?,?,0,1,0,?)",(a.digest(a.SIGNUP),'原通用邀请码',a.now()))
        c.execute("INSERT INTO settings VALUES('legacy_invite_imported','1')")
    c.execute("INSERT OR IGNORE INTO settings VALUES('daily_ai_limit','10')")
    c.execute("INSERT OR IGNORE INTO settings VALUES('announcement','')")

def setting(c,key,default=''):
    r=c.execute('SELECT value FROM settings WHERE key=?',(key,)).fetchone()
    return r[0] if r else default

def signup(c):
    return bool(c.execute('SELECT 1 FROM invites WHERE enabled=1 AND (expires IS NULL OR expires>?) AND (max_uses=0 OR used<max_uses) LIMIT 1',(a.now(),)).fetchone())

def consume(c,code):
    if not isinstance(code,str) or not 1<=len(code)<=256:raise ValueError('邀请码无效或注册已关闭')
    c.execute('BEGIN IMMEDIATE')
    r=c.execute('SELECT * FROM invites WHERE hash=? AND enabled=1 AND (expires IS NULL OR expires>?) AND (max_uses=0 OR used<max_uses)',(a.digest(code.strip()),a.now())).fetchone()
    if not r:raise ValueError('邀请码无效、已停用、已过期或次数已用完')
    c.execute('UPDATE invites SET used=used+1 WHERE id=?',(r['id'],))
    return r

def admin(u):
    return u and u.get('role') in ('owner','group_admin') and not u.get('must_change') and (u.get('role')=='owner' or u.get('group_id') is not None)

def owner(u):
    return u.get('role')=='owner'

def audit(c,u,action,target):
    c.execute('INSERT INTO admin_audit(actor,action,target,created_at) VALUES(?,?,?,?)',(u['id'],action,str(target)[:100],a.now()))

def group_ok(c,u,gid):
    if gid is None:
        if not owner(u):raise PermissionError('无权管理该小组')
        return
    if type(gid) is not int or not c.execute('SELECT 1 FROM groups WHERE id=?',(gid,)).fetchone():raise ValueError('小组不存在')
    if not owner(u) and gid!=u.get('group_id'):raise PermissionError('无权管理该小组')

def target_user(c,u,uid):
    if type(uid) is not int:raise ValueError('无效用户')
    r=c.execute('SELECT id,username,role,status,group_id FROM users WHERE id=?',(uid,)).fetchone()
    if not r:raise ValueError('用户不存在')
    if r['role']=='owner' or r['id']==u['id']:raise PermissionError('不可修改超级管理员或自己')
    if not owner(u) and (r['group_id']!=u.get('group_id') or r['role']!='member'):raise PermissionError('无权管理该用户')
    return r

def dashboard(c,u):
    scope='' if owner(u) else ' WHERE u.group_id=?'
    args=() if owner(u) else (u['group_id'],)
    users=[dict(r) for r in c.execute("""SELECT u.id,u.username,u.role,u.status,u.group_id,u.created_at,u.last_login,u.ai_limit,g.name AS group_name,
    (SELECT COALESCE(sum(seconds),0) FROM events WHERE user_id=u.id) AS total_seconds,
    (SELECT max(created_at) FROM events WHERE user_id=u.id) AS last_activity
    FROM users u LEFT JOIN groups g ON g.id=u.group_id"""+scope+' ORDER BY u.id DESC LIMIT 2000',args)]
    i_scope='' if owner(u) else ' WHERE i.group_id=?'
    invites=[dict(r) for r in c.execute('SELECT i.id,i.label,i.group_id,i.max_uses,i.used,i.expires,i.enabled,i.approval,i.created_at,g.name AS group_name FROM invites i LEFT JOIN groups g ON g.id=i.group_id'+i_scope+' ORDER BY i.id DESC LIMIT 2000',args)]
    groups=[dict(r) for r in c.execute('SELECT id,name FROM groups'+('' if owner(u) else ' WHERE id=?')+' ORDER BY name',args)]
    audits=[dict(r) for r in c.execute('SELECT a.action,a.target,a.created_at,u.username AS actor FROM admin_audit a LEFT JOIN users u ON u.id=a.actor'+('' if owner(u) else ' WHERE a.actor=?')+' ORDER BY a.id DESC LIMIT 50',() if owner(u) else (u['id'],))]
    return {'users':users,'invites':invites,'groups':groups,'audits':audits,'settings':{'daily_ai_limit':int(setting(c,'daily_ai_limit','10')),'announcement':setting(c,'announcement')},'role':u['role']}

def action(c,u,p):
    c.execute('BEGIN IMMEDIATE')
    fresh=c.execute('SELECT id,username,role,status,group_id,must_change FROM users WHERE id=?',(u['id'],)).fetchone()
    u=dict(fresh) if fresh else None
    if not admin(u) or u['status']!='active':raise PermissionError('无管理权限')
    op=p.get('action')
    if op=='create_group':
        if not owner(u):raise PermissionError('仅超级管理员可创建小组')
        name=str(p.get('name','')).strip()
        if not 1<=len(name)<=80:raise ValueError('小组名称需1–80字')
        try:c.execute('INSERT INTO groups(name,created_at) VALUES(?,?)',(name,a.now()))
        except sqlite3.IntegrityError:raise ValueError('小组名已存在')
        audit(c,u,op,name);return {'ok':True}
    if op=='create_invite':
        gid=p.get('group_id');group_ok(c,u,gid)
        label=str(p.get('label','')).strip()
        max_uses=p.get('max_uses',1);days=p.get('days',7);approval=p.get('approval',False)
        if not 1<=len(label)<=80 or type(max_uses) is not int or not 0<=max_uses<=10000 or type(days) is not int or not 0<=days<=365 or type(approval) is not bool:raise ValueError('邀请码参数无效')
        code=secrets.token_urlsafe(12)
        cur=c.execute('INSERT INTO invites(hash,label,group_id,max_uses,expires,approval,created_at) VALUES(?,?,?,?,?,?,?)',(a.digest(code),label,gid,max_uses,a.now()+days*86400 if days else None,int(approval),a.now()))
        audit(c,u,op,cur.lastrowid)
        return {'ok':True,'code':code}
    if op=='toggle_invite':
        iid=p.get('id');enabled=p.get('enabled')
        r=c.execute('SELECT group_id FROM invites WHERE id=?',(iid,)).fetchone()
        if not r or type(enabled) is not bool:raise ValueError('邀请码不存在或状态无效')
        group_ok(c,u,r['group_id'])
        c.execute('UPDATE invites SET enabled=? WHERE id=?',(int(enabled),iid));audit(c,u,op,iid);return {'ok':True}
    if op=='settings':
        if not owner(u):raise PermissionError('仅超级管理员可修改全站设置')
        n=p.get('daily_ai_limit');msg=p.get('announcement','')
        if type(n) is not int or not 0<=n<=1000 or not isinstance(msg,str) or len(msg)>1000:raise ValueError('设置无效')
        for k,v in [('daily_ai_limit',str(n)),('announcement',msg.strip())]:
            c.execute('UPDATE settings SET value=? WHERE key=?',(v,k))
        audit(c,u,op,'全站');return {'ok':True}
    if op in ('status','role','group','reset_password','ai_limit'):
        r=target_user(c,u,p.get('id'));uid=r['id']
        if op=='status':
            value=p.get('value')
            if value not in ('active','disabled','pending'):raise ValueError('状态无效')
            c.execute('UPDATE users SET status=? WHERE id=?',(value,uid))
            if value!='active':c.execute('DELETE FROM sessions WHERE user_id=?',(uid,))
        elif op=='role':
            if not owner(u):raise PermissionError('仅超级管理员可授权')
            value=p.get('value')
            if value not in ('member','group_admin') or value=='group_admin' and r['group_id'] is None:raise ValueError('请选择小组后授权小组管理员')
            c.execute('UPDATE users SET role=? WHERE id=?',(value,uid))
        elif op=='group':
            if not owner(u):raise PermissionError('仅超级管理员可转移用户')
            value=p.get('value');group_ok(c,u,value)
            c.execute('UPDATE users SET group_id=?,role=CASE WHEN ? IS NULL THEN \'member\' ELSE role END WHERE id=?',(value,value,uid))
        elif op=='ai_limit':
            if not owner(u):raise PermissionError('仅超级管理员可设置额度')
            value=p.get('value')
            if value is not None and (type(value) is not int or not 0<=value<=1000):raise ValueError('额度无效')
            c.execute('UPDATE users SET ai_limit=? WHERE id=?',(value,uid))
        else:
            if not owner(u):raise PermissionError('仅超级管理员可重置密码')
            pw=secrets.token_urlsafe(15);salt=secrets.token_hex(16)
            c.execute('UPDATE users SET salt=?,password=?,must_change=1 WHERE id=?',(salt,a.hashpw(pw,salt),uid))
            c.execute('DELETE FROM sessions WHERE user_id=?',(uid,));audit(c,u,op,uid)
            return {'ok':True,'temporary_password':pw}
        audit(c,u,op,uid);return {'ok':True}
    raise ValueError('未知管理操作')

def today():
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()

def ai_quota(c,u,day=None):
    day=day or today()
    r=c.execute('SELECT ai_limit FROM users WHERE id=?',(u['id'],)).fetchone()
    maximum=r[0] if r and r[0] is not None else int(setting(c,'daily_ai_limit','10'))
    row=c.execute('SELECT count FROM ai_usage WHERE user_id=? AND day=?',(u['id'],day)).fetchone()
    used=row[0] if row else 0
    pending=c.execute('SELECT count(*) FROM ai_pending WHERE user_id=? AND day=? AND expires>?',(u['id'],day,a.now())).fetchone()[0]
    return {"limit":maximum,"used":used,"remaining":max(0,maximum-used-pending)}

def reserve_ai(c,u):
    c.execute('BEGIN IMMEDIATE')
    day=today()
    if not ai_quota(c,u,day)['remaining']:return False
    c.execute('INSERT INTO ai_usage VALUES(?,?,1) ON CONFLICT(user_id,day) DO UPDATE SET count=count+1',(u['id'],day))
    return True

def reserve_pending(c,u,token):
    c.execute('BEGIN IMMEDIATE')
    c.execute('DELETE FROM ai_pending WHERE expires<=?',(a.now(),))
    day=today()
    if not ai_quota(c,u,day)['remaining']:return False
    c.execute('INSERT INTO ai_pending VALUES(?,?,?,?)',(token,u['id'],day,a.now()+300))
    return True

def finish_pending(c,token):
    row=c.execute('SELECT user_id,day FROM ai_pending WHERE token=? AND expires>?',(token,a.now())).fetchone()
    if not row:return False
    c.execute('INSERT INTO ai_usage VALUES(?,?,1) ON CONFLICT(user_id,day) DO UPDATE SET count=count+1',(row['user_id'],row['day']))
    c.execute('DELETE FROM ai_pending WHERE token=?',(token,))
    return True
