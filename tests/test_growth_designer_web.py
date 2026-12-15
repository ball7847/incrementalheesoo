"""Real loopback HTTP regression for the local growth designer UI."""
import http.client
import json
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer

from balance.web_app import Handler, handle_design, MAX_BYTES

ROOT = Path(__file__).resolve().parents[1]


class LocalGrowthDesignerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def request(self, method, path, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=15)
        try:
            conn.request(method, path, body=body, headers=headers or {})
            response = conn.getresponse()
            return response.status, dict(response.getheaders()), response.read().decode("utf-8")
        finally:
            conn.close()

    def example(self):
        code, _, body = self.request("GET", "/api/example")
        self.assertEqual(code, 200)
        return json.loads(body)

    def test_web_app_routes_are_real_and_script_is_loaded(self):
        code, headers, body = self.request("GET", "/")
        self.assertEqual(code, 200)
        self.assertIn('src="/app.js"', body)
        self.assertIn("성장구조 설계 실험실", body)
        self.assertIn("default-src 'none'", headers["Content-Security-Policy"])
        code, headers, javascript = self.request("GET", "/app.js")
        self.assertEqual(code, 200)
        self.assertIn("text/javascript", headers["Content-Type"])
        self.assertIn('fetch("/api/design"', javascript)
        self.assertNotIn("eval(", javascript)
        self.assertNotIn("innerHTML", javascript)
        code, _, body = self.request("GET", "/api/health")
        self.assertEqual(code, 200)
        self.assertTrue(json.loads(body)["local_only"])
        code, _, _ = self.request("GET", "/not-found")
        self.assertEqual(code, 404)

    def test_example_integrates_engine_and_qualified_export(self):
        example = self.example()
        self.assertIn("Synthetic", example["note"])
        payload = {"economy": example["economy"],
                   "specification": example["specification"],
                   "verify_half_step": True}
        code, _, body = self.request("POST", "/api/design",
                                      body=json.dumps(payload),
                                      headers={"Content-Type": "application/json"})
        self.assertEqual(code, 200, body)
        data = json.loads(body)
        self.assertEqual(data["report"]["status"], "qualified_candidate_audited")
        self.assertIsNotNone(data["qualified_economy"])
        self.assertEqual(data["report"]["cycle_audit"]["requested_reset_count"], 5)
        self.assertFalse(data["source_game_verified"])
        self.assertFalse(data["automatic_balance_ready"])

    def test_no_candidate_never_exports_false_solution(self):
        example = self.example()
        example["specification"]["goals"] = {"prestige:ascend#1": "1"}
        example["specification"]["relative_tolerance"] = "0"
        result = handle_design({
            "economy": example["economy"],
            "specification": example["specification"],
            "verify_half_step": False,
        })
        self.assertEqual(result["report"]["status"], "no_qualified_candidate")
        self.assertIsNone(result["qualified_economy"])

    def test_bad_json_bad_shape_and_invalid_spec_return_client_errors(self):
        for body in ('{bad}', '{}', json.dumps({"economy": {}, "specification": {}, "verify_half_step": "yes"})):
            code, _, output = self.request("POST", "/api/design",
                                           body=body,
                                           headers={"Content-Type": "application/json"})
            self.assertEqual(code, 400, output)
            self.assertIn("error", json.loads(output))
        example = self.example()
        example["specification"]["cycle_audit"]["count"] = 9
        payload = json.dumps({"economy": example["economy"],
                              "specification": example["specification"],
                              "verify_half_step": False})
        code, _, body = self.request("POST", "/api/design", body=payload,
                                      headers={"Content-Type": "application/json"})
        self.assertEqual(code, 400, body)

    def test_content_origin_and_size_restrictions(self):
        code, _, _ = self.request("POST", "/api/design", body="{}",
                                  headers={"Content-Type": "text/plain"})
        self.assertEqual(code, 415)
        code, _, _ = self.request("POST", "/api/design", body="{}",
                                  headers={"Content-Type": "application/json",
                                           "Origin": "https://untrusted.example"})
        self.assertEqual(code, 403)
        code, _, _ = self.request("POST", "/api/design", body="",
                                  headers={"Content-Type": "application/json"})
        self.assertEqual(code, 413)
        code, _, _ = self.request("POST", "/api/design", body="{}",
                                  headers={"Content-Type": "application/json",
                                           "Content-Length": str(MAX_BYTES + 1)})
        self.assertEqual(code, 413)

    def test_input_type_is_explicit_and_zero_persistence(self):
        with self.assertRaises(ValueError):
            handle_design({"economy": {}, "specification": {}, "verify_half_step": 1})
        self.assertFalse((ROOT / "web/growth-designer/data.json").exists())


if __name__ == "__main__":
    unittest.main()
