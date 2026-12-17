import unittest
from app.bancada import montar
from app.receitas import pesquisar
class TestBancada(unittest.TestCase):
    def test_formulario(self):
        p=montar({"id":"p","revisao":"r1","nome":"Copo","cta":"Conheça"},"300 ml\n\nVidro",[{"url":"https://example.org/a","tecnicas":["faq"]}])
        self.assertEqual(p["produto"]["fatos"],["300 ml","Vidro"])
        self.assertEqual(pesquisar(p)["receitas"][0]["id"],"faq")
    def test_sem_fatos(self):
        with self.assertRaises(ValueError):montar({"id":"p","revisao":"r","nome":"Copo","cta":"Veja"},"",[])
