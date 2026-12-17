# Pesquisador de Marketing

Fundação V0.1.0. Aplicação independente do ecossistema Marketron, sem IA obrigatória, sem chamadas externas nesta versão. Python 3.10+ e Tkinter (incluído na instalação padrão Windows). 

Executar: `python -m app`. Autoteste: `python -m app --autoteste`. Testes: `python -m unittest discover -s tests -v`.

Primeira bancada: Analisar técnicas cadastradas. Modo Aula com exemplo e sem persistência; modo real registra operações em SQLite local. Ícone próprio em identidade_visual, usado na janela. Não há instalador/release homologado, nem integração completa. Consulte [especificação](documentos/ESPECIFICACAO.md) e [arquitetura](documentos/ARQUITETURA-ECOSSISTEMA.md).

Autor: Douglas Corrêa Cavasso.

## V0.2 — rede especializada
Chamadas reais pela bancada e por `python -m app --entrada arquivo.txt --chamada-id ID` registram experiências, inclusive falhas. O modo aula e autoteste não gravam a rede. `--resumo-rede`, `--avaliar EVENTO 1` (ou -1) e `--exportar-experiencias pacote.json` operam localmente. O ID externo deduplica observações, não a execução; use apenas para chamadas determinísticas. Avaliação humana altera peso, não prova eficácia de marketing. Exportação SkillExperiencePack proposta, sem texto de entrada ou saída; Nerael ainda não importa. Sem pesquisa automática nesta rodada.

## Rodada V5 — prova de integração
Trafilatura e ImageHash em execução local; cliente SearXNG com teste HTTP simulado, não instância real. Busca reversa externa e coleta real de redes sociais pendentes.
Executar: `python -m app.descoberta_v3 --help`. Instalar dependências de desenvolvimento conforme requirements.txt. Arquitetura: [V4 combinada](documentos/ARQUITETURA-COMBINADA-V4-20261217.md). Testes em CI vinculados ao commit; não homologação. Sem alteração da entrada legada, sem release ou instalador novo.

## Central experimental V2.2 — 17/12/2026
Executar `python -m app.central_v22` (ou `INICIAR_CENTRAL_WINDOWS.bat`, exige Python e dependências). SearXNG opcional: `python -m app.central_v22 --searx-port 8080`. Banco próprio, sem migração automática; entrada legada preservada. Ficha, galeria, pesquisa, importação, comparação de fotografias, indícios, dossiê e diagnóstico. [Documentação consolidada](documentos/PESQUISADOR-MARKETING-V2.2.md). Ainda não é release homologada; UI e serviços externos a validar.

## V2.3
Missões persistentes, revisão humana, receitas, consultas manuais e correção de fechamento SQLite no Windows. [Rodada V2.3](documentos/RODADA-V2.3.md). Mesma entrada experimental `python -m app.central_v22`; sem migração automática ou homologação.

## V2.4
Bancada de mídia local autorizada: paleta, dimensões, SHA-256, OCR Tesseract e inspeção FFprobe opcionais. Instale esses executáveis separadamente e adicione ao PATH se desejar; Tesseract requer os idiomas selecionados. [Rodada V2.4](documentos/RODADA-V2.4.md). Sem download automático.

## V2.4.1 — pacote experimental
`python launcher.py` abre controlador desktop; `python launcher.py --smoke-test` valida o servidor local. Workflow separado para ensaios reais de mídia e geração experimental de instalador Windows. [Detalhes e limites](documentos/RODADA-V2.4.1.md). Sem release homologada.

## V2.5 — coleta e APIs oficiais
`python -m pip install -r requirements-web.txt` e `python -m playwright install chromium` (Linux); Windows usa Edge instalado. `python launcher.py`. CLI gallery-dl/yt-dlp opcionais no PATH, domínios permitidos em PM_MEDIA_ALLOWED_HOSTS, chave YouTube em PM_YOUTUBE_API_KEY. [Limites, auditoria e testes](documentos/RODADA-V2.5.md). Não homologado.
