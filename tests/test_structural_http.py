"""Real localhost HTTP integration tests for the structural workbench."""
from contextlib import contextmanager
from http.client import HTTPConnection
import json
from threading import Thread
from http.server import ThreadingHTTPServer
import unittest

from balance.structural_web_app import Handler, EXAMPLES, ROOT, GATE

@contextmanager
def running_server():
    with ThreadingHTTPServer(("127.0.0.1",0),Handler) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            thread.join(timeout=3)


def http(port,method,path,body=None,headers=None):
    conn=HTTPConnection("127.0.0.1",port,timeout=8)
    try:
        conn.request(method,path,body=body,headers=headers or {})
        r=conn.getresponse()
        return r.status, dict(r.getheaders()), r.read()
    finally:
        conn.close()


class WorkbenchHTTPTests(unittest.TestCase):
    def test_static_files_mime_csp_and_examples(self):
        with running_server() as port:
            for route,part in [("/","text/html"),("/app.js","javascript"),
                               ("/style.css","text/css")]:
                status,head,body=http(port,"GET",route)
                self.assertEqual(status,200)
                self.assertIn(part,head["Content-Type"])
                self.assertEqual(int(head["Content-Length"]),len(body))
                self.assertIn("default-src 'none'",head["Content-Security-Policy"])
            for mode in EXAMPLES:
                status,head,body=http(port,"GET","/example/"+mode)
                self.assertEqual(status,200)
                self.assertEqual(json.loads(body)["mode"],mode)
            self.assertEqual(http(port,"GET","/example/unlisted")[0],404)
            self.assertEqual(http(port,"GET","/foo")[0],404)

    def test_http_scenario_and_parity_work(self):
        with running_server() as port:
            for mode in ("scenario","parity","full_parity","speed_policy","progression","explain","automation_concepts","layer_concepts","prestige_curves","export_package","dependencies","checkpoint_windows","compare_sparse_windows","review_design","sparse_portfolio","marginal_audit","currency_flow","source_gaps","source_checkpoints","source_automation","original_resets","reset_design","rate_recovery","automation_stages"):
                with self.subTest(mode=mode):
                    specification=json.loads((ROOT/"balance/examples"/EXAMPLES[mode]).read_text(encoding="utf-8"))
                    body=json.dumps({"mode":mode,"specification":specification}).encode("utf-8")
                    status,head,result=http(port,"POST","/evaluate",body,
                                             {"Content-Type":"application/json",
                                              "Origin":f"http://127.0.0.1:{port}"})
                    self.assertEqual(status,200,result[:500])
                    obj=json.loads(result)
                    self.assertEqual(obj["mode"],mode)
                    self.assertFalse(obj["automatic_balance_ready"])
                    self.assertFalse(obj["original_game_parity_verified"])
                    if mode=="parity":self.assertTrue(obj["result"]["all_prefixes_match"])

    def test_request_validation_and_resource_limits(self):
        with running_server() as port:
            payload=b'{"mode":"scenario","specification":{}}'
            cases=[
                ({ "Origin":"https://example.net","Content-Type":"application/json"},403),
                ({ "Content-Type":"text/plain"},415),
                ({ "Content-Type":"application/json","Content-Length":"262145"},413),
            ]
            for headers,expected in cases:
                with self.subTest(expected=expected):
                    self.assertEqual(http(port,"POST","/evaluate",payload,headers)[0],expected)
            for content in (b"not JSON",b'{"mode":"nonexistent","specification":{}}'):
                self.assertEqual(http(port,"POST","/evaluate",content,
                                  {"Content-Type":"application/json"})[0],400)
            example=json.loads((ROOT/"balance/examples"/EXAMPLES["scenario"]).read_text(encoding="utf-8"))
            example["duration"]="100000000000"
            too_long=json.dumps({"mode":"scenario","specification":example}).encode("utf-8")
            self.assertEqual(http(port,"POST","/evaluate",too_long,
                                  {"Content-Type":"application/json"})[0],400)
            self.assertEqual(http(port,"POST","/bad",payload,
                                  {"Content-Type":"application/json"})[0],404)

    def test_busy_gate_is_explicit_not_silent(self):
        with running_server() as port:
            held=[]
            try:
                self.assertTrue(GATE.acquire(blocking=False));held.append(1)
                self.assertTrue(GATE.acquire(blocking=False));held.append(1)
                payload=b'{"mode":"scenario","specification":{}}'
                status,head,data=http(port,"POST","/evaluate",payload,
                                      {"Content-Type":"application/json"})
                self.assertEqual(status,429)
                self.assertIn(b"concurrent",data)
            finally:
                for _ in held:GATE.release()

if __name__=="__main__":unittest.main()
