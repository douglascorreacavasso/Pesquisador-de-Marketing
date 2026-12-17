"""Adaptadores opcionais para baixar conteúdo autorizado, com fontes explicitamente habilitadas."""
import hashlib,json,os,shutil,subprocess,tempfile,uuid
from pathlib import Path
from .rede_publica_v25 import public_url,resolve,robots,AGENT
from .acervo_v21 import now

def permitted(target,authorized,terms):
    if authorized is not True or terms is not True: raise ValueError("Confirme direitos de download e termos da plataforma.")
    p=public_url(target)
    hosts={x.strip().lower() for x in os.environ.get("PM_MEDIA_ALLOWED_HOSTS","").split(",") if x.strip()}
    if p.hostname not in hosts: raise ValueError("Domínio não habilitado em PM_MEDIA_ALLOWED_HOSTS.")
    resolve(p.hostname)
    rules,delay=robots(target)
    if rules and not rules.can_fetch(AGENT,target): raise ValueError("robots.txt proíbe a operação.")
    return delay

def command(engine,exe,target,folder,delay):
    if engine=="gallery-dl":
        return [exe,"--config-ignore","--no-input","--user-agent",AGENT,"--range","1-5","--sleep-request",str(delay),"--sleep",str(delay),"--filesize-max","20M","--write-metadata","--write-info-json","-D",str(folder),"--",target]
    if engine=="yt-dlp":
        return [exe,"--ignore-config","--no-playlist","--no-cookies","--no-cookies-from-browser","--no-netrc","--no-cache-dir","--user-agent",AGENT,"--socket-timeout","15","--retries","0","--fragment-retries","0","--sleep-requests",str(delay),"--max-filesize","20M","--format","best[filesize<=20M]/best[filesize_approx<=20M]","--write-info-json","--no-progress","-o",str(folder/"%(id)s.%(ext)s"),"--",target]
    raise ValueError("Motor desconhecido.")

def download(engine,target,authorized,terms,root):
    if engine not in ("gallery-dl","yt-dlp"): raise ValueError("Motor desconhecido.")
    delay=permitted(target,authorized,terms)
    exe=shutil.which(engine)
    if not exe: return {"state":"unavailable","reason":engine+" não instalado no PATH"}
    root=Path(root).resolve();root.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as td:
        folder=Path(td)
        env={k:v for k,v in os.environ.items() if k.upper() not in ("HTTP_PROXY","HTTPS_PROXY","ALL_PROXY","PM_YOUTUBE_API_KEY")}
        try: result=subprocess.run(command(engine,exe,target,folder,delay),stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=90,env=env,check=False)
        except subprocess.TimeoutExpired: return {"state":"failed","reason":"Tempo limite; arquivos temporários descartados."}
        if result.returncode: return {"state":"failed","reason":"Motor recusou ou falhou; não serão tentados login ou contorno."}
        files=[]; total=0
        for f in folder.rglob("*"):
            if f.is_symlink(): raise ValueError("Link simbólico não aceito.")
            if not f.is_file(): continue
            size=f.stat().st_size; total+=size
            if size>21_000_000 or total>100_000_000 or len(files)>=20: raise ValueError("Limite de arquivos excedido.")
            files.append({"path":f.relative_to(folder).as_posix(),"size":size,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()})
        if not any(not x["path"].lower().endswith((".json",".part",".ytdl")) for x in files): return {"state":"failed","reason":"Nenhuma mídia completa foi obtida."}
        id=uuid.uuid4().hex; dest=root/id
        manifest={"state":"ok","engine":engine,"source":target,"captured_at":now(),"authorization_attested":True,"folder_id":id,"files":files}
        (folder/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
        shutil.copytree(folder,dest)
        return manifest
