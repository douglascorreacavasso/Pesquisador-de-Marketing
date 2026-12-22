import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from app.rede import Rede
from app.selecao_receitas import LaboratorioReceitas
from app.receitas import pesquisar
from scripts.prova_receitas_contextuais import fixture

class LaboratorioTest(unittest.TestCase):
    def setUp(self):
        t=TemporaryDirectory();self.addCleanup(t.cleanup);self.p=Path(t.name)
        self.r=Rede(self.p,"pesquisador-marketing");self.lab=LaboratorioReceitas(self.r)

    def test_sem_feedback_sem_aprendizado_e_travas_permanecem(self):
        for obj,rec in (("condicao","oferta"),("comparar","comparacao")):
            d,_=fixture("teste",obj,2);a=pesquisar(d)
            r=self.lab.sugerir(d,"teste")
            self.assertEqual([x['id'] for x in r['ordem_experimental']],r['ordem_regra'])
            self.assertIn(rec,r['excluidas'])
            with self.assertRaises(ValueError):self.lab.observar(d,rec,"teste")
            self.assertEqual(pesquisar(d),a)
        self.assertEqual(self.r.resumo()["experiencias"],0)

    def test_feedback_nativo_grupos_distintos_e_sigilo(self):
        for g in ("uma","outra"):
            d,_=fixture(g,"duvidas",1)
            e=self.lab.observar(d,"educativo",g,g)
            self.assertEqual(e,self.lab.observar(d,"educativo",g,g))
            self.assertTrue(self.r.avaliar(e,1))
            self.assertFalse(self.r.avaliar(e,1))
        w,_=fixture("nova","duvidas",1)
        x=self.lab.sugerir(w)
        edu=next(r for r in x['ordem_experimental'] if r['id']=="educativo")
        self.assertEqual(edu['apoio_de_grupos'],2)
        self.assertGreater(edu['nota_experimental'],edu['regra'])
        ee=next(r for r in self.lab.sugerir(w,"uma")['ordem_experimental'] if r['id']=="educativo")
        self.assertEqual(ee['apoio_de_grupos'],1)
        self.assertAlmostEqual(ee['nota_experimental'],ee['regra'])
        whole=self.r.path.read_bytes()
        self.assertNotIn(b"invalid",whole)
        self.assertNotIn(b"Ficha cont",whole)
        self.assertNotIn(b"Conhecimento privado",whole)
        self.assertEqual(len(self.r.pacote()['experiences']),2)

    def test_cli_e_researchpack_inalterado(self):
        d,_=fixture("amostra","mostrar",0); p=self.p/"in.json";p.write_text(json.dumps(d),encoding="utf-8")
        env=dict(os.environ,ESPECIALISTA_DADOS=str(self.p/"cli"))
        def do(*args):
            a=subprocess.run([sys.executable,"-m","app",*map(str,args)],env=env,capture_output=True,text=True,check=True)
            return json.loads(a.stdout)
        a=do("--entrada",p); r=do("--entrada",p,"--triagem-receitas")
        self.assertEqual(a['tipo'],'ResearchPack')
        self.assertEqual(r['schema'],'marketron-selecao-receitas/1')
        self.assertEqual(pesquisar(d)['pack_id'],a['pack_id'])
        eid=do("--entrada",p,"--observar-receita","demonstracao","--grupo-receita","bancada","--chamada-id","teste")
        self.assertTrue(do("--avaliar",eid['experiencia_id'],"1")['nova_avaliacao'])
        self.assertEqual(json.loads(p.read_text(encoding="utf-8")),d)

if __name__=="__main__":unittest.main()
