"""Ensaio de acesso público à API oficial, sem armazenamento nem credenciais."""
import os,unittest
from app.social_v25 import search_social
@unittest.skipUnless(os.environ.get("PM_REAL_SOCIAL")=="1","Ensaio de rede não solicitado.")
class Social(unittest.TestCase):
    def test_public_author_feed(self):
        r=search_social("bluesky","@bsky.app",True)
        self.assertEqual(r["state"],"ok",r)
        self.assertTrue(r["results"],r)
        self.assertTrue(all(x["url"].startswith("https://bsky.app/profile/") for x in r["results"]))
