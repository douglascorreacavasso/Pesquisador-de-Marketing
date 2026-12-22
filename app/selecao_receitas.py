"""Pesquisador de Marketing: priorização local de hipóteses com feedback confirmado."""
from contextlib import closing
import json
from urllib.parse import urlsplit

from .receitas import pesquisar
from .rede import serial

VERSAO = "marketron-selecao-receitas/1"
OBJETIVOS = {"duvidas": "faq", "mostrar": "demonstracao", "educar": "educativo",
             "condicao": "oferta", "comparar": "comparacao"}

def _dados(entrada):
    if not isinstance(entrada,dict):raise ValueError("Use JSON pesquisa_estrategica.")
    ctx=entrada.get("contexto_receitas")
    if not isinstance(ctx,dict) or not isinstance(ctx.get("objetivo"),str) or ctx["objetivo"] not in OBJETIVOS:
        raise ValueError("Informe objetivo: duvidas, mostrar, educar, condicao ou comparar.")
    for k in ("condicao_confirmada","criterios_equivalentes"):
        if k in ctx and type(ctx[k]) is not bool:raise ValueError("Use true/false para as pré-condições.")
    pack=pesquisar(entrada)
    return pack,ctx


def _elegiveis(pack,ctx):
    return [r for r in pack["receitas"] if (r["id"]!="oferta" or ctx.get("condicao_confirmada") is True)
            and (r["id"]!="comparacao" or ctx.get("criterios_equivalentes") is True)]


def caracteristicas(r,ctx):
    hosts=len({urlsplit(u).hostname for u in r["fontes"]})
    n=r["referencias_distintas"]
    return {"objetivo":ctx["objetivo"],"receita":r["id"],"fontes":min(6,n),"hosts":min(4,hosts),
            "concentracao":float(round(1-hosts/max(1,n),3))}


def pontuacao_regra(x):
    # Diversidade de hospedagem é só indício de concentração, não independência.
    return .55*float(OBJETIVOS[x["objetivo"]]==x["receita"])+.22*min(3,x["hosts"])/3+.15*x["fontes"]/6-.18*x["concentracao"]


class LaboratorioReceitas:
    def __init__(self,rede):
        self.rede=rede
        with closing(rede.conectar()) as c,c:
            c.execute("""CREATE TABLE IF NOT EXISTS receita_triagem_contexto(
                evento TEXT PRIMARY KEY REFERENCES experiencias(id), versao TEXT NOT NULL,
                grupo TEXT NOT NULL, sinais TEXT NOT NULL)""")

    def observar(self,entrada,receita_id,grupo,chamada=None):
        """Anota inspeção de rascunho, não ação executada nem avaliação automática."""
        pack,ctx=_dados(entrada)
        if not isinstance(grupo,str) or not grupo.strip() or len(grupo)>96:
            raise ValueError("Informe um grupo de pesquisa sem dados pessoais.")
        r=next((r for r in _elegiveis(pack,ctx) if r["id"]==receita_id),None)
        if r is None:raise ValueError("Receita ausente ou sem a pré-condição declarada.")
        x=caracteristicas(r,ctx);g=self.rede._hash(["grupo-receita-v1",grupo.strip()])
        # Usar experiência e feedback nativos, mas nunca passar texto, URL ou marca.
        eid=self.rede.observar("revisar_receita_contextual_"+receita_id,{"grupo":g,"sinais":x},
                               {"receita":receita_id,"saida":"rascunho_sem_execucao"},chamada_id=chamada)
        with closing(self.rede.conectar()) as c,c:
            c.execute("INSERT OR IGNORE INTO receita_triagem_contexto VALUES(?,?,?,?)",(eid,VERSAO,g,serial(x)))
            n="receita_contextual:"+receita_id
            self.rede._no(c,n,"receita")
            c.execute("INSERT OR IGNORE INTO arestas VALUES(?,?,?,0,1)",("evento:"+eid,n,"rascunho_revisado"))
        return eid

    def _feedback(self):
        with closing(self.rede.conectar()) as c,c:
            rs=c.execute("""SELECT x.grupo,x.sinais,a.nota FROM receita_triagem_contexto x
             JOIN avaliacoes a ON a.evento=x.evento
             WHERE x.versao=? ORDER BY a.criado_em DESC,x.evento LIMIT 3000""",(VERSAO,)).fetchall()
        return [(g,json.loads(s),n) for g,s,n in rs]

    def sugerir(self,entrada,grupo=None):
        pack,ctx=_dados(entrada)
        elegiveis=_elegiveis(pack,ctx)
        rows=self._feedback()
        excluir=self.rede._hash(["grupo-receita-v1",grupo.strip()]) if isinstance(grupo,str) and grupo.strip() else None
        lisa=[]
        for r in elegiveis:
            x=caracteristicas(r,ctx);reg=pontuacao_regra(x);viz={}
            for g,v,n in rows:
                if g==excluir or x["receita"]!=v["receita"] or x["objetivo"]!=v["objetivo"]:continue
                d=abs(x["hosts"]-v["hosts"])/4+abs(x["fontes"]-v["fontes"])/6+abs(x["concentracao"]-v["concentracao"])
                if d>.55:continue
                if g not in viz or d<viz[g][0]:viz[g]=(d,n)
            # Shrinkage robusto: cada grupo tem no máximo um voto e o prior
            # zero evita que uma única opinião faça a receita disparar.
            w=[(1/(.25+d),n) for d,n in viz.values()]
            ev=sum(a*n for a,n in w)/(4+sum(a for a,_ in w)) if len(viz)>=2 else 0.
            lisa.append({"id":r["id"],"regra":round(reg,6),"nota_experimental":round(reg+.75*ev,6),
                         "apoio_de_grupos":len(viz),"rotulo":"hipotese_a_revisar"})
        lisa.sort(key=lambda x:(-x["nota_experimental"],x["id"]))
        return {"schema":VERSAO,"objetivo":ctx["objetivo"],"ordem_experimental":lisa,
            "ordem_regra":[x["id"] for x in sorted(lisa,key=lambda y:(-y["regra"],y["id"]))],
            "ordem_frequencia_nativa":[r["id"] for r in elegiveis],
            "excluidas":[r["id"] for r in pack["receitas"] if r not in elegiveis],
            "aviso":"Somente hipóteses para revisão. Não comprova eficácia, origem independente ou condição comercial. ResearchPack preservado."}
