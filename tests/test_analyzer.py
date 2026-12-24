import unittest
from miranda_qr_guard.analyzer import analyze
class T(unittest.TestCase):
    def codes(self,r): return {e["code"] for e in r["evidence"]}
    def test_official_low(self):
        r=analyze("https://www.gov.br/pt-br"); self.assertLess(r["risk"],15); self.assertIn("official_domain",self.codes(r)); self.assertFalse(r["opened_link"])
    def test_brand_fake_high(self):
        r=analyze("http://gov.br-pix-verificar-login.exemplo.com/entrar"); self.assertGreaterEqual(r["risk"],70)
        self.assertTrue({"brand_impersonation","login_lure","http"}<=self.codes(r))
    def test_ip_download(self):
        r=analyze("http://192.0.2.10/app.apk"); self.assertTrue({"ip_host","download"}<=self.codes(r))
    def test_shortener(self):
        r=analyze("https://bit.ly/exemplo"); self.assertIn("shortener",self.codes(r))
    def test_punycode(self):
        r=analyze("https://xn--80ak6aa92e.com/login"); self.assertIn("punycode",self.codes(r))
    def test_at_trick(self):
        r=analyze("https://instagram.com@evil.example/login"); self.assertIn("userinfo_at",self.codes(r))
    def test_dangerous_scheme(self):
        r=analyze("javascript:alert(1)"); self.assertGreaterEqual(r["risk"],70)
    def test_wifi(self):
        r=analyze("WIFI:T:WPA;S:Loja;P:segredo;;"); self.assertEqual(r["kind"],"wifi"); self.assertIn("wifi_password",self.codes(r))
    def test_pix_payload(self):
        sub="0014BR.GOV.BCB.PIX0119exemplo@exemplo.com"
        payload=f"00020126{len(sub):02d}{sub}520400005303986540510.005802BR5913FULANO DE TAL6009SAO PAULO62070503***6304ABCD"
        r=analyze(payload); self.assertEqual(r["kind"],"pix copia e cola"); self.assertEqual(r["parts"]["recebedor_campo_59"],"FULANO DE TAL")
    def test_empty(self): self.assertEqual(analyze("")["risk"],0)
    def test_bare_domain(self):
        r=analyze("nubank-seguro-login.example.com/entrar"); self.assertEqual(r["kind"],"url"); self.assertGreater(r["risk"],40)
if __name__=="__main__": unittest.main()
