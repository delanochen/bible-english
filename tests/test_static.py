import gzip,http.client,threading,unittest
from http.server import ThreadingHTTPServer
from server import Handler,gzip_allowed

class Static(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def req(self,method="GET",headers=None,path="/bible.js"):
        conn=http.client.HTTPConnection("127.0.0.1",self.server.server_port,timeout=5)
        conn.request(method,path,headers=headers or {})
        r=conn.getresponse();out=(r.status,dict(r.getheaders()),r.read());conn.close();return out
    def test_cache_and_gzip(self):
        a=self.req();b=self.req(headers={"Accept-Encoding":"gzip"})
        self.assertEqual(a[0],200);self.assertEqual(a[1]["Cache-Control"],"no-cache")
        self.assertEqual(b[1]["Content-Encoding"],"gzip");self.assertEqual(gzip.decompress(b[2]),a[2])
        self.assertNotEqual(a[1]["ETag"],b[1]["ETag"]);self.assertEqual(b[1]["Vary"],"Accept-Encoding")
        c=self.req(headers={"Accept-Encoding":"gzip","If-None-Match":b[1]["ETag"]})
        self.assertEqual(c[0],304);self.assertEqual(c[2],b"")
        self.assertEqual(self.req("HEAD",{"Accept-Encoding":"gzip"})[2],b"")
        self.assertEqual(self.req(headers={"Accept-Encoding":"gzip;q=0"})[1].get("Content-Encoding"),None)
        self.assertFalse(gzip_allowed("br, gzip;q=0"));self.assertTrue(gzip_allowed("*;q=0.5"))
    def test_security(self):
        a=self.req(path="/api/does-not-exist")
        self.assertEqual(a[0],404);self.assertEqual(a[1]["Cache-Control"],"no-store")
        self.assertIn("default-src 'self'",a[1]["Content-Security-Policy"])
        self.assertEqual(self.req(path="/") [0],200)
