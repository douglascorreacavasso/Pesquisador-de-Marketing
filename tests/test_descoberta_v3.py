import unittest,tempfile,threading,json
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
from PIL import Image,ImageDraw
from app.descoberta_v3 import pesquisar_searxng,extrair,comparar_fotos
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  self.send_response(200);self.send_header("Content-Type","application/json");self.end_headers()
  self.wfile.write(json.dumps({"results":[{"url":"https://example.org/p","title":"Produto","img_src":"https://example.org/a.jpg"},{"url":"https://example.org/p"},{"url":"file:///x"}]}).encode())
 def log_message(self,*args):pass
class TestIntegracaoV3(unittest.TestCase):
 def test_http_local(self):
  with HTTPServer(("127.0.0.1",0),Handler) as s:
   t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
   try:r=pesquisar_searxng("produto teste",categoria="images",porta=s.server_port)
   finally:s.shutdown();t.join()
  self.assertEqual(len(r["achados"]),1);self.assertEqual(r["achados"][0]["midia_url"],"https://example.org/a.jpg")
 def test_text_and_permission(self):
  h="<html><body><article><p>"+("O produto anunciado apresenta características verificáveis e detalhes comerciais. "*10)+"</p></article></body></html>"
  self.assertIn("produto",extrair(h,"https://example.org/p",texto_autorizado=True)["texto_principal"])
  self.assertIsNone(extrair(h,"https://example.org/p")["texto_principal"])
 def test_similarity(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);a=Image.new("RGB",(64,64),"white");ImageDraw.Draw(a).rectangle((8,8,28,44),fill="black");a.save(p/"a.png");a.save(p/"b.png");Image.new("RGB",(64,64),"white").save(p/"c.png")
   r=comparar_fotos(p/"a.png",[p/"c.png",p/"b.png"]);self.assertEqual(r[0]["distancia_phash"],0);self.assertGreater(r[1]["distancia_phash"],0)
