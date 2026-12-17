import tempfile, unittest
from pathlib import Path
from app.acervo_v21 import Store
from app.laboratorio_v23 import Missions, discovery_links

class Workflow(unittest.TestCase):
    def test_close_and_reopen(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"acervo.db"
            s=Store(p)
            s.add([{"title":"A","url":"https://example.org/a"}])
            self.assertEqual(len(s.list()),1)
            s.patch(s.list()[0]["id"],{"favorite":True})
            self.assertTrue(s.list()[0]["favorite"])
            self.assertEqual(len(s.events()),2)
            p.unlink()
    def test_mission_review_and_recipe(self):
        with tempfile.TemporaryDirectory() as td:
            s=Store(Path(td)/"db")
            s.add([{"title":"A","url":"https://example.org/a","rights":"authorized","copy":"Compre hoje"}])
            id=s.list()[0]["id"]
            m=Missions(s)
            mission=m.create({"objective":"Investigar divulgação","product":{"id":"p1","revisao":"1","nome":"Produto fictício","cta":"Conheça","fatos":["Cor azul"]}})
            m.attach(mission["id"],[id,id])
            with self.assertRaises(ValueError): m.recipes(mission["id"])
            with self.assertRaises(ValueError): s.patch(id,{"reviewed_techniques":["inexistente"]})
            s.patch(id,{"reviewed_techniques":["oferta"]})
            p=m.recipes(mission["id"])
            self.assertEqual(p["receitas"][0]["tecnica"],"oferta")
            self.assertEqual(p["receitas"][0]["referencias_distintas"],1)
            self.assertEqual(p["produto"]["fatos"],["Cor azul"])
            s.patch(id,{"rights":"reference"})
            self.assertEqual(s.list()[0]["copy"],"")
            with self.assertRaises(ValueError): m.recipes(mission["id"])
            self.assertEqual(Missions(Store(s.path)).list()[0]["id"],mission["id"])
    def test_manual_links(self):
        rows=discovery_links("produto & teste")
        self.assertGreaterEqual(len(rows),10)
        self.assertTrue(any(x["source"]=="TinEye" for x in rows))
        self.assertTrue(all(x["url"].startswith("https://") for x in rows))
        with self.assertRaises(ValueError): discovery_links("")
