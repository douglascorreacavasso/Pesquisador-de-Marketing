"""Prova de integração: SearXNG local, Trafilatura e ImageHash.
Não baixa mídias nem executa pesquisa sem chamada explícita.
"""
import argparse, json, hashlib
from pathlib import Path
from urllib.parse import urlsplit, urlencode
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def safe_url(value):
    if not isinstance(value,str): return False
    try:
        p=urlsplit(value)
        return p.scheme in ("http","https") and bool(p.hostname) and not p.username and not p.password
    except ValueError: return False

def pesquisar_searxng(alvo, *, categoria="general", porta=8080, limite=30):
    alvo=" ".join(alvo.split())
    if not 2<=len(alvo)<=200 or categoria not in ("general","images","videos") or type(porta) is not int or not 1<=porta<=65535 or type(limite) is not int or not 1<=limite<=100:
        raise ValueError("Consulta, categoria, porta ou limite inválido")
    query=urlencode({"q":alvo,"format":"json","categories":categoria})
    req=Request(f"http://127.0.0.1:{porta}/search?{query}",headers={"Accept":"application/json"})
    with build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=45) as response:
        data=response.read(4*1024*1024+1)
    if len(data)>4*1024*1024: raise ValueError("Resposta excede 4 MiB")
    raw=json.loads(data)
    if not isinstance(raw,dict) or not isinstance(raw.get("results"),list): raise ValueError("Resposta SearXNG inválida")
    result=[];seen=set()
    for row in raw["results"]:
        if not isinstance(row,dict) or not safe_url(row.get("url")) or row["url"] in seen: continue
        seen.add(row["url"])
        result.append({"origem":row["url"],"titulo":row.get("title"),"trecho":row.get("content"),"midia_url":row.get("img_src") if safe_url(row.get("img_src")) else None,"categoria":categoria,"motor":row.get("engine"),"estado":"referencia_nao_verificada"})
        if len(result)>=limite: break
    return {"schema":"ResearchDiscovery/3","alvo":alvo,"categoria":categoria,"achados":result,"motores_indisponiveis":raw.get("unresponsive_engines",[]),"aviso":"Resultados do serviço local; não são postagens verificadas nem mídia baixada."}

def extrair(html, origem, *, texto_autorizado=False):
    from .colecao_v2 import coletar
    import trafilatura
    if len(html.encode("utf-8"))>8*1024*1024: raise ValueError("HTML excede limite")
    r=coletar(html,origem,texto_autorizado=texto_autorizado)
    r["texto_principal"]=trafilatura.extract(html,include_comments=False,include_tables=True) if texto_autorizado else None
    r["extrator"]="Trafilatura; revisão humana necessária"
    return r

def comparar_fotos(alvo, candidatos):
    import imagehash
    from PIL import Image,ImageOps
    def signature(path):
        with Image.open(path) as im:
            if im.width*im.height>20_000_000: raise ValueError("Imagem excede 20 MP")
            return imagehash.phash(ImageOps.exif_transpose(im).convert("RGB"))
    a=signature(alvo); rows=[]
    for p in candidatos:
        d=a-signature(p)
        rows.append({"arquivo":str(p),"distancia_phash":int(d),"similaridade_heuristica":round(1-d/64,4)})
    return sorted(rows,key=lambda x:x["distancia_phash"])

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="cmd",required=True)
    q=sub.add_parser("buscar");q.add_argument("alvo");q.add_argument("--categoria",default="general");q.add_argument("--porta",type=int,default=8080)
    e=sub.add_parser("extrair");e.add_argument("html",type=Path);e.add_argument("origem");e.add_argument("--texto-autorizado",action="store_true")
    f=sub.add_parser("comparar");f.add_argument("alvo");f.add_argument("candidatos",nargs="+")
    a=p.parse_args()
    if a.cmd=="buscar":r=pesquisar_searxng(a.alvo,categoria=a.categoria,porta=a.porta)
    elif a.cmd=="extrair":r=extrair(a.html.read_text(encoding="utf-8"),a.origem,texto_autorizado=a.texto_autorizado)
    else:r=comparar_fotos(a.alvo,a.candidatos)
    print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
