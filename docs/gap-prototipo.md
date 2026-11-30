# Diferenças entre os Protótipos v1 e v2

Este documento compara o MVP original descrito no histórico de prompts e no diagnóstico com o fluxo implementado na revisão v2. A v2 mantém a interface HTML, mas substitui partes simuladas e chamadas diretas por serviços de backend.

| Área | Protótipo v1 | Revisão v2 |
| :--- | :--- | :--- |
| Direção visual | Layout compacto de coluna única e ilustrações SVG simples para as armações. | Layout editorial boutique em split view responsivo, com fundo alabastro, cards elevados, tipografia serifada nos títulos e acentos verde-floresta e bronze. O catálogo usa fotografias locais de armações, com SVG mantido como fallback automático. |
| Fotografias do catálogo | As armações eram representadas por desenhos vetoriais no navegador. | Fotografias livres do Pexels são distribuídas localmente em `frontend/assets/oculos/`, servidas pelo FastAPI e exibidas em molduras 4:3. Os créditos e links das fontes estão em [`CREDITS.md`](../frontend/assets/oculos/CREDITS.md); as imagens são ilustrativas e não identificam necessariamente o SKU exato. |
| Arquitetura | Página HTML com catálogo e lógica no navegador. | Frontend HTML servido pelo FastAPI, catálogo JSON validado e endpoints para catálogo, recomendação e feedback. |
| Seleção de armações | O protótipo pedia ao Gemini para escolher itens e informar percentuais de compatibilidade. | O motor determinístico aplica regras e pesos ao catálogo. O Gemini recebe os atributos faciais e os SKUs já selecionados para produzir texto consultivo. |
| Chamada ao Gemini | Chamada direta do navegador, com chave manipulada no frontend. | Chamada pelo backend FastAPI. O modelo padrão configurado é `gemini-3.5-flash-lite`, com possibilidade de override por `.env`. |
| Transporte HTTP | O cliente HTTP não fixava a família de IP local. | O cliente assíncrono usa `httpx.AsyncHTTPTransport(local_address="0.0.0.0")` para forçar IPv4 e evitar o timeout observado no Windows. |
| Captura e privacidade | O protótipo oferecia câmera traseira, foto lateral opcional e campo `subtom_pele`. | A câmera traseira e `subtom_pele` foram removidos. O fluxo normal usa foto frontal com consentimento; a imagem é mantida em memória pelo backend durante a chamada e não é enviada ao Langfuse. |
| Perguntas do quiz | Uso, faixa de grau e tipo de lente apareciam combinados. | As perguntas de uso, faixa de grau, tipo de lente, estilo e material são separadas. |
| Falhas da IA | O fallback apresentava um rosto oval fixo como se fosse resultado da análise. | Falhas são apresentadas como erros explícitos, com opção de tentar novamente. |
| Traces e feedback | O trace era simulado no navegador e o feedback não era enviado ao Langfuse. | O backend instrumenta Langfuse para o fluxo normal e recebe feedback por endpoint. O Modo Demo não gera trace nem envia telemetria. |
| Modo de demonstração | Não havia separação explícita entre resultado real e exemplo fixo. | O usuário pode ativar o Modo Demo manualmente. Os resultados exibem `Resultado de exemplo (Modo Demo)` e usam um perfil fixo sem imagem ou chamada ao Gemini. |
| Estados da interface | Não havia estados confiáveis para erro da API e catálogo sem opções. | Foram adicionados estados de erro e vazio, além de atributos básicos de acessibilidade. |
| Avaliação | Não havia acurácia observada nem comparação local com rótulos de referência. | Avaliação exploratória de 10 rostos sintéticos: acurácia observada de 60% e latência média aproximada de 1,96 s com `gemini-3.5-flash-lite`. Os consensos tiveram apoio de guia visual de proporções faciais, sem segundo avaliador óptico independente. |

O histórico da geração original está em [prompts-gemini.md](_entradas/prompts-gemini.md). As decisões de privacidade e arquitetura estão em [decisoes.md](decisoes.md) e [06-privacidade.md](06-privacidade.md). A pendência de avaliação está detalhada em [PERGUNTAS-ABERTAS.md](PERGUNTAS-ABERTAS.md).
