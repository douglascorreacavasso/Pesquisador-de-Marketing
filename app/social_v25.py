"""Consulta social exclusivamente por APIs oficiais; sem scraping de plataformas."""
import json, os, re
from urllib.parse import urlencode, quote
from .rede_publica_v25 import fetch
from .acervo_v21 import txt
PROVIDERS={"bluesky":"API pública; busca pode exigir autenticação","youtube":"YouTube Data API; exige chave PM_YOUTUBE_API_KEY","instagram":"indisponível: integração Meta e permissões não configuradas","facebook":"indisponível: integração Meta e permissões não configuradas","tiktok":"indisponível: API elegível/aprovada não configurada","x":"indisponível: API e credenciais não configuradas","pinterest":"indisponível: API e credenciais não configuradas","reddit":"indisponível: API e credenciais não configuradas","linkedin":"indisponível: API e credenciais não configuradas"}
def search_social(provider,query,terms,transport=fetch):
    if terms is not True: raise ValueError("Confirme uso permitido e política de armazenamento da API.")
    q=txt(query,200)
    if len(q)<2: raise ValueError("Consulta inválida.")
    if provider not in PROVIDERS: raise ValueError("Rede desconhecida.")
    if provider not in ("bluesky","youtube"): return {"state":"unavailable","reason":PROVIDERS[provider],"results":[]}
    headers={"Accept":"application/json"}
    if provider=="bluesky":
        if q.startswith("@"):
            actor=q[1:]
            if not re.fullmatch(r"[A-Za-z0-9.-]+",actor) or "." not in actor: raise ValueError("Informe @handle completo.")
            endpoint="https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed?"+urlencode({"actor":actor,"limit":10,"filter":"posts_no_replies"})
        else:
            endpoint="https://public.api.bsky.app/xrpc/app.bsky.feed.searchPosts?"+urlencode({"q":q,"limit":10})
    else:
        key=os.environ.get("PM_YOUTUBE_API_KEY")
        if not key: return {"state":"unavailable","reason":PROVIDERS[provider],"results":[]}
        headers["X-Goog-Api-Key"]=key
        endpoint="https://www.googleapis.com/youtube/v3/search?"+urlencode({"q":q,"part":"snippet","type":"video","maxResults":10})
    status,_,raw=transport(endpoint,headers=headers)
    if status!=200: return {"state":"unavailable","reason":f"API oficial respondeu HTTP {status}; sem fallback de scraping.","results":[]}
    data=json.loads(raw); rows=[]
    if provider=="bluesky":
        posts=[x.get("post",{}) for x in data.get("feed",[])] if q.startswith("@") else data.get("posts",[])
        for p in posts[:10]:
            uri=p.get("uri",""); m=re.fullmatch(r"at://(did:[a-zA-Z0-9:._%-]+)/app\.bsky\.feed\.post/([a-zA-Z0-9._~-]+)",uri)
            if not m: continue
            rows.append({"title":"Publicação Bluesky "+m[2],"url":"https://bsky.app/profile/"+quote(m[1],safe=":")+"/post/"+m[2],"source":"Bluesky","rights":"reference","published_at":txt(p.get("record",{}).get("createdAt"),80),"method":"API oficial Bluesky"})
    else:
        for p in data.get("items",[])[:10]:
            vid=p.get("id",{}).get("videoId","")
            if not re.fullmatch(r"[A-Za-z0-9_-]{11}",vid): continue
            rows.append({"title":"Vídeo YouTube "+vid,"url":"https://www.youtube.com/watch?v="+vid,"source":"YouTube","rights":"reference","method":"API oficial YouTube"})
    return {"state":"ok","results":rows,"warning":"Somente referências; conteúdo integral não armazenado."}
