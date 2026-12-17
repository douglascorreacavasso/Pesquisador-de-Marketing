import os,unittest
from app.coleta_v25 import collect_page
@unittest.skipUnless(os.environ.get("PM_REAL_WEB")=="1","Ensaio público não solicitado.")
class RealWeb(unittest.TestCase):
    def test_public_example(self):
        d=collect_page("https://example.com/",True,False)
        self.assertIn("Example Domain",d["title"])
        self.assertEqual(d["full_text"],"")
        self.assertEqual(d["collection"]["robots"],"allowed")
