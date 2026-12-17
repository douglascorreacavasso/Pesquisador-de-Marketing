# Pesquisador de Marketing — consolidação V2.2 (17/12/2026)

Autor: Douglas Corrêa Cavasso. Projeto independente do ecossistema Marketron.
Repositório: https://github.com/douglascorreacavasso/Pesquisador-de-Marketing
Branch de trabalho: revisao/reconstrucao-v2-20261217. Preservar main, a bancada Tkinter, contratos anteriores e identidade oficial até aprovação.

## 1. Objetivo e fronteiras
Investigar publicações, produtos, concorrentes e técnicas de marketing; construir fichas navegáveis e hipóteses rastreáveis; abstrair estratégias para adaptação original aos produtos próprios. Marketron gerencia missões; VA fornece fatos comerciais; Criador produz; Publicador distribui; Analista mede campanhas próprias. Não inferir vendas de concorrentes nem prometer sucesso por popularidade. Sem IA obrigatória ou cobrança por padrão. Sem publicação automática.

## 2. Arquitetura e fluxo
Missão/briefing → descoberta de referências (Pesquisador V4 ou SearXNG) → revisão de autorização → importação/coleta permitida → normalização e deduplicação → extração textual e referências multimídia → análise de indícios → revisão humana → agrupamento de técnicas → receita abstrata → adaptação com fatos VA → ResearchPack/Marketron → Criador → aprovação → Publicador → Analista → feedback versionado.
Fallback: importação manual e operação local sem outros serviços. Falhas e indisponibilidades explícitas. Não armazenar credenciais nos pacotes. URL original, origem, data de coleta, direitos, método e hashes preservados.

## 3. Inventário de motores (metas, não declaração de implantação)
|Nº|Motor|Base/candidatos|
|---:|---|---|
|01|Pesquisa textual|Pesquisador V4, SearXNG|
|02|Pesquisa reversa de fotografias|Search by Image|
|03|Pesquisa visual de produtos|OpenCV, ImageHash|
|04|Pesquisa social|Scrapy, Playwright, 4CAT|
|05|Páginas dinâmicas|Playwright|
|06|Extração de postagens|Trafilatura, parser próprio|
|07|Fotografias/galerias|Gallery-dl|
|08|Vídeos|YT-DLP|
|09|Legendas|Instaloader, Trafilatura|
|10|OCR|Tesseract, OTA|
|11|Decomposição de vídeos|FFmpeg, VID&A|
|12|Regiões|OTA, OCROTA, ÍRIS|
|13|Comparação de produtos|OpenCV, scikit-image|
|14|Duplicações|ImageHash, SHA-256, URLs|
|15|Estratégias|MRC, regras|
|16|Composição visual|CIS|
|17|Mimetismo estratégico|OCROTA, MRC|
|18|Automação|RIP Studio|
|19|Biblioteca|SQLite, rede especializada|
|20|Dossiês|Motor próprio|
|21|Similaridade semântica visual|OpenCLIP, FAISS (opcional)|
|22|Similaridade textual|Sentence Transformers (opcional)|
|23|Transcrição|Whisper, VID&A (opcional)|
|24|Cenas|PySceneDetect|
|25|Paletas|OpenCV, ColorThief|
|26|Estruturas de copy|MRC, spaCy|
|27|Técnicas persuasivas|MRC, regras|
|28|CTA|spaCy, MRC|
|29|Tendências|Fontes autorizadas|
|30|Bibliotecas de anúncios|Meta, Google, TikTok; acesso permitido|
|31|Monitoramento|Changedetection.io|
|32|Histórico|SQLite, DuckDB|
|33|Padrões recorrentes|MRC, scikit-learn|
|34|Rede de conhecimento|NetworkX|
|35|Aprendizado|MNEMOS, River|
|36|Alternativas|GÊNESIS|
|37|Hipóteses|HEUREKA|
|38|Otimização|ATLAS|
|39|Validação|CERBERUS, PTSA|
|40|Integridade|SHA-256, proveniência|

