import base64, io, json, tempfile, threading, unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from unittest.mock import patch
from app.central_v22 import make_server, extract_post, compare, search
from app.acervo_v21 import Store

class Central(unittest.TestCase):
    def test_rights(self):
        html="<html><title>Campanha</title><p>Compre hoje</p><img src='/foto.png'></html>"
        d=extract_post(html,"https://example.org/post")
        self.assertEqual(d["full_text"],"")
        self.assertEqual(len(d["assets"]),1)
        with patch("app.central_v22.engines.extrair",return_value={"texto_principal":"Compre hoje"}):
            d=extract_post(html,"https://example.org/post",True)
        self.assertEqual(d["full_text"],"Compre hoje")
        self.assertEqual(d["method"],"Trafilatura + parser próprio")
    def test_search_mapping(self):
        with patch("app.central_v22.engines.pesquisar_searxng",return_value={"achados":[{"origem":"https://example.org","titulo":"Teste","trecho":"não armazenar"}]}):
            result=search("teste",8080,"general")
        self.assertEqual(result["results"][0]["rights"],"reference")
        self.assertNotIn("copy",result["results"][0])
    def test_visual(self):
        from PIL import Image
        f=io.BytesIO(); Image.new("RGB",(32,32),"blue").save(f,"PNG")
        encoded=base64.b64encode(f.getvalue()).decode()
        r=compare([encoded,encoded])
        self.assertEqual(r[0]["distancia_phash"],0)
        self.assertEqual(r[0]["indice"],2)
        with self.assertRaises(ValueError): compare([encoded])
    def test_http_and_persistence(self):
        with tempfile.TemporaryDirectory() as td:
            db=Path(td)/"acervo.db"; s=make_server(db,0)
            t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
            base=f"http://127.0.0.1:{s.server_port}"
            def call(path,data=None,token=""):
                req=Request(base+path,data=None if data is None else json.dumps(data).encode(),
                    headers={"Content-Type":"application/json","X-PM-Token":token})
                with urlopen(req,timeout=5) as response: return json.loads(response.read())
            try:
                token=call("/api/health")["csrf"]
                data={"records":[{"title":"Teste","url":"https://example.org"}]}
                with self.assertRaises(HTTPError) as ex: call("/api/import",data)
                self.assertEqual(ex.exception.code,403)
                self.assertEqual(call("/api/import",data,token)["added"],1)
                self.assertEqual(call("/api/import",data,token)["duplicates"],1)
                self.assertEqual(len(Store(db).list()),1)
                with urlopen(base,timeout=5) as response: self.assertIn(b"ACERVO REAL",response.read())
            finally: s.shutdown();s.server_close();t.join()
