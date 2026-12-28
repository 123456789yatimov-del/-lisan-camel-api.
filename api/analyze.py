import json
import os
import re
from pathlib import Path
from http.server import BaseHTTPRequestHandler

# Vercel's function filesystem is read-only except /tmp. CAMeL Tools creates its default n# directory during import, so redirect HOME before importing the package.
os.environ["HOME"] = "/tmp"
os.environ.setdefault("CAMELTOOLS_DATA", str(Path(__file__).resolve().parent.parent / "camel_tools_data"))

from camel_tools.morphology.analyzer import Analyzer
from camel_tools.morphology.database import MorphologyDB
from camel_tools.tokenizers.word import simple_word_tokenize

_analyzer = None
_ARABIC_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]")

def get_analyzer():
    global _analyzer
    if _analyzer is None:
        db = MorphologyDB.builtin_db("calima-msa-r13", flags="a")
        _analyzer = Analyzer(db, backoff="NOAN_PROP", cache_size=2048)
    return _analyzer

def analyze_word(word):
    analyses = get_analyzer().analyze(word)
    results = []
    for item in analyses[:10]:
        results.append({
            "diacritized": item.get("diac"),
            "lemma": item.get("lex"),
            "root": item.get("root"),
            "part_of_speech": item.get("pos"),
            "pattern": item.get("pattern"),
            "gloss": item.get("gloss"),
            "stem": item.get("stem"),
            "prefix": item.get("prc3"),
            "suffix": item.get("enc0"),
            "features": item
        })
    return results

class handler(BaseHTTPRequestHandler):
    def _send(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS, GET")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._send(200, {"ok": True})

    def do_GET(self):
        if self.path.rstrip("/") in ("/api/analyze", "/api"):
            self._send(200, {
                "service": "LISAN CAMeL morphology API",
                "status": "ready",
                "database": "calima-msa-r13",
                "usage": "POST JSON: {\"text\": \"مكتوب\"}"
            })
        else:
            self._send(404, {"error": "Not found"})

    def do_POST(self):
        if self.path.rstrip("/") not in ("/api/analyze", "/api"):
            self._send(404, {"error": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 20000:
                self._send(400, {"error": "Request body must be between 1 and 20000 bytes"})
                return
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            text = str(data.get("text", data.get("word", ""))).strip()
            if not text or len(text) > 500:
                self._send(400, {"error": "Provide Arabic text up to 500 characters"})
                return
            if not _ARABIC_RE.search(text):
                self._send(400, {"error": "No Arabic text detected"})
                return
            tokens = simple_word_tokenize(text)
            output = []
            for token in tokens[:50]:
                if _ARABIC_RE.search(token):
                    output.append({
                        "word": token,
                        "analyses": analyze_word(token)
                    })
            self._send(200, {
                "ok": True,
                "engine": "CAMeL Tools",
                "database": "calima-msa-r13",
                "results": output
            })
        except Exception as exc:
            self._send(500, {
                "ok": False,
                "error": "Morphology analysis failed",
                "detail": str(exc)[:500]
            })

    def log_message(self, format, *args):
        return