## 4. Interface e identidade
Mimetismo funcional de Karakeep (galeria, navegação e ficha), Tropy (investigação fotográfica), 4CAT (pesquisa modular), Linkwarden (arquivo) e FiftyOne (comparação). Não importar código AGPL indiscriminadamente; revisão de licenças e dependências antes de distribuir. Proposta visual V2: fundo #0B161E, navegação #0E1D25, painéis #13252E, turquesa #72F6DA, âmbar #F4BF76, texto #E8F4F3, secundário #91ADB3. Ícone proposto de lupa e linha de evolução separado do ícone oficial V1.3 (#22D3EE); não substituir sem aprovação. Interface de pesquisa central, navegação lateral, galeria e painel de propriedades.
Bancadas alvo: central, fotografia, redes sociais, inteligência comercial, galeria, laboratório visual, estratégico, mimetismo, biblioteca, mapa de conhecimento, dossiês, automação, aprendizado, integrações, aula e diagnóstico. A central experimental V2.2 cobre busca local/externa, galeria, importação, laboratório estratégico, comparação visual, dossiês, aula isolada e diagnóstico. Demais bancadas são plano, não funções concluídas.

## 5. Ficha, persistência e contratos
Cada ficha: título, URL original, plataforma, autor/data quando identificados, licença/direitos, origem da captura, fotos/galeria/vídeo como referências ou arquivos autorizados, legenda/copy/hashtags quando autorizadas, link comercial verificado, indícios estratégicos, método, revisão, comparação e notas. Campos ausentes são desconhecidos. Conteúdo integral somente com autorização de armazenamento; redistribuição exige autorização própria. Sem autorização: metadados mínimos e links. Não baixar mídia protegida nem contornar login/bloqueios. SQLite V2.1 separado do banco legado: registros, eventos e deduplicação URL/conteúdo. Migração explícita futura, backup e reversão. ResearchPack do acervo experimental ainda não equivale ao contrato Marketron V1. Envelope oficial deve conter schema_version, kind, message_id, correlation_id, producer, created_at, campaign_id, product_id/revision, parent_message_ids, payload, assets e policy. Validar consumidores e hashes antes de marcar integração pronta.

## 6. Desenvolvimento e execução
Manter `python -m app` como entrada antiga. Central experimental: `python -m pip install -r requirements.txt` e `python -m app.central_v22` (Python 3.10+). Somente loopback; banco separado; porta padrão 8765; SearXNG opcional no loopback via porta configurada; resultados são referências não verificadas. A central reutiliza app/descoberta_v3.py para SearXNG, Trafilatura e ImageHash e o núcleo de acervo da entrega V2.1. Comparação local com pHash é similaridade heurística, não identificação certa de produto. Dados de aula isolados; nunca importar exemplos como acervo real. UI V2.2 experimental; não é a cópia byte a byte da UI V2.1.
Testar: `python -m unittest discover -s tests -v`. V2.1 local: 10 testes passaram novamente em 17/12/2026; CI V2.2 a verificar. V5 anterior possui CI registrada em DOCUMENTA-O-BASE. Sem homologação de Windows, conectores reais, captura da nova central ou instalador EXE/MSI nesta revisão.

## 7. Ordem de implementação e encerramento
R1: publicar código/planejamento preservando branches; testar central e integração dos adaptadores. R2: missões, pesquisa real autorizada, proveniência, revisão e upgrade referência→autorizado; auditoria de segurança e licenças. R3: Playwright, OCR, mídia, comparação e exportação autorizadas; testes de rede simulada e real. R4: receitas, mimetismo, contratos Marketron/VA/Criador/Analista e memória, sem sobrescrever legado. R5: corpus autorizado (30 referências, 5 técnicas, 3 canais), 20 classificações com gabarito, 10 adaptações, teste de replays, ausência de fonte, cancelamento, teste ponta a ponta. R6: telas reais e DPI 100/125/150, instalação limpa Windows, ícone único, instalador EXE/MSI com atualização, rollback e logs; index raiz somente para download quando houver release. Seguir PROTOCOLO.md e PTSA_PROTOCOLO_V1.0.md; não declarar conclusão sem evidência.

## 8. Documentos históricos e fontes
Preservar especificação funcional V1, arquitetura combinada V4, catálogo open-source, rodada V5 e identidade V1.3 já registrados em ambos os repositórios. Esta revisão complementa, não revoga, esses documentos.

---

## Anexo A — levantamento tecnológico da proposta V2
# Pesquisador de Marketing — V2 | Levantamento e proposta de integração
17/12/2026 • Revisão local, não publicada.

## Base selecionada
Karakeep: referência principal para navegação, busca persistente, cartões, marcadores e ficha de evidência. Tropy: referência complementar para inspeção de imagens, metadados e notas. 4CAT: candidato prioritário para reaproveitamento de processadores e arquitetura de captura por tarefas. Linkwarden: preservação e referências. O protótipo é código próprio HTML/CSS/JS inspirado nessas estruturas, não um fork nem uma mesclagem executada. Preservar V0.2 (SQLite, experiências, modo aula, CLI e testes) até demonstrar equivalência.

