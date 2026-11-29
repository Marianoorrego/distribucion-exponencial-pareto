"""
Servidor web local en Python para visualizar y ejecutar los modelos de
Distribución Exponencial y Distribución de Pareto (UTP 2026).

Solo utiliza la biblioteca estándar de Python (no requiere instalar paquetes).
Uso:
    python servidor.py
"""

import argparse
import json
import os
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import modelo_estadistico as mod

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_HTML = os.path.join(BASE_DIR, "index.html")
CODIGO_PY = os.path.join(BASE_DIR, "modelo_estadistico.py")


class EstadisticaHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Salida limpia en consola
        pass

    def _send_json(self, data: dict, status: int = 200):
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def _send_html(self, filepath: str):
        with open(filepath, "rb") as f:
            raw = f.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        def get_float(key, default):
            try:
                return float(qs.get(key, [default])[0])
            except (ValueError, TypeError):
                return default

        def get_int(key, default):
            try:
                return int(qs.get(key, [default])[0])
            except (ValueError, TypeError):
                return default

        if path in ("/", "/index.html"):
            return self._send_html(INDEX_HTML)

        if path == "/api/exponencial":
            res = mod.analizar_exponencial(
                media=get_float("media", 10.0),
                x_menor=get_float("x_menor", 5.0),
                x_mayor=get_float("x_mayor", 15.0),
                s_esperado=get_float("s_esperado", 10.0),
                n_sim=get_int("n_sim", 1000),
            )
            return self._send_json(res)

        if path == "/api/pareto":
            res = mod.analizar_pareto(
                xm=get_float("xm", 10.0),
                alpha=get_float("alpha", 2.5),
                umbral=get_float("umbral", 20.0),
                percentil=get_float("percentil", 0.95),
                n_sim=get_int("n_sim", 1000),
            )
            return self._send_json(res)

        if path == "/api/comparar":
            res = mod.comparar_colas_misma_media(
                media=get_float("media", 2.0),
                xm=get_float("xm", 1.0),
            )
            return self._send_json(res)

        if path == "/api/codigo":
            with open(CODIGO_PY, "r", encoding="utf-8") as f:
                code_text = f.read()
            return self._send_json({"archivo": "modelo_estadistico.py", "codigo": code_text})

        self._send_json({"error": "Ruta no encontrada"}, status=404)

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/estimar":
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8")
            try:
                body = json.loads(raw)
                datos = body.get("datos", [])
                res = mod.estimar_pareto_mle(datos)
                return self._send_json(res)
            except Exception as e:
                return self._send_json({"error": f"Datos inválidos: {e}"}, status=400)
        self._send_json({"error": "Ruta no encontrada"}, status=404)


def main():
    parser = argparse.ArgumentParser(description="Mini app web · Distribución Exponencial y Pareto")
    parser.add_argument("--port", type=int, default=8050, help="Puerto local (por defecto 8050)")
    parser.add_argument("--no-browser", action="store_true", help="No abrir navegador automáticamente")
    args = parser.parse_args()

    url = f"http://127.0.0.1:{args.port}"
    server = ThreadingHTTPServer(("127.0.0.1", args.port), EstadisticaHandler)
    print(f"Servidor activo en {url}  (Ctrl+C para detener)")

    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
        server.server_close()


if __name__ == "__main__":
    main()
