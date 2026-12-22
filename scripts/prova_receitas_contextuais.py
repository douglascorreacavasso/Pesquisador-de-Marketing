"""Benchmark sintético sem rede: hipóteses anotadas, não previsão de conversão."""
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory
import argparse
import json
from urllib.parse import urlsplit
from app.rede import Rede
from app.selecao_receitas import LaboratorioReceitas, OBJETIVOS

TREINO=("ceramica","encadernacao","organizador","regua","porta-copos","muda")
TESTE=("luminaria","panela","porta-lapis","jarro")
TECS={"faq":"faq","demonstracao":"demonstração","educativo":"educativo","oferta":"oferta","comparacao":"comparação"}

def fixture(tema,objetivo,cenario):
    preferida=OBJETIVOS[objetivo]
    alternativa="educativo" if preferida in {"faq","comparacao","oferta"} else "faq"
    ns={}
    for r in TECS:
        ns[r]=(2,2) if r==preferida else ((3,2) if r==alternativa else (1,1))
    cond=eq=True
    if cenario==0:
        ns[preferida]=(4,3)
        ouro=preferida
    elif cenario==1:
        ns[preferida]=(5,1)
        ns[alternativa]=(3,3)
        ouro=alternativa
    elif cenario==2:
        ns[preferida]=(3,1)
        ns[alternativa]=(4,3)
        ouro=alternativa
        if preferida=="oferta":cond=False
        if preferida=="comparacao":eq=False
    else:
        # Contraprova de interpretação: múltiplas páginas no mesmo host podem
        # documentar versões distintas. O aprendizado não deve inferir que o
        # host é sempre repetição; juiz declara a pertinência nesta variante.
        ns[preferida]=(5,1);ns[alternativa]=(3,3);ouro=preferida
    refs=[]
    for r,(n,hosts) in ns.items():
        for j in range(n):
            refs.append({"tecnicas":[TECS[r]],
                         "url":f"https://{tema}-{r}-{j%hosts}.invalid/{objetivo}/{cenario}/{j}"})
    return {"tipo":"pesquisa_estrategica","produto":{"id":tema,"revisao":"sintetica","nome":tema,
             "fatos":["A ficha contém detalhes técnicos confirmados nesta simulação."],"cta":"Ver ficha"},
            "referencias":refs,"contexto_receitas":{"objetivo":objetivo,"condicao_confirmada":cond,"criterios_equivalentes":eq}},ouro

def versoes(temas, cenarios):
    for tema in temas:
        for obj in OBJETIVOS:
            for modo in cenarios:
                d,ouro=fixture(tema,obj,modo)
                yield tema,obj,modo,d,ouro

def met(cases,k):
    return {"acerto_top1":mean(r[k][0]==r["ouro"] for r in cases),
            "mrr":mean(1/(r[k].index(r["ouro"])+1) if r["ouro"] in r[k] else 0 for r in cases)}

def main(out):
    assert not (set(TREINO)&set(TESTE))
    tr=set();rs=set()
    with TemporaryDirectory() as tmp:
        rede=Rede(tmp,"pesquisador-marketing");lab=LaboratorioReceitas(rede)
        for tema,obj,modo,d,ouro in versoes(TREINO,(0,1,2)):
            tr.update(urlsplit(r["url"]).hostname for r in d["referencias"])
            p=lab.sugerir(d,tema);ok=[v["id"] for v in p["ordem_experimental"]]
            for rec in ok:
                eid=lab.observar(d,rec,tema,f"{tema}/{obj}/{modo}/{rec}")
                assert rede.avaliar(eid,1 if rec==ouro else -1)
        estado=rede.resumo()
        grupos={}
        for fase,cen in (("reserva",(0,1,2)),("estresse_mesmas_familias",(3,))):
            cases=[]
            for tema,obj,modo,d,ouro in versoes(TESTE,cen):
                rs.update(urlsplit(r["url"]).hostname for r in d["referencias"])
                p=lab.sugerir(d,tema)
                cases.append({"tema":tema,"objetivo":obj,"cenario":modo,"ouro":ouro,
                              "frequencia":p["ordem_frequencia_nativa"],"regra":p["ordem_regra"],
                              "aprendido":[x["id"] for x in p["ordem_experimental"]],"excluidas":p["excluidas"]})
                assert not(set(p["excluidas"])&set(cases[-1]["aprendido"]))
            grupos[fase]={"n":len(cases),"metricas":{k:met(cases,k) for k in ("frequencia","regra","aprendido")},"casos":cases}
        assert rede.resumo()==estado and not (tr&rs)
    rel={"escopo":"Fixture própria com avaliações programadas como oráculo, sem campanha, faturamento, pessoas ou rede.",
         "temas_treino":TREINO,"temas_reserva":TESTE,"hosts_sem_intersecao":[len(tr),len(rs)],
         "rede_efetiva":estado,"coortes":grupos,
         "limite":"Mede adequação a anotações sintéticas. Consultas não treinam automaticamente; não mede impacto comercial."}
    out.mkdir(parents=True,exist_ok=True)
    (out/"resultado.json").write_text(json.dumps(rel,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v["metricas"] for k,v in grupos.items()},ensure_ascii=False,indent=2))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("saida",type=Path);main(p.parse_args().saida)
