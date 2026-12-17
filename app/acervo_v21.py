"""Pesquisador de Marketing V2.1: acervo local e adaptadores explícitos."""
import hashlib, json, re, sqlite3, unicodedata, uuid, urllib.parse, urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from contextlib import closing, contextmanager

def now(): return datetime.now(timezone.utc).isoformat()
def txt(x,n=2000): return x.strip()[:n] if isinstance(x,str) else ''
def url(x):
    try:
        p=urllib.parse.urlsplit(txt(x,4000))
        if p.scheme not in ('http','https') or not p.hostname or p.username or p.password: return ''
        return p.geturl()
    except ValueError: return ''
def keyurl(x):
    p=urllib.parse.urlsplit(x); q=urllib.parse.parse_qsl(p.query,keep_blank_values=True)
    q=[(k,v) for k,v in q if not k.lower().startswith('utm_') and k.lower() not in ('fbclid','gclid')]
    return urllib.parse.urlunsplit((p.scheme.lower(),p.netloc.lower(),p.path or '/',urllib.parse.urlencode(q),''))
def fold(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
RULES={'Chamada para ação':r'\b(compre|conheca|acesse|garanta|clique|saiba mais|peca|experimente)\b','Oferta / preço':r'\b(desconto|oferta|promocao|cupom|frete gratis)\b|r\$|\d+\s*%','Urgência declarada':r'\b(hoje|ultimas unidades|tempo limitado|so ate|acaba)\b','Prova social declarada':r'\b(clientes|avaliacoes|depoimentos|recomendam)\b','Educação / tutorial':r'\b(aprenda|passos|guia|tutorial|como usar)\b','Comparação':r'\b(compare|comparativo|antes e depois|diferenca)\b'}
def analyze(s):
    matches=[]
    for name,pat in RULES.items():
        m=re.search(pat,fold(s))
        if m: matches.append({'rule':name,'cue':m.group(),'status':'hipótese textual'})
    return matches
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.skip=[]; self.title=[]; self.in_title=False; self.parts=[]; self.meta={}; self.assets=[]; self.link=''
    def handle_starttag(self,t,a):
        a=dict(a)
        if t in ('script','style','noscript','template','iframe'): self.skip.append(t); return
        if self.skip: return
        if t=='title': self.in_title=True
        if t=='meta':
            k=a.get('property') or a.get('name') or ''; v=a.get('content') or ''
            if k in ('og:title','og:description','description','og:image','og:video','og:url','article:published_time'): self.meta[k]=v
        if t in ('img','video','source') and a.get('src'): self.assets.append((t,a['src']))
        if t=='link' and a.get('rel')=='canonical': self.link=a.get('href','')
    def handle_endtag(self,t):
        if self.skip:
            if t==self.skip[-1]: self.skip.pop()
            return
        if t=='title': self.in_title=False
    def handle_data(self,s):
        if self.skip: return
        s=s.strip()
        if s:
            if self.in_title: self.title.append(s)
            else: self.parts.append(s)

def extract(html,origin,authorized=False):
    if not url(origin): raise ValueError('Informe URL original HTTP(S).')
    if not isinstance(html,str) or len(html)>1_000_000: raise ValueError('HTML inválido ou acima de 1 MB.')
    p=Page(); p.feed(html); p.close()
    title=txt(p.meta.get('og:title') or ' '.join(p.title) or origin,150)
    content=' '.join(p.parts); desc=txt(p.meta.get('og:description') or p.meta.get('description'),2000)
    refs=[]
    for t,u in p.assets+[(k,p.meta[k]) for k in ('og:image','og:video') if k in p.meta]:
        full=url(urllib.parse.urljoin(origin,u))
        if full and full not in [r['url'] for r in refs]: refs.append({'type':t,'url':full})
        if len(refs)>=40: break
    text=txt(desc or content,50000) if authorized else ''
    return {'title':title,'url':origin,'source':'Web','type':'Texto','copy':text[:2000], 'full_text':txt(content,50000) if authorized else '', 'rights':'authorized' if authorized else 'reference','assets':refs,'published_at':txt(p.meta.get('article:published_time'),80),'method':'HTML local / parser próprio','tags':list(dict.fromkeys(re.findall(r'#[\wÀ-ÿ]+',text)))[:20]}

def normalize(r):
    if not isinstance(r,dict) or not txt(r.get('title'),150): raise ValueError('Título obrigatório.')
    if r.get('demo') is True: raise ValueError('Exemplo didático não pertence ao acervo real.')
    u=url(r.get('url')); rights='authorized' if r.get('rights')=='authorized' else 'reference'
    if r.get('url') and not u: raise ValueError('URL inválida.')
    if rights=='reference' and not u: raise ValueError('Referência exige URL.')
    body=txt(r.get('copy'),2000) if rights=='authorized' else ''
    assets=[]
    for a in (r.get('assets') if isinstance(r.get('assets'),list) else [])[:40]:
        if isinstance(a,dict) and url(a.get('url')): assets.append({'type':txt(a.get('type'),30),'url':url(a['url'])})
    d={'id':uuid.uuid4().hex,'title':txt(r['title'],150),'url':u,'source':txt(r.get('source'),40) or 'Web','type':r.get('type') if r.get('type') in ('Imagem','Vídeo','Texto') else 'Texto','copy':body,'full_text':txt(r.get('full_text'),50000) if rights=='authorized' else '', 'rights':rights,'assets':assets,'published_at':txt(r.get('published_at'),80),'method':txt(r.get('method'),80) or 'Manual','tags':[txt(t,80) for t in r.get('tags',[])[:20] if txt(t,80)] if isinstance(r.get('tags'),list) and rights=='authorized' else [],'strategy':'','note':txt(r.get('note'),4000),'favorite':False,'demo':False,'art':0,'captured_at':now()}
    d['links']=[url(v) for v in r.get('links',[])[:50] if url(v)] if isinstance(r.get('links'),list) else []
    if isinstance(r.get('collection'),dict):
        d['collection']={k:r['collection'][k] for k in ('robots','terms_confirmed','requests','scope') if k in r['collection'] and isinstance(r['collection'][k],(str,int,bool))}
    d['analysis']=analyze(body+' '+d['full_text']); d['strategy']='; '.join(x['rule'] for x in d['analysis']); return d
class Store:
    def __init__(self,path):
        self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.transaction() as c:
            c.executescript('CREATE TABLE IF NOT EXISTS records (id TEXT PRIMARY KEY, fingerprint TEXT UNIQUE NOT NULL, body TEXT NOT NULL); CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, at TEXT, action TEXT, detail TEXT);')
    def connect(self): return sqlite3.connect(self.path,timeout=10)
    @contextmanager
    def transaction(self, write=False):
        with closing(self.connect()) as c, c:
            if write: c.execute("BEGIN IMMEDIATE")
            yield c
    def add(self,rows):
        if not isinstance(rows,list) or len(rows)>200: raise ValueError('Máximo de 200 registros por lote.')
        clean=[normalize(r) for r in rows]; added=0
        with self.transaction(write=True) as c:
            for d in clean:
                fingerprint=hashlib.sha256(('url:'+keyurl(d['url']) if d['url'] else 'content:'+fold(d['title'])+'\n'+d['copy']+'\n'+d['full_text']).encode()).hexdigest()
                added+=c.execute('INSERT OR IGNORE INTO records VALUES(?,?,?)',(d['id'],fingerprint,json.dumps(d,ensure_ascii=False))).rowcount
            c.execute('INSERT INTO events(at,action,detail) VALUES(?,?,?)',(now(),'import',json.dumps({'added':added,'duplicates':len(clean)-added})))
        return {'added':added,'duplicates':len(clean)-added}
    def list(self):
        with self.transaction() as c: return [json.loads(r[0]) for r in c.execute('SELECT body FROM records ORDER BY rowid DESC')]
    def patch(self,id,updates):
        with self.transaction(write=True) as c:
            row=c.execute('SELECT body FROM records WHERE id=?',(id,)).fetchone()
            if not row: raise ValueError('Registro inexistente.')
            d=json.loads(row[0]);
            if 'note' in updates: d['note']=txt(updates['note'],4000)
            if 'favorite' in updates: d['favorite']=updates['favorite'] is True
            if 'reviewed_techniques' in updates:
                from .receitas import TECNICAS
                ts=updates['reviewed_techniques']
                if not isinstance(ts,list) or any(not isinstance(t,str) or t not in TECNICAS for t in ts):
                    raise ValueError('Técnicas revisadas inválidas.')
                d['reviewed_techniques']=sorted(set(ts))
                d['reviewed_at']=now()
            if 'rights' in updates:
                if updates['rights']!='reference' or not d['url']:
                    raise ValueError('Revogação exige referência com URL. Use nova importação autorizada para ampliar direitos.')
                d.update(rights='reference',copy='',full_text='',tags=[],analysis=[],strategy='')
                d.pop('reviewed_techniques',None); d.pop('reviewed_at',None)
            c.execute('INSERT INTO events(at,action,detail) VALUES(?,?,?)',(now(),'review',json.dumps({'id':id,'fields':sorted(set(updates)&{'note','favorite','reviewed_techniques','rights'})})))
            c.execute('UPDATE records SET body=? WHERE id=?',(json.dumps(d,ensure_ascii=False),id)); return d
    def events(self):
        with self.transaction() as c: return [{'at':r[0],'action':r[1],'detail':json.loads(r[2])} for r in c.execute('SELECT at,action,detail FROM events ORDER BY id DESC LIMIT 50')]
    def pack(self): return {'schema_version':'2.1-draft','kind':'ResearchPack','message_id':uuid.uuid4().hex,'producer':'Pesquisador de Marketing','created_at':now(),'evidencias':self.list(),'warning':'Contrato experimental; hipóteses não comprovam eficácia.'}

def searx_search(base,query):
    if not base: raise ValueError('SearXNG não configurado. Defina PM_SEARXNG_URL antes de iniciar.')
    if not url(base): raise ValueError('Configuração SearXNG inválida.')
    query=txt(query,300)
    if not query: raise ValueError('Informe um termo de pesquisa.')
    endpoint=base.rstrip('/')+'/search?'+urllib.parse.urlencode({'q':query,'format':'json','language':'pt-BR','safesearch':1})
    req=urllib.request.Request(endpoint,headers={'Accept':'application/json','User-Agent':'PesquisadorMarketing/2.1'})
    try:
        with urllib.request.urlopen(req,timeout=15) as response: raw=response.read(2_000_001)
        if len(raw)>2_000_000: raise ValueError('Resposta excede limite.')
        j=json.loads(raw)
        if not isinstance(j.get('results'),list): raise ValueError('Resposta sem lista de resultados.')
    except Exception as e: raise ValueError('SearXNG indisponível ou JSON não habilitado: '+type(e).__name__) from e
    rows=[]
    for r in j['results'][:30]:
        if isinstance(r,dict) and url(r.get('url')): rows.append({'title':txt(r.get('title'),150) or url(r['url']),'url':url(r['url']),'source':'Web','type':'Texto','rights':'reference','method':'SearXNG'})
    return rows
