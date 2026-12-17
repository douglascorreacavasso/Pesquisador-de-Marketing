import unittest
from app.receitas import pesquisar
class TestReceitas(unittest.TestCase):
    def pedido(self):
        return {"tipo":"pesquisa_estrategica","produto":{"id":"p1","revisao":"r1","nome":"Copo","fatos":["300 ml"],"cta":"Conheça"},
            "referencias":[{"url":"https://EXAMPLE.org/a?utm_source=x#top","tecnicas":["FAQ","demonstração"]},
                          {"url":"https://example.org/a","tecnicas":["faq"]},
                          {"url":"https://example.org/b","tecnicas":["faq"]}]}
    def test_receitas(self):
        p=pesquisar(self.pedido())
        self.assertEqual(p["receitas"][0]["id"],"faq")
        self.assertEqual(p["receitas"][0]["referencias_distintas"],2)
        self.assertEqual(p["receitas"][0]["estado"],"hipotese")
        self.assertEqual(p["produto"]["fatos"],["300 ml"])
        self.assertEqual(p["pack_id"],pesquisar(self.pedido())["pack_id"])
    def test_invalidos(self):
        for url in ("file:///a","https://user:secret@example.org"):
            d=self.pedido();d["referencias"][0]["url"]=url
            with self.assertRaises(ValueError):pesquisar(d)
        d=self.pedido();d["produto"]["fatos"]=[]
        with self.assertRaises(ValueError):pesquisar(d)
