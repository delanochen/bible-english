"""Static application + optional Ollama proxy. No user records stored server-side."""
import json, os, re, threading, urllib.request, urllib.error
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

SITE = Path(__file__).parent / "site"
VERSES = json.loads((SITE / "verses.js").read_text().split("=", 1)[1].strip().rstrip(";"))
BASE = os.getenv("OLLAMA_BASE_URL", "").rstrip("/")
MODEL = os.getenv("OLLAMA_MODEL", "").strip()
AI = bool(BASE and MODEL)
LOCK = threading.BoundedSemaphore(1)

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE), **kwargs)

    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        super().end_headers()

    def send_json(self, value, status=200):
        raw = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if urlsplit(self.path).path == "/api/config":
            self.send_json({"ai": AI, "model": MODEL if AI else None})
        elif urlsplit(self.path).path == "/health":
            self.send_json({"ok": True})
        elif urlsplit(self.path).path.startswith("/api/"):
            self.send_json({"error": "Not found"}, 404)
        else:
            super().do_GET()

    def list_directory(self, path):
        self.send_error(404)

    def do_POST(self):
        if urlsplit(self.path).path != "/api/ask":
            return self.send_json({"error": "接口不存在"}, 404)
        if not AI:
            return self.send_json({"error": "本地 Ollama 尚未配置"}, 503)
        # No permissive CORS and no non-JSON submissions.
        if self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
            return self.send_json({"error": "请求格式错误"}, 415)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size < 1 or size > 8192:
                return self.send_json({"error": "问题过长"}, 413)
            payload = json.loads(self.rfile.read(size))
            question = payload.get("question")
            verse = payload.get("verse")
            if not isinstance(question, str) or not question.strip() or len(question) > 1500 or type(verse) is not int or not 1 <= verse <= 80:
                raise ValueError()
        except (ValueError, TypeError, AttributeError):
            return self.send_json({"error": "缺少有效问题或经文节号"}, 400)
        if not LOCK.acquire(blocking=False):
            return self.send_json({"error": "模型正在回答另一问题，请稍后重试"}, 429)
        try:
            request = urllib.request.Request(
                BASE + "/api/chat",
                data=json.dumps({"model": MODEL, "stream": False,
                    "messages": [{"role": "system", "content": "你是简体中文圣经英语老师。结合经文讲词义、语法、近义词区别和日常例句，保持简洁，清楚区分英语教学与信仰释义。不编造来源，不确定时说明。"},
                    {"role": "user", "content": f"Luke 1:{verse} (WEB): {VERSES[verse-1]['en']}\n问题：{question}"}],
                    "options": {"num_predict": 800, "temperature": 0.3}}).encode(),
                headers={"Content-Type":"application/json"}, method="POST")
            with urllib.request.urlopen(request, timeout=130) as response:
                result=json.loads(response.read(1024*1024))
            answer=result.get("message", {}).get("content", "").strip()
            if not answer:
                raise ValueError("empty response")
            self.send_json({"model": MODEL, "answer": answer})
        except (OSError, ValueError, urllib.error.URLError):
            self.send_json({"error":"无法从 Ollama 获得回答，请检查模型名称、服务地址和网络"}, 502)
        finally:
            LOCK.release()

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
