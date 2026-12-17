"""Transporte restrito: HTTPS público, DNS fixado por conexão, sem redirecionamentos."""
import http.client, ipaddress, socket, ssl, threading, time
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

AGENT="PesquisadorMarketing/2.5"
LOCK=threading.Lock()
LAST={}
def public_url(value):
    if not isinstance(value,str) or len(value)>2048: raise ValueError("URL inválida.")
    p=urlsplit(value)
    if p.scheme!="https" or not p.hostname or p.username or p.password or p.port not in (None,443) or p.fragment:
        raise ValueError("Use HTTPS público, sem credenciais, fragmento ou porta alternativa.")
    if any(ord(c)<33 or c=="\\" for c in value): raise ValueError("URL inválida.")
    return p

def resolve(host):
    ips=list(dict.fromkeys(x[4][0] for x in socket.getaddrinfo(host,443,type=socket.SOCK_STREAM)))
    if not ips or any(not ipaddress.ip_address(ip).is_global for ip in ips):
        raise ValueError("Destino não público bloqueado.")
    return ips[0]

class Pinned(http.client.HTTPSConnection):
    def __init__(self,host,ip):
        super().__init__(host,443,timeout=12,context=ssl.create_default_context())
        self.ip=ip
    def connect(self):
        sock=socket.create_connection((self.ip,443),self.timeout)
        try: self.sock=self._context.wrap_socket(sock,server_hostname=self.host)
        except BaseException: sock.close();raise

def fetch(value,delay=2,headers=None,max_bytes=2_000_000):
    p=public_url(value);ip=resolve(p.hostname)
    with LOCK:
        wait=LAST.get(p.hostname,0)+max(2,delay)-time.monotonic()
        if wait>0: time.sleep(wait)
        LAST[p.hostname]=time.monotonic()
    path=p.path or "/"
    if p.query: path+="?"+p.query
    c=Pinned(p.hostname,ip)
    try:
        c.request("GET",path,headers={"User-Agent":AGENT,"Accept-Encoding":"identity",**(headers or {})})
        r=c.getresponse(); data=r.read(max_bytes+1)
        if len(data)>max_bytes: raise ValueError("Resposta excede limite.")
        return r.status,dict((k.lower(),v) for k,v in r.getheaders()),data
    finally: c.close()

def robots(value,transport=fetch):
    p=public_url(value); origin="https://"+p.netloc
    status,_,body=transport(origin+"/robots.txt",max_bytes=500_000)
    if status in (404,410): return None,2
    if status!=200: raise ValueError("robots.txt indisponível/restrito; coleta bloqueada.")
    rules=RobotFileParser();rules.parse(body.decode("utf-8",errors="replace").splitlines())
    delay=rules.crawl_delay(AGENT) or rules.crawl_delay("*") or 2
    rate=rules.request_rate(AGENT) or rules.request_rate("*")
    if rate and rate.requests: delay=max(delay,rate.seconds/rate.requests)
    if delay>30: raise ValueError("Intervalo robots.txt acima do limite desta bancada.")
    return rules,max(2,delay)
