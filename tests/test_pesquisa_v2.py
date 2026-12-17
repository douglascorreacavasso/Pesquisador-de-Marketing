import unittest
from app.pesquisa_v2 import pesquisar,consultas,normalizar
class TestPesquisaV2(unittest.TestCase):
 def test_contract(self):
  def transport(p):
   self.assertEqual(p["acao"],"pesquisa_rapida");self.assertEqual(p["alvo"],"produto teste");self.assertIn("imagem",p["quero"])
   return {"pesquisa_id":7,"achados":[{"url":"https://example.org/post","titulo":"Produto","tipo":"imagem"},{"url":"file:///x"}]}
  r=pesquisar(" produto  teste ",transport=transport)
  self.assertEqual(r["pesquisa_id"],7);self.assertEqual(len(r["achados"]),1);self.assertEqual(r["estado"],"descoberta_nao_verificada")
 def test_queries(self):
  self.assertIn("site%3Ainstagram.com",consultas("fone")["Instagram"]);self.assertIn("udm=2",consultas("fone")["Google Imagens"])
 def test_bad_response(self):
  with self.assertRaises(ValueError):normalizar({"error":"offline"})
