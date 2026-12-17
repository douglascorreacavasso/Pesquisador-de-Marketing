"""Inicializador desktop: controla o ciclo de vida da central local."""
import json, os, sys, tempfile, threading, webbrowser
from pathlib import Path
from urllib.request import urlopen
from app.central_v22 import make_server

def data_dir():
    return Path(os.environ.get("LOCALAPPDATA",str(Path.home()/".local/share")))/"PesquisadorMarketingV22"

def smoke():
    with tempfile.TemporaryDirectory() as td:
        server=make_server(Path(td)/"smoke.sqlite",0)
        t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
        base=f"http://127.0.0.1:{server.server_port}"
        try:
            with urlopen(base+"/api/health",timeout=10) as r:
                assert json.load(r)["version"]=="2.5"
            with urlopen(base,timeout=10) as r:
                assert b"ACERVO REAL" in r.read()
            with urlopen(base+"/api/media-capabilities",timeout=10) as r:
                assert json.load(r)["image"]=="Pillow"
        finally:
            server.shutdown();server.server_close();t.join()

def main():
    if "--smoke-test" in sys.argv:
        import traceback
        report=Path(os.environ.get("PM_SMOKE_REPORT",str(Path(tempfile.gettempdir())/"pm-smoke.txt")))
        try:
            smoke()
            report.write_text("OK",encoding="utf-8")
        except BaseException:
            report.write_text(traceback.format_exc(),encoding="utf-8")
            raise SystemExit(1)
        return
    import tkinter as tk
    from tkinter import ttk, messagebox
    if os.name=="nt":
        import ctypes
        try: ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Marketron.pesquisador-marketing.central")
        except Exception: pass
    root=tk.Tk()
    root.title("Pesquisador de Marketing • Central V2.5")
    root.geometry("560x320");root.minsize(480,280)
    icon=Path(__file__).resolve().parent/"identidade_visual"/"app.ico"
    if os.name=="nt" and icon.exists():
        try: root.iconbitmap(str(icon))
        except tk.TclError: pass
    logo=icon.with_name("logo.png")
    if logo.exists():
        try:
            root.logo=tk.PhotoImage(file=str(logo));root.iconphoto(True,root.logo)
        except tk.TclError: pass
    frame=ttk.Frame(root,padding=24);frame.pack(fill="both",expand=True)
    ttk.Label(frame,text="Pesquisador de Marketing",font=("Segoe UI",18,"bold")).pack(anchor="w")
    ttk.Label(frame,text="Central local • versão experimental",padding=(0,6)).pack(anchor="w")
    ttk.Label(frame,text="Porta do SearXNG local (0 = desabilitado)").pack(anchor="w",pady=(12,3))
    port=tk.StringVar(value="0");ttk.Entry(frame,textvariable=port,width=12).pack(anchor="w")
    status=tk.StringVar(value="Central parada.")
    ttk.Label(frame,textvariable=status,wraplength=490).pack(anchor="w",pady=10)
    active={}
    def start():
        if active:
            webbrowser.open(active["url"]);return
        try:
            p=int(port.get())
            if not 0<=p<=65535: raise ValueError("Porta inválida.")
            s=make_server(data_dir()/"acervo.sqlite",0,p)
            t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
            addr=f"http://127.0.0.1:{s.server_port}/"
            active.update(server=s,thread=t,url=addr)
            status.set("Central ativa em "+addr)
            webbrowser.open(addr)
        except Exception as e:
            messagebox.showerror("Inicialização",str(e))
    def stop():
        if active:
            s=active["server"];s.shutdown();s.server_close()
            active["thread"].join(timeout=3);active.clear()
        status.set("Central parada. Dados preservados.")
    def close():
        stop();root.destroy()
    ttk.Button(frame,text="Abrir central",command=start).pack(side="left",padx=(0,8))
    ttk.Button(frame,text="Parar central",command=stop).pack(side="left",padx=(0,8))
    ttk.Button(frame,text="Encerrar",command=close).pack(side="left")
    root.protocol("WM_DELETE_WINDOW",close);root.mainloop()

if __name__=="__main__": main()
