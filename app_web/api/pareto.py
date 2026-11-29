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
        res = mod.analizar_pareto(
            xm=_get_float(qs, "xm", 10.0),
            alpha=_get_float(qs, "alpha", 2.5),
            umbral=_get_float(qs, "umbral", 20.0),
            percentil=_get_float(qs, "percentil", 0.95),
            n_sim=_get_int(qs, "n_sim", 1000),
        )
        payload = json.dumps(res, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)
