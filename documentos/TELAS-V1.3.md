# Pesquisador de Marketing — especificação das telas V1.3

**Estado:** Fundação V0.1: entrada de referências e técnicas, contagem de fontes, saída JSON e histórico opcional; todas as demais bancadas são alvos.

Repositório: https://github.com/douglascorreacavasso/Pesquisador-de-Marketing. Paleta: #22D3EE. [Padrão visual e ícones](https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE/blob/23c0d7af034d31a1449f980b07d9dcd030b40118/planejamento/Marketron/PADRAO-VISUAL-E-ICONES-V1.3.md) · [Rede interna e Nerael](https://github.com/douglascorreacavasso/DOCUMENTA-O-BASE/blob/23c0d7af034d31a1449f980b07d9dcd030b40118/planejamento/Marketron/REDE-ESPECIALIZADA-NERAEL-V1.3.md).

## Mapa de telas e controles
| Tela | Posicionamento | Botões e ações | Critério de comportamento |
|---|---|---|---|
| Missões | Esquerda histórico; centro briefing; direita restrições | Nova missão; Abrir; Salvar; Planejar; Cancelar | Produto opcional em pesquisa geral |
| Pesquisa de técnicas | Esquerda fontes, idioma, período; centro resultados; direita metodologia | Pesquisar; Pausar; Importar; Refinar; Adicionar evidência | Fonte autorizada e status da consulta |
| Pesquisa de anúncios | Grade de referências; detalhes e filtros | Buscar similares; Comparar; Marcar; Importar | Não inferir vendas de terceiros |
| Evidências | Tabela URL, data, licença, hash; visualizador | Adicionar; Revisar; Deduplicar; Exportar | Respeitar direitos e acesso |
| Decomposição | Original à esquerda; componentes centrais; anotação à direita | Marcar gancho; Oferta; CTA; Ritmo; Revisar | Evidência e interpretação distintas |
| Padrões | Agrupamentos, frequência, suporte e exceções | Agrupar; Comparar; Filtrar; Ver contraexemplo | Não rotular frequência como eficácia |
| Mimetismo estratégico | Três colunas referência, abstração, adaptação própria | Decompor; Gerar receita; Adaptar; Validar; Enviar briefing | Não copiar arte, marca ou texto |
| Biblioteca de receitas | Lista e ficha versionada; evidências relacionadas | Pesquisar; Duplicar; Versionar; Arquivar; Exportar | Preservar versões negativas |
| Hipóteses | Alternativas, aplicabilidade e teste sugerido | Comparar; Priorizar; Propor A/B | Revisão humana |
| Relatórios | Dossiê, fontes, lacunas e feedback | Exportar ResearchPack; Importar RecipeFeedback | Aprendizado interno sem painel de grafo |
| Modo Aula | Missões fictícias com passos e revisão | Iniciar; Conferir; Repetir | Memória de aula separada |

## Navegação e aceite
Menu lateral por bancada, barra superior com nome/ícone e ação contextual, área central flexível, painel de propriedades quando necessário, rodapé com estado real. Abrir cada bancada com estado vazio, exemplo e operação real; validar pré-requisitos, ações, cancelamento, erro, retorno, persistência, foco e DPI. Cada botão terá teste e captura real quando implementado. Não exibir rede neural, nós ou arestas na interface. Aprendizado técnico em background, com histórico funcional e diagnóstico sem visualizar a topologia. Nenhuma captura ou botão planejado é evidência de implementação.
