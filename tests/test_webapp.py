import json, os, tempfile, threading, unittest, urllib.request
os.environ["MIRANDA_QR_GUARD_HOME"]=tempfile.mkdtemp()
from http.server import ThreadingHTTPServer
from miranda_qr_guard.webapp import H, stats
class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv=ThreadingHTTPServer(("127.0.0.1",0),H); cls.port=cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever,daemon=True).start()
    @classmethod
    def tearDownClass(cls): cls.srv.shutdown()
    def get(self,p):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{p}") as r: return r.status,r.read().decode()
    def test_home(self):
        s,b=self.get("/"); self.assertEqual(s,200); self.assertIn("QR Guard",b); self.assertIn("0.2.0",b); self.assertIn("pegada digital",b)
    def test_analyze_and_history(self):
        req=urllib.request.Request(f"http://127.0.0.1:{self.port}/api/analyze",data=json.dumps({"text":"https://bit.ly/x"}).encode(),headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req) as r: d=json.loads(r.read())
        self.assertFalse(d["opened_link"]); self.assertGreater(d["risk"],0)
        s,b=self.get("/api/history"); h=json.loads(b); self.assertGreaterEqual(h["stats"]["total"],1)
    def test_footprint_requires_consent(self):
        import urllib.error
        req=urllib.request.Request(f"http://127.0.0.1:{self.port}/api/footprint",data=json.dumps({"username":"mirandadeveloper","consent":False}).encode(),headers={"Content-Type":"application/json"})
        with self.assertRaises(urllib.error.HTTPError) as cm:
            urllib.request.urlopen(req)
        self.assertEqual(cm.exception.code,403)
        req=urllib.request.Request(f"http://127.0.0.1:{self.port}/api/footprint",data=json.dumps({"username":"mirandadeveloper","consent":True}).encode(),headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req) as r: d=json.loads(r.read())
        self.assertFalse(d["scraping"]); self.assertGreaterEqual(len(d["links"]),15)
    def test_stats(self):
        self.assertEqual(stats([{"risk":80,"at":"x"},{"risk":5,"at":"y"}])["buckets"]["alto"],1)
if __name__=="__main__": unittest.main()
