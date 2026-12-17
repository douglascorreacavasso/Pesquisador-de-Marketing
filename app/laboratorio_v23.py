"""V2.3: missões, revisão de evidências, receita e referências de pesquisa.
Não envia imagens nem realiza coleta externa automaticamente.
"""
import json, uuid
from urllib.parse import urlencode, urlsplit
from .acervo_v21 import now, txt
from .receitas import pesquisar, TECNICAS

def discovery_links(query):
    q=txt(query,200)
    if len(q)<2: raise ValueError("Informe ao menos dois caracteres.")
    out=[]
    for name,domain in [("Web",""),("Instagram","instagram.com"),("Facebook","facebook.com"),("TikTok","tiktok.com"),("YouTube","youtube.com"),("Pinterest","pinterest.com")]:
        out.append({"source":name,"url":"https://www.google.com/search?"+urlencode({"q":("site:"+domain+" " if domain else "")+q}),"kind":"consulta manual"})
    out.extend([{"source":"Google Imagens","url":"https://www.google.com/search?"+urlencode({"q":q,"udm":2}),"kind":"consulta manual"},
        {"source":"Google Lens","url":"https://lens.google.com/","kind":"imagem: envio manual pelo operador"},
        {"source":"TinEye","url":"https://tineye.com/","kind":"imagem: envio manual pelo operador"},
        {"source":"Meta Ads Library","url":"https://www.facebook.com/ads/library/","kind":"biblioteca oficial"},
        {"source":"Google Ads Transparency","url":"https://adstransparency.google.com/","kind":"biblioteca oficial"},
        {"source":"TikTok Creative Center","url":"https://ads.tiktok.com/business/creativecenter/","kind":"biblioteca oficial"}])
    return out

class Missions:
    def __init__(self,store):
        self.store=store
        with store.transaction(write=True) as c:
            c.execute("CREATE TABLE IF NOT EXISTS pm_missions (id TEXT PRIMARY KEY, body TEXT NOT NULL)")
    def create(self,data):
        if not isinstance(data,dict): raise ValueError("Missão inválida.")
        objective=txt(data.get("objective"),500)
        p=data.get("product")
        if not objective or not isinstance(p,dict): raise ValueError("Objetivo e produto obrigatórios.")
        fields={k:txt(p.get(k),160) for k in ("id","revisao","nome","cta")}
        facts=p.get("fatos")
        if not all(fields.values()) or not isinstance(facts,list) or not 1<=len(facts)<=20 or any(not isinstance(f,str) or not f.strip() or len(f)>300 for f in facts):
            raise ValueError("Informe ID, revisão, nome, CTA e 1–20 fatos confirmados.")
        fields["fatos"]=[f.strip() for f in facts]
        d={"id":uuid.uuid4().hex,"objective":objective,"product":fields,"evidence_ids":[],"created_at":now(),"state":"draft"}
        with self.store.transaction(write=True) as c:
            c.execute("INSERT INTO pm_missions VALUES(?,?)",(d["id"],json.dumps(d,ensure_ascii=False)))
        return d
    def list(self):
        with self.store.transaction() as c:
            return [json.loads(x[0]) for x in c.execute("SELECT body FROM pm_missions ORDER BY rowid DESC")]
    def attach(self,id,ids):
        if not isinstance(ids,list) or len(ids)>500 or any(not isinstance(x,str) for x in ids): raise ValueError("Seleção inválida.")
        with self.store.transaction(write=True) as c:
            row=c.execute("SELECT body FROM pm_missions WHERE id=?",(id,)).fetchone()
            if not row: raise ValueError("Missão inexistente.")
            d=json.loads(row[0]); known={r[0] for r in c.execute("SELECT id FROM records")}
            if not set(ids)<=known: raise ValueError("Evidência inexistente.")
            d["evidence_ids"]=sorted(set(ids)); d["state"]="reviewing"
            c.execute("UPDATE pm_missions SET body=? WHERE id=?",(json.dumps(d,ensure_ascii=False),id))
        return d
    def recipes(self,id):
        with self.store.transaction() as c:
            row=c.execute("SELECT body FROM pm_missions WHERE id=?",(id,)).fetchone()
            if not row: raise ValueError("Missão inexistente.")
            d=json.loads(row[0])
            evidence=[json.loads(r[0]) for r in c.execute("SELECT body FROM records")]
        selected=[x for x in evidence if x["id"] in d["evidence_ids"]]
        refs=[{"url":x["url"],"tecnicas":x["reviewed_techniques"]} for x in selected if x.get("url") and x.get("reviewed_techniques")]
        if not refs: raise ValueError("Vincule ao menos uma evidência com técnica revisada pelo operador.")
        result=pesquisar({"tipo":"pesquisa_estrategica","produto":d["product"],"referencias":refs})
        result["mission_id"]=id
        result["objective"]=d["objective"]
        result["excluded_unreviewed"]=len(selected)-len(refs)
        return result
