"""Local-only browser UI for the existing bounded growth design engine.

Launch: python -m balance.web_app
No remote host binding, persistence, external APIs or source-game certificate.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import argparse
import json
from decimal import Decimal

from .integrated_design import integrated_design_report
from .grid import apply_candidate

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "web/growth-designer/index.html"
JS = ROOT / "web/growth-designer/app.js"
EXAMPLE_CONFIG = ROOT / "balance/examples/five-cycle-economy.json"
EXAMPLE_SPEC = ROOT / "balance/examples/integrated-five-cycle-design.json"
MAX_BYTES = 256 * 1024


def _encode(value):
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError("Unexpected JSON value")


def handle_design(payload):
    """Pure request adapter: no writes, no implicit approval."""
    if not isinstance(payload, dict) or set(payload) != {"economy", "specification", "verify_half_step"}:
        raise ValueError("Expected economy, specification and verify_half_step")
    if type(payload["verify_half_step"]) is not bool:
        raise ValueError("verify_half_step must be boolean")
    config = payload["economy"]
    specification = payload["specification"]
    if not isinstance(config, dict):
        raise ValueError("Economy must be a JSON object")
    report = integrated_design_report(config, specification,
                                      verify_half_step=payload["verify_half_step"])
    chosen = report["selected_economy_parameters"]
    return {
        "report": report,
        "qualified_economy": apply_candidate(config, chosen) if chosen is not None else None,
        "source_game_verified": False,
        "automatic_balance_ready": False,
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, media="application/json; charset=utf-8"):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", media)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                         "connect-src 'self'; img-src 'self' data:; base-uri 'none'; "
                         "form-action 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)

    def _json(self, code, payload):
        self._send(code, json.dumps(payload, default=_encode, ensure_ascii=False))

    def do_GET(self):
        if self.path == "/":
            self._send(200, HTML.read_text(encoding="utf-8"), "text/html; charset=utf-8")
        elif self.path == "/app.js":
            self._send(200, JS.read_text(encoding="utf-8"), "text/javascript; charset=utf-8")
        elif self.path == "/api/example":
            self._json(200, {
                "economy": json.loads(EXAMPLE_CONFIG.read_text(encoding="utf-8")),
                "specification": json.loads(EXAMPLE_SPEC.read_text(encoding="utf-8")),
                "note": "Synthetic economy, not original-game source observations",
            })
        elif self.path == "/api/health":
            self._json(200, {"status": "ok", "local_only": True})
        else:
            self._json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/api/design":
            self._json(404, {"error": "Not found"})
            return
        # Prevent cross-origin sites from inducing a localhost-only calculation.
        origin = self.headers.get("Origin")
        expected = f"http://127.0.0.1:{self.server.server_port}"
        expected_localhost = f"http://localhost:{self.server.server_port}"
        if origin is not None and origin not in (expected, expected_localhost):
            self._json(403, {"error": "Cross-origin requests are not accepted"})
            return
        if self.headers.get("Content-Type", "").split(";")[0].strip().lower() != "application/json":
            self._json(415, {"error": "Expected application/json"})
            return
        length = self.headers.get("Content-Length", "")
        if not length.isdigit() or not 0 < int(length) <= MAX_BYTES:
            self._json(413, {"error": "Payload must be 1 to 262144 bytes"})
            return
        try:
            data = self.rfile.read(int(length))
            request = json.loads(data.decode("utf-8"), parse_float=Decimal)
            self._json(200, handle_design(request))
        except (ValueError, KeyError, TypeError, ZeroDivisionError, ArithmeticError) as exc:
            self._json(400, {"error": str(exc)})
        except UnicodeDecodeError:
            self._json(400, {"error": "Payload must be UTF-8"})

    def log_message(self, format, *args):
        # Only loopback requests are accepted by the bound socket.
        super().log_message(format, *args)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Local-only growth designer UI")
    parser.add_argument("--port", type=int, default=8765)
    options = parser.parse_args(argv)
    if not 0 <= options.port <= 65535:
        parser.error("Port must be 0..65535")
    with ThreadingHTTPServer(("127.0.0.1", options.port), Handler) as server:
        print(f"Local growth designer: http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