## Inventário de candidatos — GitHub
P0 = núcleo prioritário; P1 = expansão; P2 = opcional. Todos ainda precisam de fixação de versão, auditoria de licença e ensaios de integração.

| Projeto / fonte | Uso | Prioridade e abordagem |
|---|---|---|
| [Karakeep](https://github.com/karakeep-app/karakeep) | Acervo de links, notas, mídia, busca e OCR | P0, referência visual; AGPL-3.0, avaliar fork apenas se compatível |
| [4CAT](https://github.com/digitalmethodsinitiative/4cat) | Captura de conjuntos de dados e processadores | P0, módulos/adaptador; MPL-2.0 |
| [Tropy](https://github.com/tropy/tropy) | Organização de fotografias e anotações | P0, referência visual; avaliar licença para código |
| [Linkwarden](https://github.com/linkwarden/linkwarden) | Coleções, arquivamento, anotações | P1, serviço ou referência; AGPL-3.0 |
| [SearXNG](https://github.com/searxng/searxng) | Metabusca | P0, API JSON em instância configurada |
| [Scrapy](https://github.com/scrapy/scrapy) | Coleta estruturada com fila e limites | P0, biblioteca |
| [Playwright Python](https://github.com/microsoft/playwright-python) | Renderização de páginas dinâmicas autorizadas | P0, biblioteca |
| [Trafilatura](https://github.com/adbar/trafilatura) | Texto, metadados e links | P0, biblioteca |
| [Search by Image](https://github.com/dessant/search-by-image) | Pesquisa reversa orientada pelo usuário | P1, extensão/fluxo; não API universal |
| [ArchiveBox](https://github.com/ArchiveBox/ArchiveBox) | Preservação de páginas autorizadas | P1, serviço opcional |
| [Browsertrix](https://github.com/webrecorder/browsertrix) | Captura e arquivamento de páginas complexas | P2, serviço opcional |
| [YT-DLP](https://github.com/yt-dlp/yt-dlp) | Mídia e metadados quando permitido | P1, processo separado |
| [Instaloader](https://github.com/instaloader/instaloader) | Mídia e legendas do Instagram quando permitido | P2, adaptador condicionado às regras da plataforma |
| [Tesseract](https://github.com/tesseract-ocr/tesseract) | OCR em imagens | P1, binário separado |
| [OpenCV](https://github.com/opencv/opencv) | Cor, regiões, comparação | P1, biblioteca |
| [ImageHash](https://github.com/JohannesBuchner/imagehash) | Duplicatas perceptuais | P0, biblioteca |
| [FiftyOne](https://github.com/voxel51/fiftyone) | Inspeção de acervos e similaridade | P2, laboratório e referência |
| [OpenCLIP](https://github.com/mlfoundations/open_clip) | Vetores de imagens e textos | P2, IA local opcional; revisar licença dos pesos |
| [FAISS](https://github.com/facebookresearch/faiss) | Busca de vizinhos em vetores | P2, biblioteca; testar Windows/CPU |
| [Sentence Transformers](https://github.com/huggingface/sentence-transformers) | Busca semântica | P2, IA opcional |
| [Whisper](https://github.com/openai/whisper) | Transcrição | P2, IA local opcional |
| [PySceneDetect](https://github.com/Breakthrough/PySceneDetect) | Detecção de mudanças de cena | P1, biblioteca |
| [Changedetection.io](https://github.com/dgtlmoon/changedetection.io) | Monitoramento autorizado de páginas e mudanças | P1, serviço |
| [Advertools](https://github.com/eliasdabbas/advertools) | Palavras-chave, SEO e operações de marketing | P1, biblioteca |
| [SerpBear](https://github.com/towfiqi/serpbear) | Posição em mecanismos de busca | P2, serviço; dados podem exigir fornecedor |
| [NetworkX](https://github.com/networkx/networkx) | Grafo de relacionamentos entre evidências e técnicas | P1, biblioteca |

## Projetos fora do GitHub (repositório canônico ou distribuição independente)
| Projeto | Local | Uso |
|---|---|---|
| gallery-dl | [Codeberg](https://codeberg.org/mikf/gallery-dl) | Galerias autorizadas; migração confirmada pelo [README anterior](https://github.com/mikf/gallery-dl) |
| FFmpeg | [site oficial e Git próprio](https://ffmpeg.org/download.html) | Frames, áudio, miniaturas, legendas; LGPL/GPL conforme build |
| SQLite | [Fossil oficial](https://www.sqlite.org/src/doc/trunk/README.md) | Banco mestre local; FTS5 para busca textual |
| Recoll | [distribuição oficial / Framagit](https://recoll.org/pages/download.html) | Indexação de documentos locais, alternativa ao FTS5 |
| digiKam | [documentação oficial](https://docs.digikam.org/pt_BR/left_sidebar/similarity_view.html) | Referência de similaridade visual e duplicações |

## Fontes de anúncios (serviços de consulta, não código aberto)
- [Meta Ad Library](https://business.facebook.com/ads/library): consultar anúncios disponibilizados; não presumir que a API libera todo anúncio comercial.
- [Google Ads Transparency Center](https://adstransparency.google.com/?region=BR): consulta de anúncios disponíveis por região.
- [TikTok Creative Center](https://ads.tiktok.com/business/creativecenter/tiktok-topads-spotlight/pc/pt): inspiração e referências selecionadas, não amostra representativa de todo o mercado.

## Design e arquitetura
Identidade proposta: fundo #0B161E, navegação #0E1D25, cartões #13252E, destaque #72F6DA, dourado #F4BF76, texto #E8F4F3. Ícone novo: lente + curva ascendente; SVG, PNG e ICO incluídos. É uma proposta alternativa ao ícone existente; não substitui o original automaticamente.

Uma aplicação e um instalador, com motores internos por bibliotecas e serviços opcionais supervisionados localmente, em vez de tentar colar todos os códigos. Adaptadores recebem tarefas tipadas; fila controla timeout, limites por fonte, cancelamento e retries limitados; resultados normalizados por URL canônica e hash. Banco e cache local únicos para os dados próprios; serviços auxiliares podem manter bancos internos isolados. O motor de política decide se pode guardar somente link/metadados, captura autorizada ou mídia autorizada. Sem contornar paywall, DRM, autenticação ou bloqueios. Evidências e hipóteses são separadas. O acesso a código aberto não concede direitos sobre o conteúdo coletado.

Contrato de ficha futuro: ID, fonte, URL canônica, anunciante, tipo, datas de publicação/coleta, mídia referenciada, legenda, copy, CTA, hashtags, link comercial, métricas observadas com origem, hipótese estratégica, nível de confiança, licença/permissão, hash, notas e versões. Exportação de ResearchPack versionado a Marketron/Criador, feedback do Analista, VA como cadastro mestre. O exportador atual é somente ResearchPackPreview.

Programas próprios candidatos a adaptadores: Pesquisador V4, MRC, OTA, OCROTA, CIS, ÍRIS, VID&A, RIP Studio, MNEMOS, GÊNESIS, HEUREKA e CERBERUS, sem assumir que interfaces já existem. Mimetismo de estratégias = abstrair mecanismos e recriar peças originais, não copiar anúncios de terceiros.

## Sequência de integração e evidências
1. Inventariar o app V0.2 e testes; estabelecer baseline, preservar dados e preparar migração com rollback. Registrar licenças SPDX, versões/commits, hashes e avisos.
2. Reusar a interface protótipo em janela desktop (avaliar PySide6 ou WebView2) preservando as rotinas Python. Ligar SQLite/FTS5, importação e exportação idempotentes.
3. Ligar SearXNG, Scrapy, Playwright e Trafilatura; validar busca contra fixtures e fontes autorizadas. Instância SearXNG deve habilitar JSON; chaves e quotas variam por serviço.
4. Ligar ImageHash, OpenCV, Tesseract, gallery-dl, yt-dlp e FFmpeg; testar mídia própria, duplicações, erros e permissões. Adicionar 4CAT por conjuntos de dados e processadores selecionados.
5. Ligar MRC/CIS/OTA/OCROTA, VID&A e demais auxiliares com contratos e fallback. IA opcional, desligada por padrão; CPU/GPU sob orçamento de recursos. Não redistribuir pesos sem revisar licenças.
6. Homologar instalador Windows, atualizações e rollback, screenshots reais, logs e regressão seguindo PTSA. Critérios propostos: 100% dos testes críticos, zero perda de dados nos testes de migração, zero segredos exportados, nenhum download indevido, tempos medidos e precisão avaliada em corpus rotulado. Não há resultados desses testes ainda.

## Licenciamento
Karakeep e Linkwarden são AGPL-3.0; 4CAT informa MPL-2.0. Antes de distribuir, verificar compatibilidade da licença escolhida para o projeto, dependências e pesos, preservar atribuições e disponibilizar código-fonte correspondente quando exigido. Usar serviço isolado não é garantia automática de ausência de obrigações. Não foi feita auditoria completa de todas as licenças.


## Anexo B — registro histórico da entrega local V2.1
# Pesquisador de Marketing V2.1 — núcleo local funcional

Revisão independente, não publicada. Mantém o ícone e a paleta do protótipo anterior; a versão anterior permanece em `web/aula.html`. Não é uma mesclagem do repositório V0.2: seus dados, código e contratos permanecem intactos. A nova base usa apenas a biblioteca padrão do Python 3.10+ (navegador do usuário para interface).

## Executar
1. Extraia todo o ZIP em uma pasta.
2. No Windows com Python 3.10+ instalado, execute `INICIAR_WINDOWS.bat` ou `py -3 server.py`. Em outros sistemas, `python3 server.py`.
3. O servidor escuta exclusivamente em `127.0.0.1:8765`, e abre a interface no navegador. Encerre com Ctrl+C. O acervo começa vazio; o modo aula tem exemplos fictícios separados.
4. Banco por padrão: `%LOCALAPPDATA%\PesquisadorMarketingV21\acervo.sqlite` no Windows (ou `~/.local/share/PesquisadorMarketingV21/acervo.sqlite`). Use `--db CAMINHO` para um banco separado. Não há migração automática do V0.2. Faça backup do banco com servidor desligado.
5. Para pesquisa web, configure uma instância SearXNG confiável e habilite `json` na configuração de formatos de pesquisa. Antes de iniciar, no CMD: `set PM_SEARXNG_URL=http://localhost:8080` (substitua pela sua instância). A integração usa `/search?q=...&format=json`. Documentação oficial: https://docs.searxng.org/dev/search_api. A consulta só é enviada quando solicitada. Sem configuração, não há pesquisa web; sem coleta automática de mídia.

## Implementado
- API local com validação de Host, token de sessão e sem CORS aberto; SQLite persistente; registro de importações; deduplicação de URL retirando parâmetros comuns de rastreamento e fragmento.
- Referências de pesquisa SearXNG sob demanda, importação manual, importação JSON apenas como referência e extração de HTML local sem executar scripts. Limite de 1 MB no HTML e 200 registros por lote. Links de imagens/vídeos não são baixados. Texto integral extraído (limitado a 50 mil caracteres) só se o usuário declarar autorização; sem autorização, guarda referência e metadados essenciais. O parser não reconstrói páginas JS nem identifica automaticamente link comercial, autor ou data ausentes.
- Seis regras de indícios textuais em português, ficha de evidência, favoritos, notas, comparação de padrões e exportação ResearchPack experimental. Não comprova eficácia nem substitui análise humana. Exportação inclui todos os conteúdos autorizados, portanto revise antes de compartilhar.
- Acervo real separado do modo aula; importação de itens marcados como demonstração é recusada. Não há avaliação externa dos direitos declarados.

## Testes
`python -m unittest discover -s tests -v` — 10 testes aprovados, incluindo HTTP real via Python, SQLite persistente e adaptador SearXNG com resposta simulada. Teste opcional de navegador: `python tests/browser_test.py` (requer Playwright e Chromium). No ambiente de desenvolvimento, a navegação direta do Chromium ao localhost foi bloqueada; o teste de interface passou com `PM_BROWSER_BRIDGE=1` encaminhando requisições para a API HTTP real por Python. As capturas são da execução com registros sintéticos, não resultados comerciais. Nenhum acesso a instância SearXNG real foi comprovado. O Windows e o BAT não foram homologados. Não há EXE/MSI.

## Próximas rodadas
- Upgrade explícito de referência para conteúdo autorizado (atualmente a duplicação é recusada, sem sobrescrever evidências), exclusão/retenção e migração do V0.2.
- Integrar Trafilatura e Playwright com fontes autorizadas; mídia com Gallery-dl e YT-DLP quando permitido; similaridade visual, OCR, comparação de produtos e fluxo de pesquisa reversa.
- Contratos do Marketron e demais programas, exportação multimídia, validação de licenças, testes reais de conectores e instalador Windows. A versão atual não executa os 40 motores previstos.

