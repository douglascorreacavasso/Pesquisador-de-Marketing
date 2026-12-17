"""Bancada de pesquisa anotada: formulário para o contrato existente."""
from .receitas import pesquisar, canonical_url, TECNICAS

def montar(produto,fatos,referencias):
    if not isinstance(fatos,str):raise ValueError("Informe um fato por linha.")
    p={"tipo":"pesquisa_estrategica","produto":{**produto,"fatos":[s.strip() for s in fatos.splitlines() if s.strip()]},
       "referencias":[{"url":r["url"],"tecnicas":list(r["tecnicas"])} for r in referencias]}
    pesquisar(p)  # validação sem gravar histórico ou acessar a rede
    return p

def abrir_formulario(root,receber):
    import tkinter as tk
    from tkinter import ttk,messagebox
    w=tk.Toplevel(root);w.title("Missão de pesquisa estratégica");w.geometry("900x760");w.minsize(740,640);w.transient(root);w.grab_set()
    ttk.Label(w,text="Pesquisa de técnicas — evidências anotadas",font=("Segoe UI",16,"bold")).pack(pady=10)
    ttk.Label(w,text="Cadastre fatos próprios e referências que você verificou. O programa não busca páginas nesta bancada.",wraplength=710).pack(pady=4)
    painel=ttk.Frame(w);painel.pack(fill="x",padx=18,pady=8)
    campos={}
    for i,(k,label) in enumerate([("id","Identificador do produto"),("revisao","Revisão do produto"),("nome","Nome"),("cta","Chamada para ação")]):
        ttk.Label(painel,text=label).grid(row=i,column=0,sticky="w",pady=3)
        v=tk.StringVar();campos[k]=v;ttk.Entry(painel,textvariable=v).grid(row=i,column=1,sticky="ew")
    painel.columnconfigure(1,weight=1)
    ttk.Label(painel,text="Fatos confirmados (um por linha)").grid(row=4,column=0,sticky="nw",pady=5)
    fatos=tk.Text(painel,height=4,wrap="word");fatos.grid(row=4,column=1,sticky="ew",pady=5)
    referencias=[]
    ref=ttk.LabelFrame(w,text="Adicionar evidência anotada");ref.pack(fill="x",padx=18,pady=6)
    url=tk.StringVar();ttk.Label(ref,text="URL da referência").pack(anchor="w",padx=8)
    ttk.Entry(ref,textvariable=url).pack(fill="x",padx=8,pady=4)
    checks={}
    b=ttk.Frame(ref);b.pack(fill="x",padx=8,pady=5)
    for t in TECNICAS:
        v=tk.BooleanVar();checks[t]=v;ttk.Checkbutton(b,text=t,variable=v).pack(side="left",padx=3)
    lista=ttk.Treeview(w,columns=("url","tecnicas"),show="headings",selectmode="browse",height=7)
    for c,label,largura in [("url","Fonte",450),("tecnicas","Técnicas anotadas",280)]:
        lista.heading(c,text=label);lista.column(c,width=largura)
    lista.pack(fill="both",expand=True,padx=18,pady=8)
    status=tk.StringVar(value="Nenhuma evidência.")
    ttk.Label(w,textvariable=status).pack(anchor="w",padx=18)
    def atualizar():
        lista.delete(*lista.get_children())
        for i,r in enumerate(referencias):lista.insert("","end",iid=str(i),values=(r["url"],", ".join(r["tecnicas"])))
        status.set(f"{len(referencias)} URL(s) normalizadas. Frequência não prova eficácia.")
    def adicionar():
        try:
            u=canonical_url(url.get());ts={k for k,v in checks.items() if v.get()}
            if not ts:raise ValueError("Selecione pelo menos uma técnica.")
            r=next((r for r in referencias if r["url"]==u),None)
            if r:r["tecnicas"]=sorted(set(r["tecnicas"])|ts)
            else:
                if len(referencias)>=500:raise ValueError("Limite de 500 referências.")
                referencias.append({"url":u,"tecnicas":sorted(ts)})
            atualizar();url.set("")
            for v in checks.values():v.set(False)
        except Exception as e:messagebox.showerror("Evidência",str(e),parent=w)
    ttk.Button(ref,text="Adicionar / reunir técnicas",command=adicionar).pack(anchor="w",padx=8,pady=4)
    def remover():
        if lista.selection():referencias.pop(int(lista.selection()[0]));atualizar()
    def concluir():
        try:p=montar({k:v.get() for k,v in campos.items()},fatos.get("1.0","end-1c"),referencias)
        except Exception as e:messagebox.showerror("Missão",str(e),parent=w);return
        w.destroy();receber(p)
    rodape=ttk.Frame(w);rodape.pack(fill="x",padx=18,pady=10)
    ttk.Button(rodape,text="Remover referência",command=remover).pack(side="left")
    ttk.Button(rodape,text="Gerar receitas",command=concluir).pack(side="right",padx=5)
    ttk.Button(rodape,text="Cancelar",command=w.destroy).pack(side="right")
