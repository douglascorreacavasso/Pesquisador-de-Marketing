"""Fundação local V0.1.0 — Pesquisador de Marketing."""
import json
import sqlite3
from contextlib import closing
import os
from pathlib import Path
from datetime import datetime, timezone
from .motor import processar
from .experiencia import rede_local, argumentos, comando_rede
NAMESPACE="pesquisador-marketing"
SERVICO="analisar_tecnicas"
NOME="Pesquisador de Marketing"
VERSAO="0.2.0"
ID="Marketron.pesquisador-marketing"
COR="#22D3EE"
EXEMPLO="https://example.org/a | demonstração, FAQ\nhttps://example.org/b | demonstração, oferta\nhttps://example.org/c | FAQ"
HINT="Uma referência por linha, com fonte e técnicas separadas por |. Ex.: https://exemplo.com/a | demonstração, FAQ"
LABEL="Analisar técnicas cadastradas"

def registrar(banco, entrada, resultado):
    banco=Path(banco)
    banco.parent.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(banco)) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS execucoes (id INTEGER PRIMARY KEY, criado_em TEXT NOT NULL, entrada TEXT NOT NULL, resultado TEXT NOT NULL)")
        con.execute("INSERT INTO execucoes(criado_em,entrada,resultado) VALUES (?,?,?)",
                    (datetime.now(timezone.utc).isoformat(),entrada,json.dumps(resultado,ensure_ascii=False)))

def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--autoteste",action="store_true")
    p.add_argument("--entrada",type=Path)
    argumentos(p)
    args=p.parse_args()
    if args.autoteste:
        print(json.dumps(processar(EXEMPLO),ensure_ascii=False))
        return
    if comando_rede(args,NAMESPACE):return
    if args.entrada:
        r,eid=rede_local(NAMESPACE).executar(SERVICO,processar,args.entrada.read_text(encoding="utf-8"),"externa",args.chamada_id)
        print(json.dumps({**r,"experiencia_id":eid},ensure_ascii=False,indent=2))
        return
    import tkinter as tk
    from tkinter import ttk, messagebox
    if os.name=="nt":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(ID)
        except Exception:
            pass
    root=tk.Tk()
    root.title(NOME+" — "+VERSAO)
    root.geometry("950x730")
    root.minsize(680,540)
    root.configure(bg="#0A1428")
    base=Path(__file__).resolve().parent.parent
    ico=base/"identidade_visual"/"app.ico"
    if os.name=="nt" and ico.exists():
        root.iconbitmap(str(ico))
    png=base/"identidade_visual"/"logo.png"
    if png.exists():
        logo=tk.PhotoImage(file=str(png))
        root.iconphoto(True,logo)
    style=ttk.Style(root)
    style.theme_use("clam")
    style.configure("TButton",padding=8)
    tk.Label(root,text=NOME,font=("Segoe UI",22,"bold"),bg="#0A1428",fg=COR).pack(pady=(18,8))
    tk.Label(root,text="Fundação V0.2 — aprendizado por experiências, operação local",bg="#0A1428",fg="#DCE9F5").pack()
    tk.Label(root,text=HINT,bg="#0A1428",fg="#DCE9F5",wraplength=850).pack(pady=10)
    entrada=tk.Text(root,height=8,bg="#162740",fg="#FFFFFF",insertbackground="white",wrap="word")
    entrada.pack(fill="x",padx=22)
    resultado=tk.Text(root,bg="#162740",fg="#FFFFFF",wrap="word",state="disabled")
    barra=ttk.Frame(root)
    barra.pack(fill="x",padx=22,pady=10)
    modo=tk.BooleanVar(value=True)
    def exemplo():
        modo.set(True)
        entrada.delete("1.0","end");entrada.insert("1.0",EXEMPLO)
    def executar():
        try:
            texto=entrada.get("1.0","end-1c")
            if modo.get():r=processar(texto)
            else:
                r,eid=rede_local(NAMESPACE).executar(SERVICO,processar,texto)
                r={**r,"experiencia_id":eid}
                local=Path(os.environ.get("LOCALAPPDATA",str(Path.home()/".local"/"share")))/ID/"dados.sqlite"
                registrar(local,texto,r)
            resultado.configure(state="normal")
            resultado.delete("1.0","end");resultado.insert("1.0",json.dumps(r,ensure_ascii=False,indent=2));resultado.configure(state="disabled")
        except Exception as e:
            messagebox.showerror("Entrada inválida",str(e))
    ttk.Button(barra,text="Exemplo — Modo Aula",command=exemplo).pack(side="left")
    ttk.Button(barra,text=LABEL,command=executar).pack(side="left",padx=8)
    ttk.Checkbutton(barra,text="Modo Aula (não grava histórico)",variable=modo).pack(side="left")
    resultado.pack(fill="both",expand=True,padx=22,pady=(0,22))
    exemplo()
    root.mainloop()

if __name__=="__main__":
    main()
