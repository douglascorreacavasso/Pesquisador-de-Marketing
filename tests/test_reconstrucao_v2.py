import unittest
from app.colecao_v2 import coletar
class TestV2(unittest.TestCase):
 def test_post(self):
  h='<article><img src="/a.png"><video src="/v.mp4"></video><p>Legenda completa</p><a href="https://shop.example/p">Comprar</a></article>'
  a=coletar(h,"https://example.org/post",texto_autorizado=True)
  self.assertIn("Legenda completa",a["texto_extraido"]); self.assertEqual(len(a["midias"]),2); self.assertIn("https://shop.example/p",a["links"])
  self.assertIsNone(coletar(h,"https://example.org/post")["texto_extraido"])
 def test_invalid(self):
  with self.assertRaises(ValueError): coletar("a","file:///tmp/x")
