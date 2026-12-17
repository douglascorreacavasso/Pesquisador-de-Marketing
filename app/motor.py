import json
from .receitas import pesquisar
from collections import defaultdict
from urllib.parse import urlsplit

def processar(texto):
    if texto.lstrip().startswith('{'):
        return pesquisar(json.loads(texto))
    tecnicas = defaultdict(set)
    for linha in texto.splitlines():
        if not linha.strip():
            continue
        fonte, separador, termos = linha.partition("|")
        fonte = fonte.strip()
        url = urlsplit(fonte)
        if not separador or url.scheme not in ("http","https") or not url.hostname:
            raise ValueError("Cada linha deve ter uma URL e técnicas após |.")
        for termo in termos.split(","):
            if termo.strip():
                tecnicas[termo.strip().casefold()].add(fonte)
    return {"tecnicas":[{"tecnica":t,"referencias_distintas":len(f),"fontes":sorted(f)}
            for t,f in sorted(tecnicas.items(),key=lambda p:(-len(p[1]),p[0]))],
            "limite":"Contagem de referências cadastradas, não prova de eficácia nem pesquisa automática."}
