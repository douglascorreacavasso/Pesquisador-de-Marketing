"""Importador offline de evidência HTML autorizada. Não é crawler."""
import argparse, hashlib, json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

def http_url(base, raw):
    if not raw: return None
    url=urljoin(base,raw)
    p=urlsplit(url)
    return url if p.scheme in ("http","https") and p.hostname else None

class PostParser(HTMLParser):
    def __init__(self, url):
        super().__init__(convert_charrefs=True)
        self.url=url; self.meta={}; self.media=[]; self.links=[]; self.body=[]; self.skip=0; self.articles=0; self.article=[]
    def media_add(self, kind, raw):
        url=http_url(self.url,raw)
        obj={"tipo":kind,"url":url,"direitos":"verificar","estado":"referencia"}
        if url and obj not in self.media: self.media.append(obj)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag in ("script","style","noscript"): self.skip+=1
        if tag=="article": self.articles+=1
        if tag=="meta":
            key=a.get("property") or a.get("name")
            value=a.get("content")
            if key and value:
                self.meta.setdefault(key,value)
                if key in ("og:image","twitter:image"): self.media_add("imagem",value)
                if key in ("og:video","og:video:url","og:video:secure_url"): self.media_add("video",value)
        if tag=="img": self.media_add("imagem",a.get("src") or a.get("data-src"))
        if tag=="video": self.media_add("video",a.get("src")); self.media_add("miniatura",a.get("poster"))
        if tag=="source": self.media_add("midia",a.get("src"))
        if tag=="a":
            url=http_url(self.url,a.get("href"))
            if url and url not in self.links: self.links.append(url)
    def handle_endtag(self,tag):
        if tag in ("script","style","noscript"): self.skip=max(0,self.skip-1)
        if tag=="article": self.articles=max(0,self.articles-1)
    def handle_data(self,data):
        if not self.skip and data.strip():
            self.body.append(data.strip())
            if self.articles: self.article.append(data.strip())

def coletar(html, url, *, texto_autorizado=False):
    if not http_url(url,url): raise ValueError("URL HTTP(S) de origem obrigatória")
    p=PostParser(url); p.feed(html)
    titulo=p.meta.get("og:title")
    legenda=p.meta.get("og:description") or p.meta.get("description")
    texto="\n".join(p.article or p.body)
    return {"schema":"ResearchEvidence/2","origem":url,"sha256_html":hashlib.sha256(html.encode()).hexdigest(),
            "titulo":titulo if texto_autorizado else None,"descricao_meta":legenda if texto_autorizado else None,
            "texto_extraido":texto if texto_autorizado else None,
            "texto_escopo":"article" if p.article else "pagina inteira (revisar)",
            "midias":p.media,"links":p.links,"data_publicacao":p.meta.get("article:published_time"),
            "estado":"revisao_manual","aviso":"HTML estático; mídia referenciada, não baixada; legenda integral não garantida."}

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("html",type=Path); ap.add_argument("url"); ap.add_argument("saida",type=Path); ap.add_argument("--texto-autorizado",action="store_true")
    a=ap.parse_args()
    r=coletar(a.html.read_text(encoding="utf-8"),a.url,texto_autorizado=a.texto_autorizado)
    with a.saida.open("x",encoding="utf-8") as f: json.dump(r,f,ensure_ascii=False,indent=2)
if __name__=="__main__": main()
