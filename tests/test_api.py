import http.client, json, os, subprocess, sys, tempfile, time, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class API(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        env={**os.environ,'BIBLE_DB_PATH':cls.tmp.name+'/test.sqlite3','BIBLE_SIGNUP_CODE':'unit-test-code','BIBLE_COOKIE_SECURE':'false','OLLAMA_BASE_URL':'','OLLAMA_MODEL':''}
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
        self.assertEqual(self.req('/api/progress')[0],401)
        self.assertEqual(self.req('/api/progress',{'saved':{'add':['lot']},'verse':9,'unit':1},a)[0],200)
        self.assertEqual(self.req('/api/event',{'kind':'word','verse':9,'item':'lot'},a)[0],200)
        self.assertEqual(self.req('/api/event',{'kind':'time','seconds':30},a)[0],200)
        self.assertEqual(self.req('/api/me',cookie=a)[1]['state']['saved'],['lot'])
        self.assertEqual(self.req('/api/me',cookie=b)[1]['state']['saved'],[])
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
        self.assertEqual(self.req('/api/clear-history',{},a)[0],200)
        self.assertEqual(self.req('/api/history',cookie=a)[1]['recent'],[])
        self.assertEqual(self.req('/api/logout',{},a2)[0],200)
        self.assertIsNone(self.req('/api/me',cookie=a2)[1]['user'])
        self.assertEqual(self.req('/api/delete-account',{'password':'good-password-123'},a)[0],200)
        self.assertIsNone(self.req('/api/me',cookie=a)[1]['user'])
if __name__=='__main__':unittest.main()
