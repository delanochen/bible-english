import http.client, json, os, subprocess, sys, tempfile, time, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class API(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        library=Path(cls.tmp.name)/'library';library.mkdir();(library/'index.json').write_text(json.dumps({'books':[{'id':'LUK','chapters':24},{'id':'GEN','chapters':50}]}))
        (library/'GEN').mkdir();(library/'GEN/3.json').write_text(json.dumps({'en':[{'n':'15','text':'Test verse.'}],'cn':[]}))
        env={**os.environ,'BIBLE_LIBRARY_ROOT':str(library),'BIBLE_DB_PATH':cls.tmp.name+'/test.sqlite3','BIBLE_SIGNUP_CODE':'unit-test-code','BIBLE_COOKIE_SECURE':'false','OLLAMA_BASE_URL':'','OLLAMA_MODEL':'','BIBLE_DEEPSEEK_BASE_URL':'','BIBLE_DEEPSEEK_API_KEY':'','BIBLE_DEEPSEEK_MODEL':''}
        cls.proc=subprocess.Popen([sys.executable,'server.py'],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for _ in range(80):
            try:
                if cls.req('/health')[0]==200:return
            except OSError: pass
            time.sleep(.1)
        raise RuntimeError('server not ready')
    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate();cls.proc.wait(timeout=5);cls.tmp.cleanup()
    @staticmethod
    def req(path,data=None,cookie='',origin=None):
        conn=http.client.HTTPConnection('127.0.0.1',8080,timeout=10)
        headers={'Content-Type':'application/json'}
        if cookie:headers['Cookie']=cookie
        if origin:headers['Origin']=origin
        conn.request('POST' if data is not None else 'GET',path,json.dumps(data) if data is not None else None,headers)
        r=conn.getresponse();raw=r.read();out=(r.status,json.loads(raw),r.getheader('Set-Cookie'));conn.close();return out
    def test_accounts_and_isolation(self):
        def register(username):
            r=self.req('/api/register',{'username':username,'password':'good-password-123','code':'unit-test-code'})
            self.assertEqual(r[0],200,r);self.assertIn('HttpOnly',r[2]);return r[2].split(';')[0]
        a=register('alice');b=register('bob')
        self.assertEqual(self.req('/api/library')[0],401)
        self.assertEqual(self.req('/api/library',{'book':'LUK','chapter':25,'verse':'1'},a)[0],400)
        self.assertEqual(self.req('/api/library',{'book':'LUK','chapter':2,'verse':'5','done':True},a)[0],200)
        self.assertEqual(self.req('/api/library',{'book':'LUK','chapter':2,'verse':'6'},a)[1]['done'],['LUK:2'])
        self.assertEqual(self.req('/api/library',cookie=b)[1]['done'],[])
        self.assertEqual(self.req('/api/library',cookie=a)[1]['last']['verse'],'6')
        self.assertEqual(self.req('/api/progress')[0],401)
        self.assertEqual(self.req('/api/progress',{'saved':{'add':['lot']},'verse':9,'unit':1},a)[0],200)
        self.assertEqual(self.req('/api/event',{'kind':'word','verse':9,'item':'lot'},a)[0],200)
        self.assertEqual(self.req('/api/event',{'kind':'time','seconds':30},a)[0],200)
        self.assertEqual(self.req('/api/me',cookie=a)[1]['state']['saved'],['lot'])
        self.assertEqual(self.req('/api/me',cookie=b)[1]['state']['saved'],[])
        self.assertEqual(self.req('/api/progress',cookie=a)[1]['reviews'],{})
        review={'step':0,'reviewed':2000,'due':43202000}
        self.assertEqual(self.req('/api/progress',{'reviews':{'lot':review}},a)[1]['reviews'],{'lot':review})
        stale={'step':-1,'reviewed':1000,'due':301000}
        self.assertEqual(self.req('/api/progress',{'reviews':{'lot':stale}},a)[1]['reviews'],{'lot':review})
        self.assertEqual(self.req('/api/progress',{'reviews':{'lot':{'step':99}}},a)[0],400)
        self.assertEqual(self.req('/api/progress',cookie=b)[1]['reviews'],{})
        self.assertEqual(self.req('/api/history',cookie=a)[1]['words'][0]['word'],'lot')
        self.assertEqual(self.req('/api/history',cookie=a)[1]['totalSeconds'],30)
        self.assertEqual(self.req('/api/history',cookie=b)[1]['recent'],[])
        login=self.req('/api/login',{'username':'alice','password':'good-password-123'})
        self.assertEqual(login[0],200)
        self.assertEqual(login[1]['state']['verse'],9)
        a2=login[2].split(';')[0]
        self.assertEqual(self.req('/api/progress',{'saved':{'add':['conceive']}},a2)[1]['saved'],['conceive','lot'])
        self.assertEqual(self.req('/api/progress',{'saved':{'remove':['lot']}},a)[1]['saved'],['conceive'])
        self.assertEqual(self.req('/api/progress',{},a,origin='https://evil.example')[0],403)
        self.assertEqual(self.req('/api/export',{},a)[1]['history'][0]['item'],'lot')
        self.assertEqual(self.req('/api/ask',{'question':'lot','verse':9},a)[0],503)
        word={'word':'Test','book':'GEN','chapter':3,'verse_ref':'15'}
        query='/api/word-explain?word=Test&book=GEN&chapter=3&verse_ref=15'
        self.assertEqual(self.req(query)[0],401)
        self.assertEqual(self.req(query,cookie=a)[1],{'explanation':None,'cached':False})
        self.assertEqual(self.req('/api/word-explain',word,a)[0],503)
        self.assertEqual(self.req('/api/word-explain',{**word,'word':'wrong'},a)[0],400)
        self.assertEqual(self.req('/api/word-explain',word,a,origin='https://evil.example')[0],403)
        self.assertIsNone(self.req('/api/config')[1]['quota'])
        self.assertEqual(self.req('/api/config',cookie=a)[1]['quota']['remaining'],10)
        self.assertEqual(self.req('/api/event',{'kind':'visit','book':'GEN','chapter':3,'verse_ref':'15','item':'Genesis'},a)[0],200)
        self.assertEqual(self.req('/api/event',{'kind':'visit','book':'GEN','chapter':3,'verse_ref':'15','item':'Genesis'},a)[0],200)
        coverage=self.req('/api/history',cookie=a)[1]['readingCoverage']
        self.assertEqual(coverage,{'chapters':3,'verses':3})
        self.assertEqual(self.req('/api/history',cookie=b)[1]['readingCoverage'],{'chapters':0,'verses':0})
        h=self.req('/api/history',cookie=a)[1]['recent'][0]
        self.assertEqual((h['book'],h['chapter'],h['verse_ref'],h['verse']),('GEN',3,'15',None))
        self.assertEqual(self.req('/api/event',{'kind':'visit','book':'GEN','chapter':3,'verse_ref':'99'},a)[0],400)
        self.assertEqual(self.req('/api/export',{},a)[1]['history'][-1]['verse_ref'],'15')
        attempt={'attempt_id':'quiz-test-0001','book':'GEN','chapter':3,'kind':'lesson','correct':8,'total':10}
        self.assertEqual(self.req('/api/quiz-result',attempt,a)[0],200)
        self.assertEqual(self.req('/api/quiz-result',attempt,a)[0],200)
        self.assertEqual(self.req('/api/quiz-result',{**attempt,'correct':9},a)[0],400)
        self.assertEqual(len(self.req('/api/history',cookie=a)[1]['quizResults']),1)
        self.assertEqual(self.req('/api/history',cookie=b)[1]['quizResults'],[])
        self.assertEqual(self.req('/api/export',{},a)[1]['quizResults'][0]['correct'],8)
        self.assertEqual(self.req('/api/clear-history',{},a)[0],200)
        self.assertEqual(self.req('/api/history',cookie=a)[1]['recent'],[])
        self.assertEqual(self.req('/api/history',cookie=a)[1]['readingCoverage'],{'chapters':1,'verses':1})
        self.assertEqual(self.req('/api/logout',{},a2)[0],200)
        self.assertIsNone(self.req('/api/me',cookie=a2)[1]['user'])
        self.assertEqual(self.req('/api/delete-account',{'password':'good-password-123'},a)[0],200)
        self.assertIsNone(self.req('/api/me',cookie=a)[1]['user'])
    def test_management(self):
        import sqlite3
        register=lambda u,code:self.req('/api/register',{'username':u,'password':'good-password-123','code':code})
        login=lambda u,p='good-password-123':self.req('/api/login',{'username':u,'password':p})
        root=register('testowner','unit-test-code')
        self.assertEqual(root[0],200)
        cookie=root[2].split(';')[0]
        self.assertEqual(self.req('/api/admin',cookie=cookie)[0],403)
        with sqlite3.connect(self.tmp.name+'/test.sqlite3') as c:
            c.execute("UPDATE users SET role='owner' WHERE username='testowner'")
        admin=lambda p:self.req('/api/admin',p,cookie)
        self.assertEqual(admin({'action':'create_group','name':'Study'} )[0],200)
        d=self.req('/api/admin',cookie=cookie)[1]
        gid=d['groups'][0]['id']
        invite=admin({'action':'create_invite','label':'one','group_id':gid,'max_uses':1,'days':7,'approval':True})
        self.assertEqual(invite[0],200,invite)
        code=invite[1]['code']
        self.assertEqual(register('member1',code)[0],202)
        self.assertEqual(register('member2',code)[0],400)
        self.assertEqual(login('member1')[0],400)
        d=self.req('/api/admin',cookie=cookie)[1]
        uid=next(u['id'] for u in d['users'] if u['username']=='member1')
        self.assertNotIn(code,json.dumps(d))
        self.assertEqual(admin({'action':'status','id':uid,'value':'active'})[0],200)
        m=login('member1')[2].split(';')[0]
        self.assertEqual(self.req('/api/admin',cookie=m)[0],403)
        self.assertEqual(admin({'action':'role','id':uid,'value':'group_admin'})[0],200)
        self.assertEqual(self.req('/api/admin',cookie=m)[0],200)
        self.assertEqual(self.req('/api/admin',{'action':'create_group','name':'No'},m)[0],403)
        self.assertEqual(self.req('/api/admin',{'action':'settings','daily_ai_limit':30},m)[0],403)
        self.assertEqual(admin({'action':'status','id':uid,'value':'disabled'})[0],200)
        self.assertEqual(self.req('/api/progress',cookie=m)[0],401)
        self.assertEqual(admin({'action':'status','id':uid,'value':'active'})[0],200)
        reset=admin({'action':'reset_password','id':uid})
        self.assertEqual(reset[0],200)
        pw=reset[1]['temporary_password']
        self.assertEqual(login('member1')[0],400)
        lr=login('member1',pw)
        self.assertEqual(lr[0],200)
        self.assertTrue(lr[1]['user']['must_change'])
        m=lr[2].split(';')[0]
        self.assertEqual(self.req('/api/progress',cookie=m)[0],403)
        self.assertEqual(self.req('/api/change-password',{'old':pw,'new':'new-good-password'},m)[0],200)
        self.assertEqual(self.req('/api/progress',cookie=m)[0],200)
        self.assertEqual(self.req('/api/delete-account',{'password':'good-password-123'},cookie)[0],400)
        legacy=next(i['id'] for i in d['invites'] if i['label']=='原通用邀请码')
        self.assertEqual(admin({'action':'toggle_invite','id':legacy,'enabled':False})[0],200)
        self.assertEqual(register('member3','unit-test-code')[0],400)
        self.assertFalse(self.req('/api/config')[1]['signup'])
if __name__=='__main__':unittest.main()
