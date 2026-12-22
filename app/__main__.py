"""Fundação local V0.1.0 — Pesquisador de Marketing."""
import json
import sqlite3
from contextlib import closing
import os
from pathlib import Path
from datetime import datetime, timezone
from .motor import processar
from .arquivos import ler_entrada, exportar_resultado, ResultadoSessao
from .experiencia import rede_local, argumentos, comando_rede
NAMESPACE="pesquisador-marketing"
SERVICO="analisar_tecnicas"
NOME="Pesquisador de Marketing"
VERSAO="0.5.0"
ID="Marketron.pesquisador-marketing"
COR="#22D3EE"
EXEMPLO="https://example.org/a | demonstração, FAQ\nhttps://example.org/b | demonstração, oferta\nhttps://example.org/c | FAQ"
HINT="Referências por linha ou JSON pesquisa_estrategica. Importe arquivo e execute em modo real para exportar ResearchPack."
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
    p.add_argument("--triagem-receitas",action="store_true",help="Consulta experimental local; não altera ResearchPack")
    p.add_argument("--observar-receita",metavar="ID",help="Registrar rascunho revisto, sem nota automática")
    p.add_argument("--grupo-receita",help="Grupo técnico para deduplicação e teste sem histórico do próprio grupo")

    argumentos(p)
    args=p.parse_args()
    if (args.triagem_receitas or args.observar_receita) and (args.autoteste or args.avaliar or args.resumo_rede or args.exportar_experiencias):
        p.error("Não combine laboratório com autoteste ou operações de histórico.")
    if args.autoteste:
        print(json.dumps(processar(EXEMPLO),ensure_ascii=False))
        return
    if comando_rede(args,NAMESPACE):return
    if args.triagem_receitas or args.observar_receita:
        if (not args.entrada or (args.triagem_receitas and args.observar_receita)
                or (args.observar_receita and not args.grupo_receita)):
            p.error("Escolha uma operação e um JSON de entrada; observar exige grupo.")
        from .selecao_receitas import LaboratorioReceitas
        lab=LaboratorioReceitas(rede_local(NAMESPACE))
        entrada=json.loads(ler_entrada(args.entrada))
        if args.observar_receita:
            r={"experiencia_id":lab.observar(entrada,args.observar_receita,args.grupo_receita,args.chamada_id)}
        else:r=lab.sugerir(entrada,args.grupo_receita)
        print(json.dumps(r,ensure_ascii=False,indent=2))
        return
    if args.entrada:
        r,eid=rede_local(NAMESPACE).executar(SERVICO,processar,ler_entrada(args.entrada),"externa",args.chamada_id)
        print(json.dumps({**r,"experiencia_id":eid},ensure_ascii=False,indent=2))
        return
    import tkinter as tk
    from tkinter import ttk, messagebox, filedialog
    if os.name=="nt":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(ID)
        except Exception:
            pass
    root=tk.Tk()
    root.title(NOME+" — "+VERSAO)
    root.geometry("950x730")
    root.minsize(680,600)
    root.configure(bg="#0A1428")
    base=Path(__file__).resolve().parent.parent
    ico=base/"identidade_visual"/"app.ico"
    if os.name=="nt" and ico.exists():
        root.iconbitmap(str(ico))
    png=base/"identidade_visual"/"logo.png"
    if png.exists():
        logo=tk.PhotoImage(file=str(png))
        root.iconphoto(True,logo)
    from .tema import instalar
    instalar(root,COR)
    tk.Label(root,text=NOME,font=("Segoe UI",22,"bold"),bg="#0A1428",fg=COR).pack(pady=(18,8))
    tk.Label(root,text="Fundação V0.5 — aprendizado por experiências, operação local",bg="#0A1428",fg="#DCE9F5").pack()
    tk.Label(root,text=HINT,bg="#0A1428",fg="#DCE9F5",wraplength=600).pack(pady=10)
    ttk.Label(root,text="01  ·  Entrada e referências",style="Section.TLabel").pack(anchor="w",padx=22,pady=(0,4))
    entrada=tk.Text(root,height=7,bg="#162740",fg="#FFFFFF",insertbackground="white",wrap="word")
    entrada.pack(fill="x",padx=22)
    resultado=tk.Text(root,bg="#162740",fg="#FFFFFF",wrap="word",state="disabled")
    barra=ttk.Frame(root)
    barra.pack(fill="x",padx=22,pady=10)
    modo=tk.BooleanVar(value=True)
    sessao=ResultadoSessao()
    def limpar_saida():
        sessao.limpar()
        resultado.configure(state="normal")
        resultado.delete("1.0","end")
        resultado.configure(state="disabled")
    def importar():
        path=filedialog.askopenfilename(title="Importar entrada do especialista",filetypes=[("JSON ou texto","*.json *.txt"),("Todos","*.*")])
        if not path:return
        try:
            raw=ler_entrada(path)
            limpar_saida()
            entrada.delete("1.0","end");entrada.insert("1.0",raw)
            messagebox.showinfo("Arquivo importado","Confira a entrada e desmarque Modo Aula para registrar e exportar o resultado real.")
        except Exception as exc:messagebox.showerror("Importação",str(exc))
    def exportar():
        try:
            r=sessao.obter(entrada.get("1.0","end-1c"),modo.get())
            if r.get("tipo")!="ResearchPack":
                raise ValueError("Este resultado não é ResearchPack; use a entrada estruturada do fluxo integrado.")
            path=filedialog.asksaveasfilename(title="Exportar ResearchPack",initialfile="research.json",defaultextension=".json",filetypes=[("JSON","*.json")])
            if path:
                exportar_resultado(path,r)
                messagebox.showinfo("Exportação","Pacote salvo. Importe no próximo programa.")
        except Exception as exc:messagebox.showerror("Exportação",str(exc))

    def exemplo():
        modo.set(True)
        limpar_saida()
        entrada.delete("1.0","end");entrada.insert("1.0",EXEMPLO)
    def executar():
        limpar_saida()
        try:
            texto=entrada.get("1.0","end-1c")
            if modo.get():r=processar(texto)
            else:
                r,eid=rede_local(NAMESPACE).executar(SERVICO,processar,texto)
                r={**r,"experiencia_id":eid}
                local=Path(os.environ.get("LOCALAPPDATA",str(Path.home()/".local"/"share")))/ID/"dados.sqlite"
                registrar(local,texto,r)
            sessao.guardar(texto,r,modo.get())
            resultado.configure(state="normal")
            resultado.delete("1.0","end");resultado.insert("1.0",json.dumps(r,ensure_ascii=False,indent=2));resultado.configure(state="disabled")
        except Exception as e:
            messagebox.showerror("Entrada inválida",str(e))
    ttk.Button(barra,text="Exemplo — Modo Aula",command=exemplo).grid(row=0,column=0,sticky="w")
    ttk.Button(barra,text=LABEL,command=executar,style="Accent.TButton").grid(row=0,column=1,sticky="w",padx=8)
    ttk.Checkbutton(barra,text="Modo Aula — sem gravação de experiência",variable=modo).grid(row=1,column=0,columnspan=2,sticky="w",pady=(4,0))
    arquivos=ttk.Frame(root);arquivos.pack(fill="x",padx=22,pady=(0,8))
    ttk.Button(arquivos,text="Importar arquivo",command=importar).pack(side="left")
    ttk.Button(arquivos,text="Exportar ResearchPack",command=exportar).pack(side="left",padx=8)
    def nova_missao():
        from .bancada import abrir_formulario
        def receber(pedido):
            limpar_saida();entrada.delete("1.0","end")
            entrada.insert("1.0",json.dumps(pedido,ensure_ascii=False,indent=2));executar()
        abrir_formulario(root,receber)
    ttk.Button(arquivos,text="Nova missão",command=nova_missao).pack(side="left",padx=8)

    ttk.Label(root,text="02  ·  Resultado e receitas",style="Section.TLabel").pack(anchor="w",padx=22,pady=(2,4))
    resultado.pack(fill="both",expand=True,padx=22,pady=(0,22))
    exemplo()
    root.mainloop()

if __name__=="__main__":
    main()
