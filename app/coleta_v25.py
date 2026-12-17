"""Coleta de página pública por Playwright, sem login, cookies ou acesso livre à rede."""
from urllib.parse import urlsplit, urljoin
from .rede_publica_v25 import AGENT, public_url, fetch, robots
from .acervo_v21 import extract, url, txt

SOCIAL=("youtube.com","youtu.be","instagram.com","facebook.com","tiktok.com","x.com","twitter.com","reddit.com","linkedin.com","pinterest.com","bsky.app")
def is_social(host):
    return any(host==d or host.endswith("."+d) for d in SOCIAL)

def collect_page(target,terms,authorized=False,transport=fetch,channel=None):
    if terms is not True: raise ValueError("Confirme que os termos permitem coleta automatizada desta página.")
    p=public_url(target)
    if is_social(p.hostname): raise ValueError("Redes sociais somente via APIs oficiais; use a bancada de pesquisa social.")
    rules,delay=robots(target,transport)
    if rules and not rules.can_fetch(AGENT,target): raise ValueError("robots.txt proíbe a coleta.")
    from playwright.sync_api import sync_playwright
    import time, os
    count=0; denied=[]; main_status=[]
    deadline=time.monotonic()+60
    with sync_playwright() as pw:
        opts={"headless":True}
        if channel: opts["channel"]=channel
        elif os.name=="nt": opts["channel"]="msedge"
        browser=pw.chromium.launch(**opts)
        try:
            context=browser.new_context(user_agent=AGENT,service_workers="block",accept_downloads=False)
            page=context.new_page()
            def route(r):
                nonlocal count
                req=r.request
                try:
                    q=public_url(req.url)
                    if q.netloc!=p.netloc or req.method!="GET" or req.resource_type not in ("document","script","xhr","fetch"):
                        return r.abort()
                    if rules and not rules.can_fetch(AGENT,req.url): return r.abort()
                    if count>=12 or time.monotonic()>deadline: return r.abort()
                    count+=1
                    status,h,body=transport(req.url,delay=delay)
                    if req.is_navigation_request(): main_status.append(status)
                    if status in (401,403,429,503): denied.append(status);return r.abort()
                    if not 200<=status<300: return r.abort()
                    # No cookies, redirect headers, credentials or network bypass.
                    r.fulfill(status=status,headers={"content-type":h.get("content-type","text/plain")},body=body)
                except Exception:
                    r.abort()
            context.route("**/*",route)
            if hasattr(context,"route_web_socket"): context.route_web_socket("**/*",lambda ws:ws.close())
            page.goto(target,wait_until="domcontentloaded",timeout=60000)
            page.wait_for_timeout(750)
            if denied or not main_status or main_status[0]!=200: raise ValueError("Página restrita ou indisponível; coleta interrompida.")
            body=page.locator("body").inner_text(timeout=5000)
            if page.locator('input[type="password"], iframe[src*="captcha"], [id*="captcha"]').count() or any(x in body.lower()[:1500] for x in ("verify you are human","access denied","checking your browser","captcha")):
                raise ValueError("Possível login ou desafio anti-bot; coleta interrompida.")
            html=page.content()
            d=extract(html,target,authorized is True)
            d["title"]=txt(page.title(),150) or target
            d["source"]=p.hostname
            d["method"]="Playwright / HTTPS restrito"
            d["links"]=[v for v in dict.fromkeys(page.locator("a[href]").evaluate_all("(els)=>els.slice(0,100).map(e=>e.href)")) if url(v)][:50]
            d["collection"]={"robots":"allowed","terms_confirmed":True,"requests":count,"scope":"mesma origem; GET; sem imagens baixadas"}
            return d
        finally: browser.close()
