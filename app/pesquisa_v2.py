"""Adaptador explícito do Pesquisador V4. Sem simular resultados nem acessar terceiros diretamente."""
import json
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler
from urllib.parse import urlencode, urlsplit
from urllib.error import URLError

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def consultas(produto):
    produto=" ".join(produto.split())
    if not produto: raise ValueError("Informe o produto")
    sites={"Google":"", "Instagram":"instagram.com","Facebook":"facebook.com","TikTok":"tiktok.com","YouTube":"youtube.com","Pinterest":"pinterest.com","Shopify":"myshopify.com"}
    result={n:"https://www.google.com/search?"+urlencode({"q":(f"site:{site} " if site else "")+produto}) for n,site in sites.items()}
    result["Google Imagens"]="https://www.google.com/search?"+urlencode({"q":produto,"udm":2})
    result["Google Lens"]="https://lens.google.com/"
    return result

def normalizar(data):
    if not isinstance(data,dict): raise ValueError("Resposta não é um objeto")
    if isinstance(data.get("resultado"),dict): data=data["resultado"]
    if isinstance(data.get("dados"),dict): data=data["dados"]
    achados=data.get("achados")
    if not isinstance(achados,list): raise ValueError("Resposta sem lista de achados; confira contrato do Pesquisador")
    refs=[]
    for a in achados:
        if not isinstance(a,dict): continue
        url=a.get("url")
        if not isinstance(url,str) or urlsplit(url).scheme not in ("http","https") or not urlsplit(url).hostname: continue
        refs.append({"origem":url,"tipo":a.get("tipo"),"titulo":a.get("titulo"),"trecho":a.get("trecho") or a.get("snippet"),"dados_originais":a,"estado":"referencia_para_revisao"})
    return {"schema":"ResearchDiscovery/2","pesquisa_id":data.get("pesquisa_id"),"achados":refs,"total_recebido":len(achados),"avisos":data.get("avisos",[]),"resumo":data.get("resumo",{}),"estado":"descoberta_nao_verificada"}

def pesquisar(alvo, limite=30, aula=False, *, transport=None):
    alvo=" ".join(alvo.split())
    if not 2<=len(alvo)<=200 or type(limite) is not int or not 1<=limite<=100: raise ValueError("Alvo ou limite inválido")
    payload={"acao":"pesquisa_rapida","alvo":alvo,"quero":["texto","produto","video","imagem"],"limite":limite,"quem":"Pesquisador-de-Marketing","aula":bool(aula)}
    if transport is not None: data=transport(payload)
    else:
        req=Request("http://127.0.0.1:47910/api/pq",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"},method="POST")
        try:
            with build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=90) as response:
                raw=response.read(8*1024*1024+1)
                if len(raw)>8*1024*1024: raise ValueError("Resposta acima do limite")
                data=json.loads(raw)
        except URLError as exc: raise RuntimeError("Pesquisador V4 indisponível na porta 47910: "+str(exc)) from exc
    return normalizar(data)
