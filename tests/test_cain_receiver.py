import json,os,tempfile,unittest,sqlite3,copy
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from app.__main__ import processar_real, NAMESPACE
from app.motor import processar
from app.cain_receiver import digest,feedback

class CAIN(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.env=patch.dict(os.environ,{'ESPECIALISTA_DADOS':self.tmp.name});self.env.start()
 def tearDown(self):self.env.stop();self.tmp.cleanup()
 def test_new_variant_and_feedback(self):
  d=pedido();text=json.dumps(d,ensure_ascii=False);base=processar(text);r=processar_real(text)
  self.assertIn('cain24',r)
  self.assertGreater(len(r['cain24']['proposals']),0)
  self.assertEqual(r['estado'] if 'estado' in r else 'hipotese',base['estado'] if 'estado' in base else 'hipotese')
  self.assertEqual(r['pack_id'],digest({k:v for k,v in r.items() if k!='pack_id'}))
  verificar(self,base,r,d)
  prop=r['cain24']['proposals'][0];dbfile=Path(self.tmp.name)/NAMESPACE/'cain24'/'experience.sqlite'
  self.assertFalse((dbfile.parent.parent/'rede-especializada.sqlite').exists())
  self.assertEqual(feedback(NAMESPACE,prop['receipt'],True)['eventos'],1)
  with self.assertRaises(ValueError):feedback(NAMESPACE,prop['receipt'],False)
  with self.assertRaises(ValueError):feedback('other',prop['receipt'],True)
  again=processar_real(text);self.assertIn('cain24',again)
  with closing(sqlite3.connect(dbfile)) as db:
   self.assertEqual(db.execute('PRAGMA integrity_check').fetchone()[0],'ok')
   state=json.loads(db.execute('SELECT state FROM graphs').fetchone()[0])
   self.assertEqual(sum(x['acertos'] for x in state['arestas'].values()),1)
  with patch.dict(os.environ,{'CAIN_NODE':'node_missing_cain_qa'}):self.assertEqual(processar_real(text),base)
 def test_baseline_sufficient(self):
  d=pedido();adequado(d);text=json.dumps(d,ensure_ascii=False)
  self.assertEqual(processar_real(text),processar(text))
  self.assertFalse((Path(self.tmp.name)/NAMESPACE/'cain24').exists())

def pedido():
 return {'tipo':'pesquisa_estrategica','produto':{'id':'qa1','revisao':'r1','nome':'Caneca','fatos':['300 ml','Cor azul'],'cta':'Conheça'},'referencias':[{'url':'https://example.org/a','tecnicas':['faq','demonstração']},{'url':'https://example.org/b','tecnicas':['educativo']}]}
def adequado(d):
 d['referencias']=[{'url':'https://example.org/a','tecnicas':['faq']}]
def verificar(t,base,r,d):
 t.assertEqual(r['receitas'],base['receitas']);t.assertEqual(r['produto'],base['produto'])
 for p in r['cain24']['proposals']:
  t.assertNotIn(p['etapas'],[x['etapas'] for x in base['receitas']]);t.assertEqual(p['estado'],'hipotese')
  t.assertTrue(all(v in ['https://example.org/a','https://example.org/b'] for fs in p['fontes_componentes'].values() for v in fs))

if __name__=="__main__":unittest.main(verbosity=2)
