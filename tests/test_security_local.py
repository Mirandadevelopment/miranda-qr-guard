"""Local-server hardening: Host/Origin/CSRF, body cap, headers."""
import os, tempfile
os.environ.setdefault("MIRANDA_QR_GUARD_HOME", tempfile.mkdtemp())

import http.client, json, threading, unittest

def call(port, method, path, body=None, headers=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    conn.request(method, path, body=body, headers=headers or {})
    r = conn.getresponse(); data = r.read(); hdrs = dict(r.getheaders()); conn.close()
    return r.status, hdrs, data

JSON = {"Content-Type": "application/json"}

from http.server import ThreadingHTTPServer
from miranda_qr_guard.webapp import H

class LocalSecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
    @classmethod
    def tearDownClass(cls): cls.srv.shutdown()

    def test_rebinding_host_rejected_on_read(self):
        s, _, _ = call(self.port, "GET", "/api/history", headers={"Host": "rebind.evil.example"})
        self.assertEqual(s, 403)
    def test_cross_site_origin_rejected_on_post(self):
        s, _, _ = call(self.port, "POST", "/api/analyze", json.dumps({"text": "x"}),
                       {**JSON, "Origin": "https://evil.example", "Sec-Fetch-Site": "cross-site"})
        self.assertEqual(s, 403)
    def test_form_content_type_rejected(self):
        s, _, _ = call(self.port, "POST", "/api/analyze", "text=x",
                       {"Content-Type": "application/x-www-form-urlencoded"})
        self.assertEqual(s, 415)
    def test_oversized_body_rejected(self):
        s, _, _ = call(self.port, "POST", "/api/analyze", json.dumps({"text": "x" * 70000}), JSON)
        self.assertEqual(s, 413)
    def test_delete_cross_site_rejected(self):
        s, _, _ = call(self.port, "DELETE", "/api/history",
                       headers={"Origin": "https://evil.example"})
        self.assertEqual(s, 403)
    def test_same_origin_ok_and_headers_present(self):
        s, h, _ = call(self.port, "POST", "/api/analyze", json.dumps({"text": "https://bit.ly/x"}),
                       {**JSON, "Origin": f"http://127.0.0.1:{self.port}", "Sec-Fetch-Site": "same-origin"})
        self.assertEqual(s, 200)
        self.assertEqual(h.get("X-Content-Type-Options"), "nosniff")
        self.assertIn("frame-ancestors 'none'", h.get("Content-Security-Policy", ""))
if __name__ == "__main__": unittest.main()
