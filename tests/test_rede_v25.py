import unittest
from unittest.mock import patch
from pathlib import Path
from app.rede_publica_v25 import public_url,resolve,robots
from app.coleta_v25 import collect_page
from app.social_v25 import search_social
from app.downloads_v25 import command,permitted

class Network(unittest.TestCase):
    def test_urls(self):
        for u in ("http://example.org","https://user@host.org","https://example.org:8080","https://example.org/#x"):
            with self.assertRaises(ValueError): public_url(u)
        with self.assertRaises(ValueError): resolve("127.0.0.1")
    def test_robots(self):
        def transport(*args,**kwargs): return 200,{},b"User-agent: *\nDisallow: /private\nCrawl-delay: 3"
        r,d=robots("https://example.org/private",transport)
        self.assertFalse(r.can_fetch("PesquisadorMarketing/2.5","https://example.org/private"))
        self.assertEqual(d,3)
        with self.assertRaises(ValueError): robots("https://example.org",lambda *a,**k:(403,{},b""))
    def test_collection_gate(self):
        with self.assertRaises(ValueError): collect_page("https://example.org",False)
        with self.assertRaises(ValueError): collect_page("https://instagram.com",True)
    def test_social_gate(self):
        self.assertEqual(search_social("instagram","marketing",True)["state"],"unavailable")
        self.assertEqual(search_social("bluesky","marketing",True,lambda *a,**k:(403,{},b""))["state"],"unavailable")
        with self.assertRaises(ValueError): search_social("bluesky","marketing",False)
    def test_social_mapping(self):
        def transport(*a,**k): return 200,{},b'{"posts":[{"uri":"at://did:plc:abc/app.bsky.feed.post/key","record":{"text":"not stored"}}]}'
        d=search_social("bluesky","marketing",True,transport)
        self.assertEqual(d["results"][0]["rights"],"reference")
        self.assertNotIn("copy",d["results"][0])
    def test_download_gate(self):
        with self.assertRaises(ValueError): permitted("https://example.org",False,True)
        with patch.dict("os.environ",{"PM_MEDIA_ALLOWED_HOSTS":""}):
            with self.assertRaises(ValueError): permitted("https://example.org",True,True)
        for name in ("gallery-dl","yt-dlp"):
            c=command(name,name,"https://example.org/a",Path("temp"),2)
            self.assertIn("--",c)
            self.assertEqual(c[-1],"https://example.org/a")
