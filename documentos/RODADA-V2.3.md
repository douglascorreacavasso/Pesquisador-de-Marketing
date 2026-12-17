# Rodada V2.3 — 17/12/2026

## Diagnóstico e correção
CI V2.2 (50090020286): Ubuntu passou 22 testes; Windows falhou em 1 de 22 (WinError 32 ao remover SQLite temporário). Causa: contexto sqlite3.Connection faz commit/rollback, mas não fecha a conexão. Corrigido com contextlib.closing e transações explícitas para escrita. Regressão inclui exclusão do banco após operações; sem ignorar erros de limpeza.

## Entregas de código
- Missões persistentes em SQLite: objetivo, produto/revisão, CTA, fatos confirmados, evidências vinculadas. Revisão humana de técnicas antes de gerar receitas pela lógica existente app/receitas.py. Saída ResearchPack 1.0 do motor legado (não confundir com envelope transversal ainda pendente).
- Revisão da ficha e revogação de armazenamento: limpa texto, tags, indícios e revisão da evidência; cópias previamente exportadas não são apagadas. SQLite não oferece apagamento forense garantido por esta ação.
- Consultas manuais de redes sociais, Google Imagens, Lens, TinEye e bibliotecas de anúncios. Não há upload automático nem pesquisa reversa automatizada; o operador abre fontes autorizadas.
- Bancada de missões, seleção de evidências e exportação de receitas integrada à central. Ícone e entrada legada preservados. Novos testes de fechamento, persistência, revisão, revogação, receita e consultas.

## Matriz de encerramento
|Área|Situação|
|---|---|
|Acervo, HTML, pHash, indícios, missões e receitas|Código publicado; CI nova pendente|
|SearXNG/Pesquisador V4|Adaptadores; serviço real não homologado|
|Busca reversa e redes|Links manuais; integração automática pendente|
|OCR, mídia, Playwright, OTA/CIS/MRC|Pendente|
|Mimetismo visual, feedback e contrato Marketron completo|Pendente|
|DPI, telas reais, EXE/MSI, atualização e rollback|Pendente|

Branch de trabalho preservada; main não alterada. Não declarar conclusão antes da homologação. Próxima prioridade: verificar CI Windows e Linux, depois adaptadores multimídia e fluxo integrado.
