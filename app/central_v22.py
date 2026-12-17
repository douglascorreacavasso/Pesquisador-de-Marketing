"""Central experimental V2.2: acervo V2.1 e motores V5 existentes."""
import argparse, base64, json, os, secrets, tempfile, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .acervo_v21 import Store, extract, url
from . import descoberta_v3 as engines
from .laboratorio_v23 import Missions, discovery_links
from . import midia_v24 as media
from .coleta_v25 import collect_page
from .social_v25 import search_social, PROVIDERS
from .downloads_v25 import download

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "central_web"

def extract_post(html, origin, authorized=False):
    d = extract(html, origin, authorized)
    if authorized:
        enriched = engines.extrair(html, origin, texto_autorizado=True)
        d["full_text"] = (enriched.get("texto_principal") or d["full_text"])[:50000]
        d["method"] = "Trafilatura + parser próprio"
    return d

def search(query, port, category):
    raw = engines.pesquisar_searxng(query, porta=port, categoria=category)
    return {"results":[{"title":str(x.get("titulo") or x["origem"])[:150],
        "url":x["origem"],"rights":"reference","method":"SearXNG V5",
        "assets":[{"type":"imagem","url":x["midia_url"]}] if x.get("midia_url") else []}
        for x in raw["achados"]], "unavailable":raw.get("motores_indisponiveis",[])}

def compare(items):
    if not isinstance(items,list) or not 2<=len(items)<=6:
        raise ValueError("Selecione de 2 a 6 imagens.")
    with tempfile.TemporaryDirectory() as td:
        paths=[]
        for i, item in enumerate(items):
            if not isinstance(item,str) or len(item)>2_800_000:
                raise ValueError("Imagem acima de 2 MB.")
            data=base64.b64decode(item,validate=True)
            if len(data)>2_000_000: raise ValueError("Imagem acima de 2 MB.")
            path=Path(td)/str(i); path.write_bytes(data); paths.append(path)
        result=engines.comparar_fotos(paths[0],paths[1:])
        return [{"indice":int(Path(x["arquivo"]).name)+1,
            "distancia_phash":x["distancia_phash"],"similaridade_heuristica":x["similaridade_heuristica"]}
            for x in result]

class Handler(BaseHTTPRequestHandler):
    def log_message(self,format,*args):
        import sys
        if sys.stderr is not None: super().log_message(format,*args)
    def send_data(self,data,status=200,kind="application/json; charset=utf-8"):
        if not isinstance(data,bytes): data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status)
        for k,v in {"Content-Type":kind,"Content-Length":str(len(data)),"Cache-Control":"no-store",
            "X-Content-Type-Options":"nosniff","Referrer-Policy":"no-referrer","X-Frame-Options":"DENY"}.items(): self.send_header(k,v)
        self.end_headers(); self.wfile.write(data)
    def allowed(self):
        if self.headers.get("Host") not in self.server.hosts:
            self.send_data({"error":"Host inválido."},403); return False
        return True
    def do_GET(self):
        if not self.allowed(): return
        path=self.path.split("?")[0]
        s=self.server
        if path=="/api/health": return self.send_data({"version":"2.5","csrf":s.token,"searx_port":s.searx_port})
        if path=="/api/records": return self.send_data(s.store.list())
        if path=="/api/social-providers": return self.send_data(PROVIDERS)
        if path=="/api/missions": return self.send_data(s.missions.list())
        if path=="/api/media-capabilities": return self.send_data(media.capabilities())
        if path=="/api/events": return self.send_data(s.store.events())
        if path=="/api/export": return self.send_data(s.store.pack())
        routes={"/":(WEB/"index.html","text/html; charset=utf-8"),
            "/aula.html":(WEB/"aula.html","text/html; charset=utf-8"),
            "/icone.svg":(WEB/"icone.svg","image/svg+xml")}
        if path in routes:
            file,kind=routes[path]; return self.send_data(file.read_bytes(),kind=kind)
        self.send_data({"error":"Rota inexistente."},404)
    def do_POST(self):
        if not self.allowed(): return
        s=self.server
        if self.headers.get("X-PM-Token")!=s.token or self.headers.get("Origin") not in (None,*s.origins):
            return self.send_data({"error":"Requisição não autorizada."},403)
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=17_000_000: raise ValueError("Corpo fora do limite.")
            j=json.loads(self.rfile.read(n))
            if not isinstance(j,dict): raise ValueError("Objeto JSON obrigatório.")
            if self.path=="/api/import": r=s.store.add(j.get("records"))
            elif self.path=="/api/extract": r=s.store.add([extract_post(j.get("html"),j.get("url"),j.get("authorized") is True)])
            elif self.path=="/api/search":
                if not s.searx_port: raise ValueError("Configure a porta SearXNG antes de iniciar.")
                r=search(j.get("query",""),s.searx_port,j.get("category","general"))
            elif self.path=="/api/patch": r=s.store.patch(j.get("id"),j)
            elif self.path=="/api/compare": r={"comparacoes":compare(j.get("images"))}
            elif self.path=="/api/discovery-links": r={"links":discovery_links(j.get("query"))}
            elif self.path=="/api/mission-create": r=s.missions.create(j)
            elif self.path=="/api/mission-attach": r=s.missions.attach(j.get("id"),j.get("ids"))
            elif self.path=="/api/mission-recipes": r=s.missions.recipes(j.get("id"))
            elif self.path=="/api/collect-page":
                d=collect_page(j.get("url"),j.get("terms"),j.get("authorized"))
                r={"record":d,**s.store.add([d])}
            elif self.path=="/api/social-search": r=search_social(j.get("provider"),j.get("query"),j.get("terms"))
            elif self.path=="/api/media-download": r=download(j.get("engine"),j.get("url"),j.get("authorized"),j.get("terms"),s.store.path.parent/"downloads")
            elif self.path=="/api/media-analyze": r=media.analyze_file(j.get("file"),j.get("kind"),j.get("authorized"),j.get("language","por+eng"))
            else: return self.send_data({"error":"Rota inexistente."},404)
            self.send_data(r)
        except (ValueError,TypeError,KeyError) as e: self.send_data({"error":str(e)},400)
        except Exception as e: self.send_data({"error":"Motor indisponível ou arquivo inválido: "+type(e).__name__},422)
def make_server(db,port=8765,searx_port=0):
    s=ThreadingHTTPServer(("127.0.0.1",port),Handler)
    p=s.server_port; s.hosts={f"127.0.0.1:{p}",f"localhost:{p}"}
    s.origins={f"http://{h}" for h in s.hosts}; s.token=secrets.token_urlsafe(32)
    s.store=Store(db); s.missions=Missions(s.store); s.searx_port=searx_port
    return s
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=8765)
    parser.add_argument("--searx-port",type=int,default=0)
    parser.add_argument("--db",default=str(Path(os.environ.get("LOCALAPPDATA",str(Path.home()/".local/share")))/"PesquisadorMarketingV22"/"acervo.sqlite"))
    parser.add_argument("--no-browser",action="store_true")
    args=parser.parse_args()
    if not 0<=args.searx_port<=65535: parser.error("Porta SearXNG inválida.")
    s=make_server(args.db,args.port,args.searx_port)
    address=f"http://127.0.0.1:{s.server_port}/"
    print("Central V2.5:",address,flush=True)
    if not args.no_browser: webbrowser.open(address)
    try: s.serve_forever()
    except KeyboardInterrupt: pass
    finally: s.server_close()
if __name__=="__main__": main()
