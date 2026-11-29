import json
import os
import sys
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import modelo_estadistico as mod


def _get_float(qs, key, default):
    try:
        return float(qs.get(key, [default])[0])
    except (ValueError, TypeError):
        return default


def _get_int(qs, key, default):
    try:
        return int(qs.get(key, [default])[0])
    except (ValueError, TypeError):
        return default


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        qs = parse_qs(urlparse(self.path).query)
        res = mod.analizar_exponencial(
            media=_get_float(qs, "media", 10.0),
            x_menor=_get_float(qs, "x_menor", 5.0),
            x_mayor=_get_float(qs, "x_mayor", 15.0),
            s_esperado=_get_float(qs, "s_esperado", 10.0),
            n_sim=_get_int(qs, "n_sim", 1000),
        )
        payload = json.dumps(res, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)
