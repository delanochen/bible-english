import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

import accounts
import management
import reader
import tutor
import word_explain as w

DATA = dict(verse_meaning="保惠师", bible_context="圣灵", common_meaning="顾问",
            example_en="She spoke to a counselor.", example_zh="她与顾问交谈。", memory_tip="")
class WordExplain(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root=Path(self.tmp.name)
        self.enterContext(patch.object(accounts,"DB",root/"db.sqlite3"))
        self.enterContext(patch.object(reader,"ROOT",root))
        self.enterContext(patch.object(tutor,"AI",True))
        self.enterContext(patch.object(tutor,"MODEL","test-model"))
        self.enterContext(patch.object(accounts,"ATTEMPTS",{}))
        (root/"JHN").mkdir()
        (root/"index.json").write_text(json.dumps({"books":[{"id":"JHN","chapters":14}]}))
        (root/"JHN/14.json").write_text(json.dumps({"en":[{"n":"16","text":"Another Counselor."},{"n":"17","text":"Counselor again."}]}))
        accounts.init()
        with accounts.db() as c:
            c.executemany("INSERT INTO users(id,username,salt,password,created_at,ai_limit) VALUES(?,?,?,?,?,?)",
                          [(1,"alice","x","x",0,1),(2,"bob","x","x",0,0)])
        self.a={"id":1};self.b={"id":2}
        self.ctx=w.context(dict(word="Counselor",book="JHN",chapter=14,verse_ref="16"))
        self.slots=threading.BoundedSemaphore(3)
    def quota(self,u):
        with accounts.db() as c:return management.ai_quota(c,u)
    def test_context_and_shared_cache(self):
        self.assertEqual(self.ctx["surface"],"Counselor")
        with self.assertRaises(ValueError):w.context(dict(word="injection",book="JHN",chapter=14,verse_ref="16"))
        with self.assertRaises(ValueError):w.context(dict(word="Counselor",book="../JHN",chapter=14,verse_ref="16"))
        self.assertIsNone(w.lookup(self.ctx)["explanation"])
        with patch.object(tutor,"complete",return_value=json.dumps(DATA)) as model:
            result=w.explain(self.ctx,self.a,self.slots)
            self.assertEqual(result["explanation"]["verse_meaning"],"保惠师")
            self.assertFalse(result["cached"])
            self.assertEqual(result["quota"]["used"],1)
            self.assertTrue(w.lookup(self.ctx)["cached"])
            self.assertTrue(w.explain(self.ctx,self.b,self.slots)["cached"])
            self.assertEqual(model.call_count,1)
            self.assertEqual(self.quota(self.b)["used"],0)
            other=w.context(dict(word="counselor",book="JHN",chapter=14,verse_ref="17"))
            with self.assertRaises(w.APIError) as e:w.explain(other,self.a,self.slots)
            self.assertEqual(e.exception.status,429)
            self.assertIsNone(w.lookup(other)["explanation"])
        with patch.object(tutor,"AI",False):
            self.assertTrue(w.explain(self.ctx,self.b,self.slots)["cached"])
    def test_failure_does_not_debit(self):
        for result in [ValueError("timeout"),"{}",json.dumps({**DATA,"example_en":"x"*301})]:
            kwargs={"side_effect":result} if isinstance(result,Exception) else {"return_value":result}
            with patch.object(tutor,"complete",**kwargs):
                with self.assertRaises(w.APIError) as e:w.explain(self.ctx,self.a,self.slots)
                self.assertEqual(e.exception.status,502)
                self.assertEqual(self.quota(self.a),{"limit":1,"used":0,"remaining":1})
                self.assertIsNone(w.lookup(self.ctx)["explanation"])
                with accounts.db() as c:self.assertEqual(c.execute("SELECT count(*) FROM ai_pending").fetchone()[0],0)
    def test_concurrency_and_shared_quota(self):
        started=threading.Event();release=threading.Event();out=[]
        def provider(*args,**kwargs):
            started.set()
            if not release.wait(5):raise RuntimeError("timeout")
            return json.dumps(DATA)
        with patch.object(tutor,"complete",side_effect=provider):
            thread=threading.Thread(target=lambda:out.append(w.explain(self.ctx,self.a,self.slots)))
            thread.start()
            try:
                self.assertTrue(started.wait(3))
                self.assertEqual(self.quota(self.a)["used"],0)
                with accounts.db() as c:self.assertFalse(management.reserve_ai(c,self.a))
                with self.assertRaises(w.APIError) as e:w.explain(self.ctx,self.b,self.slots)
                self.assertEqual(e.exception.status,409)
            finally:release.set();thread.join(5)
        self.assertEqual(len(out),1)
        self.assertEqual(self.quota(self.a)["used"],1)
    def test_validate(self):
        self.assertEqual(w.validate(json.dumps(DATA)),DATA)
        with self.assertRaises(ValueError):w.validate('{"verse_meaning":"one","verse_meaning":"two"}')
