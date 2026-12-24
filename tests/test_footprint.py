import unittest
from miranda_qr_guard.footprint import audit_footprint, normalize_username

class T(unittest.TestCase):
    def test_requires_consent(self):
        with self.assertRaises(PermissionError):
            audit_footprint("mirandadeveloper")
        with self.assertRaises(PermissionError):
            audit_footprint("mirandadeveloper", consent=False)

    def test_links_only_no_scraping(self):
        r = audit_footprint("@mirandadeveloper", consent=True)
        self.assertEqual(r["username"], "mirandadeveloper")
        self.assertFalse(r["scraping"])
        self.assertFalse(r["fetched_platforms"])
        self.assertGreaterEqual(len(r["links"]), 15)
        urls = [x["url"] for x in r["links"]]
        self.assertIn("https://github.com/mirandadeveloper", urls)
        self.assertIn("https://www.instagram.com/mirandadeveloper/", urls)
        self.assertTrue(all(x["checked_by_app"] is False for x in r["links"]))
        self.assertTrue(all(u.startswith("https://") for u in urls))

    def test_checklist_and_answers(self):
        r = audit_footprint("allan_dev", consent=True, answers={"senha_2fa": True})
        self.assertEqual(r["summary"]["checklist_done"], 1)
        self.assertEqual(r["summary"]["checklist_remaining"], r["summary"]["checklist_total"] - 1)
        self.assertTrue(any(i["id"] == "senha_2fa" and i["done"] for i in r["checklist"]))

    def test_rejects_sensitive_or_invalid(self):
        for bad in ["", "a b", "user@example.com", "https://x.com/user", "12345678901"]:
            with self.assertRaises(ValueError):
                normalize_username(bad)

if __name__ == "__main__":
    unittest.main()
