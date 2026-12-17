# V2.4 — investigação multimídia local (17/12/2026)

Continuação da V2.3, preservando branch e banco. Nova bancada para arquivos autorizados de até 8 MB: leitura de dimensões/formato, paleta RGB de até seis cores e SHA-256 por Pillow; OCR Tesseract opcional com por/eng; inspeção de áudio/vídeo com FFprobe opcional. Detecção de executáveis no PATH, timeout, argumentos fixos sem shell, arquivo temporário descartado; FFprobe com whitelist de protocolos locais. Nenhuma coleta/download automático; sem OCR ou FFprobe instalados, resposta indisponível, não simulação. Não persiste arquivo ou texto OCR. Processamento de mídia hostil ainda requer sandbox e auditoria antes de produção.

Testes novos: imagem sintética, autorização, erro de entrada, ausência de motores. OCR e FFprobe reais ainda não testados nesta rodada. CI Linux/Windows iniciada via push. Pendente integração de mídias autorizadas ao acervo, cenas, legendas, conectores de pesquisa real e instalador. Não é release homologada.
