import json,unittest
from unittest.mock import patch,MagicMock
import tutor
class Tutor(unittest.TestCase):
    def test_history_and_context(self):
        h=tutor.history_from([{"role":"user","content":"Practice with me"},{"role":"assistant","content":"Your turn."}])
        messages=tutor.messages_for("LUK 5:5","at your word","I'll do it.","dialogue",h)
        self.assertIn("at your word",messages[0]["content"])
        self.assertEqual([m["role"] for m in messages],["system","user","assistant","user"])
        for malformed in ([{"role":"system","content":"secret"}], [{"role":"system","content":"secret"},{"role":"assistant","content":"x"}],"bad"):
            with self.assertRaises(ValueError):tutor.history_from(malformed)
        with self.assertRaises(ValueError):tutor.messages_for("ref","text","q",[] ,[])
    def test_quiz_prompt_limits_each_turn_to_one_task(self):
        prompt=tutor.messages_for("MAT 1:22","that it might be fulfilled","Start","quiz",[])[0]["content"]
        self.assertIn("只要求完成一个动作",prompt)
        self.assertIn("不复述整节经文",prompt)
        self.assertIn("不要求另写几句解释理由",prompt)
        self.assertIn("先不公布答案",prompt)
    def test_cloud_request_uses_server_key_and_never_browser_data(self):
        opener=MagicMock();response=opener.open.return_value.__enter__.return_value
        response.read.return_value=json.dumps({"choices":[{"message":{"content":"Your answer is natural."}}]}).encode()
        with patch.object(tutor,"CLOUD",True),patch.object(tutor,"DEEPSEEK_BASE","https://api.deepseek.com"),patch.object(tutor,"DEEPSEEK_KEY","dummy-test-only"),patch.object(tutor,"MODEL","test-model"),patch("urllib.request.build_opener",return_value=opener):
            self.assertEqual(tutor.ask("MAT 1:19","put her away","What does it mean?","explain",[]),"Your answer is natural.")
        req=opener.open.call_args.args[0];body=json.loads(req.data)
        self.assertEqual(req.get_header("Authorization"),"Bearer dummy-test-only")
        self.assertEqual(req.full_url,"https://api.deepseek.com/chat/completions")
        self.assertNotIn("dummy-test-only",req.data.decode())
        self.assertEqual(body["messages"][-1]["content"],"What does it mean?")
        self.assertEqual(body["max_tokens"],1000)

    def test_structured_json_mode(self):
        opener=MagicMock()
        opener.open.return_value.__enter__.return_value.read.return_value=json.dumps({"choices":[{"message":{"content":"{}"}}]}).encode()
        with patch.object(tutor,"CLOUD",True),patch.object(tutor,"DEEPSEEK_BASE","https://api.deepseek.com"),patch.object(tutor,"DEEPSEEK_KEY","test"),patch("urllib.request.build_opener",return_value=opener):
            self.assertEqual(tutor.complete([{"role":"system","content":"JSON"}],structured=True),"{}")
        self.assertEqual(json.loads(opener.open.call_args.args[0].data)["response_format"],{"type":"json_object"})
