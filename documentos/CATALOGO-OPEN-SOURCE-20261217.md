# Catálogo de candidatos open source — 17/12/2026

Pesquisa de referências para reconstrução V2. P1 = prova prioritária, P2 = comparação/segunda etapa, P3 = especializada/opcional. Lista não exaustiva; links de projetos/documentação localizados ou candidatos complementares conhecidos, licença e revisão exata ainda precisam de auditoria. Nenhum download, instalação, fork ou integração é comprovado por esta lista. Verificar LICENSE/SPDX, dependências, pesos/modelos, segurança, plataforma, manutenção e termos de API antes de incorporar código ou redistribuir. Preferir CLI/API ou biblioteca compatível; licenças copyleft exigem avaliação própria. Manter núcleo local e sem IA generativa obrigatória.

| Projeto | Fonte | Aplicação | Prioridade |
|---|---|---|---|
| SearXNG | https://github.com/searxng/searxng | Metabusca textual/imagens; serviço local | P1 |
| Search by Image | https://github.com/dessant/search-by-image | Extensão de busca reversa em múltiplos motores; fluxo manual autorizado | P1 |
| Scrapy | https://github.com/scrapy/scrapy | Coleta estruturada de páginas autorizadas, filas e pipelines | P1 |
| Playwright | https://github.com/microsoft/playwright | Renderização de páginas dinâmicas e teste de interfaces | P1 |
| Trafilatura | https://github.com/adbar/trafilatura | Extração de texto principal e metadados | P1 |
| gallery-dl | https://github.com/mikf/gallery-dl | Coleção de imagens e metadados permitidos | P1 |
| yt-dlp | https://github.com/yt-dlp/yt-dlp | Extração de metadados, legendas e mídias permitidas | P1 |
| Instaloader | https://github.com/instaloader/instaloader | Postagens Instagram com legendas e mídias, sujeito a autorização e disponibilidade | P2 |
| Tesseract | https://github.com/tesseract-ocr/tesseract | OCR de textos dentro de imagens | P1 |
| OpenCV | https://github.com/opencv/opencv | Correspondência geométrica, cor, contornos, comparação | P1 |
| imagededup | https://github.com/idealo/imagededup | Duplicatas e comparação por hashes perceptivos | P1 |
| ImageXpert | https://github.com/SysAdminDoc/ImageXpert | Pesquisa reversa e fila de revisão; auditar maturidade | P2 |
| Visual Search | https://github.com/polysius/visual-search | Embeddings de produtos e busca vetorial; ML opcional, auditar modelos | P3 |
| OpenSEOSuite | https://github.com/Sushang-Agnihotri/OpenSEOSuite | Auditoria de lojas, concorrência, SERP; validar maturidade | P2 |
| Pesquisador V4 (próprio) | https://github.com/douglascorreacavasso/Pesquisador | Motor prioritário existente: POST /api/pq pesquisa_rapida | P1 |

## Plano de seleção e aceite
Usar primeiro Pesquisador V4 + busca reversa assistida + coleta autorizada. Dossiê com origem, mídias, copy permitida, hashes e campos de licença. Comparação semântica opcional, não requisito. Testes: 30 evidências autorizadas, três plataformas, 10 buscas por foto/texto, falha de fonte e deduplicação. Google Lens é serviço externo proprietário; não alegar API oficial universal ou download livre.

## Prova de integração
Registrar versão/commit, licença, interface, ambiente, entrada/saída, teste comparativo, latência, memória, falhas e rollback. Não declarar 100% sem evidência visual e funcional. Experiências de uso só entram no aprendizado quando registradas e validadas; não enviar dados privados ao repositório.
