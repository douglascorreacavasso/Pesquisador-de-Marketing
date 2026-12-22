# Pesquisador de Marketing · seleção contextual experimental

Esta extensão compara **rascunhos de receita** do ResearchPack nativo. A aplicação não busca URLs, não contacta ninguém, não roda campanha e não interpreta popularidade de um anúncio como eficácia. O ResearchPack, a janela padrão e o instalador mantêm o comportamento anterior.

O contexto contém objetivo controlado e referências anotadas previamente. O motor conta referências distintas/hospedagens e usa apenas avaliações explícitas da Rede SQLite original. Não promove oferta sem condição comercial declarada nem comparação sem dados equivalentes declarados, mesmo se o histórico favorecer a opção. Declaração do operador não é checagem de fato: revise antes de qualquer uso. Host distinto não prova independência, e documentos no mesmo host não são necessariamente duplicados.

## Usar no laboratório

Acrescente este campo no JSON já usado por `pesquisa_estrategica`:

```json
{"contexto_receitas":{"objetivo":"mostrar","condicao_confirmada":false,"criterios_equivalentes":false}}
```

Objetivos: `duvidas`, `mostrar`, `educar`, `condicao`, `comparar`.

```sh
python -m app --entrada pedido.json --triagem-receitas --grupo-receita minha-serie-01
python -m app --entrada pedido.json --observar-receita demonstracao --grupo-receita minha-serie-01 --chamada-id observacao-001
python -m app --avaliar EVENTO 1
```

O primeiro comando só compara rascunhos. O segundo anota a inspeção de uma receita elegível; avaliar positivamente é uma ação separada. Use `-1` para rejeitar. Avaliações da busca original ou de outros serviços não treinam este ranking. Sem dois grupos similares e confirmados, retorna a regra fixa. A consulta pode excluir o grupo atual, para não reapresentar sua própria avaliação como prova independente.

A extensão salva apenas objetivo/rótulo de receita, contagens truncadas, sinal de concentração, HMAC local do grupo e IDs de evento. Nada de URLs, produto ou texto dos exemplos no novo registro, e nenhuma mudança no pacote exportado pelo fluxo antigo de análise. A chave HMAC jamais é copiada para a experiência publicada. Para reverter, não use as duas flags experimentais ou volte à main; as tabelas antigas não são apagadas. Para isolar o teste use `ESPECIALISTA_DADOS` apontando para uma pasta nova.

## Prova reproduzível e resultado desfavorável

```sh
PYTHONPATH=. python scripts/prova_receitas_contextuais.py /tmp/marketing-prova
python -m unittest discover -s tests -v
```

Fixture própria com decisões definidas no código, domínios reservados `.invalid`, seis temas de treino (90 contextos) e quatro temas distintos de reserva (60 casos). Todos os hosts de treino e reserva são disjuntos. Os rótulos simulam avaliação de adequação; não são feedback de compradores, conversões ou de campanhas reais.

| Método | Top‑1 na reserva de 60 | Top‑1 em 20 contraprovas |
|---|---:|---:|
| Frequência nativa (mesmas travas) | 66,7% | 100% |
| Regra contextual fixa | 46,7% | 100% |
| Ranking de feedback | 100% | 0% |

Na contraprova, várias páginas do mesmo host têm evidência legítima e distinta. A memória generalizou mal a preferência por variedade de hosts; MRR caiu a 0,5. É um **contraexemplo que impede promoção**. Preservar ranking padrão e, antes de reavaliar, anotar relações de independência entre fontes e utilidade direta de cada evidência. Nenhum aprendizado sobre conversão é reivindicado. Passaram 13/13 testes, inclusive CLI real, confirmação, bloqueios e preservação do ResearchPack.
