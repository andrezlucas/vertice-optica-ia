# 06. Privacidade e LGPD (Resumo de 1 Página)

> [!WARNING]
> **Requer revisão jurídica:** este documento cobre o fluxo técnico da demonstração acadêmica (sem RIPD completo) e **não substitui validação jurídica formal** antes de uso comercial.

## 1. Fluxo de Dados da Imagem
1. **Cliente (Navegador):** captura selfie frontal (ou envia arquivo próprio) e trafega via HTTPS para o backend FastAPI, sem persistência em `localStorage` ou `sessionStorage`.
2. **Backend (FastAPI):** mantém os bytes apenas em variáveis locais na RAM durante a requisição e os **descarta ao final da chamada** ao provedor de IA.
3. **Provedor Terceiro (Google Gemini API):** recebe a imagem em trânsito para extrair `formato_rosto`, `largura_aparente` e `altura_ponte_nasal`. O processamento ocorre em infraestrutura externa (sujeito a transferência internacional e termos de retenção/log do provedor contratado).

## 2. Decisões de Minimização e Terceiros
- **Remoção de `subtom_pele` (`DEC-02 [PROVISÓRIA]`):** campo removido do prompt, schema e interface por não integrar o motor de regras e por poder atuar como proxy de dado pessoal sensível (origem racial/étnica, LGPD Art. 5º, II).
- **Remoção da câmera traseira (`DEC-03 [PROVISÓRIA]`):** retirada a alternância para fotografar outras pessoas, reduzindo o risco de captura de terceiros sem consentimento granular. Caso seja reintroduzida no futuro, exigirá fluxo específico de consentimento do terceiro fotografado.

## 3. Texto de Consentimento Corrigido (Etapa 1)
> *"Autorizo a análise das proporções geométricas do meu rosto para recomendação de armações nesta demonstração. Estou ciente de que a imagem não é armazenada por esta aplicação, mas é transmitida em memória para processamento por provedor externo de IA (Google Gemini), sujeito às respectivas políticas de processamento e transferência internacional de dados."* (`Requer revisão jurídica`)

## 4. O que Nunca Vai ao Langfuse
É estritamente proibido enviar aos traces, metadados, inputs ou outputs do Langfuse: imagem facial (bytes, base64 ou URL), nome, CPF, telefone, e-mail, endereço IP ou identificadores civis. Registram-se apenas `session_id` aleatório, respostas do quiz, enums geométricos, SKUs, tokens, custo, latência e score `0`/`1`.
