import json
import os
import sys
from http.server import BaseHTTPRequestHandler

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import modelo_estadistico as mod


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        codigo_path = os.path.abspath(mod.__file__)
        with open(codigo_path, "r", encoding="utf-8") as f:
            code_text = f.read()
        payload = json.dumps(
            {"archivo": "modelo_estadistico.py", "codigo": code_text},
            ensure_ascii=False,
        ).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)
