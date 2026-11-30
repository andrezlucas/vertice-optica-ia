# Roteiro de Apresentação

## 1. Problema e objetivo

Apresente a proposta do Visagismo IA: apoiar uma consultoria óptica com uma selfie frontal, perguntas sobre uso e lentes, e recomendações limitadas ao catálogo da ótica. Explique que esta entrega é uma demonstração acadêmica, não um produto pronto para uso comercial.

Referências: [PRD](03-prd.md), [fora do escopo](fora-do-escopo.md).

## 2. Decisões da revisão v2

Mostre como a revisão alinhou especificação e implementação:

- motor determinístico separado da análise de imagem;
- remoção de `subtom_pele` e da câmera traseira por minimização de dados e prevenção de captura de terceiros sem consentimento;
- falhas reais exibidas como erro, sem fallback que pareça sucesso;
- Modo Demo separado, manual e identificado como exemplo.

Referências: [diagnóstico](00-diagnostico.md), [decisões](decisoes.md), [privacidade](06-privacidade.md).

## 3. Caminho de uma consulta

Descreva as quatro etapas da interface: consentimento e início, captura frontal, preferências e lentes, resultado. O frontend consulta o catálogo e envia a análise ao backend FastAPI. O backend usa o Gemini para extrair atributos faciais e redigir justificativas; o motor de regras seleciona armações elegíveis do catálogo JSON.

Referências: [regras de negócio](01-regras-de-negocio.md), [arquitetura](04-arquitetura.md), [README](../README.md).

## 4. Demonstração e observabilidade

Se houver chave configurada, demonstre o fluxo normal com consentimento. Se não houver acesso ao provedor, ative manualmente o Modo Demo e destaque que o perfil é fixo e não resulta da análise de uma imagem. O Demo não envia imagem, não chama Gemini e não cria trace.

No fluxo normal, explique que a imagem é processada pelo backend e que imagem e dados pessoais não são enviados ao Langfuse. O feedback é enviado ao endpoint do backend, que registra o score no Langfuse quando este está configurado.

Referências: [observabilidade](07-observabilidade-langfuse.md), [gap entre v1 e v2](gap-prototipo.md).

## 5. Qualidade e limites conhecidos

Execute `python -m pytest` para mostrar os testes automatizados, que usam mocks para não fazer chamadas reais ao Gemini ou ao Langfuse. Não apresente acurácia como resultado: a avaliação com avaliadores humanos ainda não foi executada porque os rótulos estão vazios e há divergência entre as extensões registradas e os arquivos presentes.

Referências: [perguntas abertas](PERGUNTAS-ABERTAS.md), [plano de desenvolvimento](09-plano-desenvolvimento.md).
