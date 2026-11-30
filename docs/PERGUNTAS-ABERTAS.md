# Perguntas Abertas para Decisão do Autor

> Este arquivo centraliza decisões que dependem exclusivamente do autor ou de revisão profissional externa (óptica ou jurídica). Para cada decisão de projeto, seguimos com a opção mais conservadora marcada como `[PROVISÓRIA]` em [decisoes.md](decisoes.md).

## 1. Entradas Manuais da Disciplina
- **P1 (Prompts originais):** Parcialmente preenchido em [prompts-gemini.md](_entradas/prompts-gemini.md) (seções 2.2 a 2.5 são resumos; caso queira incluir os prompts literais completos para o documento 10, atualizar antes da Fase 3).
- **P2 (Documento sugerido):** Qual é o tema e conteúdo do documento extra solicitado pela disciplina? Preencher em [documento-sugerido.md](_entradas/documento-sugerido.md).

## 2. Decisões de Produto e Privacidade (`[PROVISÓRIA]` em `decisoes.md`)
- **D1 (Núcleo GenAI vs. Classificação):** Você confirma o uso de **VLM Multimodal com Structured Output** (Opção A, provisória por compatibilidade com Python `3.14.7`) como núcleo oficial após a comparação do documento 05, ou prefere **MediaPipe Face Landmarker + regras** / **Híbrido** (exigindo ambiente Python compatível, ex.: `3.11`/`3.12` ou Docker)?
- **D2 (`subtom_pele`):** Você confirma a **remoção** de `subtom_pele` (opção provisória por minimização LGPD e prevenção de proxy sensível) ou deseja mantê-lo com justificativa no motor e revisão jurídica?
- **D3 (Câmera traseira):** Você confirma a **remoção** da câmera traseira (opção provisória para evitar captura de terceiros sem consentimento) ou prefere mantê-la com um fluxo explícito de consentimento assistido?

## 3. Insumos e Validações Humanas Necessárias
- **I1 (Conjunto de avaliação, Fase 4):** O autor informa que as fotos estão padronizadas como `F01.jpg` a `F10.jpg`. `fontes.csv` registra consentimento, mas iluminação e observações ainda estão vazias. Os campos de rótulos em `rotulos.csv` também estão vazios. O script da Task 7 pode gerar predições para revisão, mas não transforma a saída do Gemini em rótulo de referência. O autor deve revisar e preencher `consenso_formato`; sem um segundo avaliador independente, `avaliador_2_*` pode ser `nao_aplicavel`. A acurácia e o relatório só serão gerados depois dos dez consensos e da execução manual do script.
- **I2 (Chave de API e projeto Langfuse, Fase 4):** Você possui chave da API do provedor de IA (ex.: Google AI Studio / Gemini) e credenciais de um projeto Langfuse (Cloud ou self-hosted) para configurar no `.env` local durante a Fase 4?
- **V1 (Validação óptica):** Há profissional óptico/visagista disponível para validar os limiares numéricos (`grau alto`, `altura_aro_mm >= 30`) e a matriz de visagismo, ou devem permanecer explicitamente marcados como `[PREMISSA: validar com óptico]` / heurística acadêmica?
- **V2 (Revisão jurídica LGPD):** O texto de consentimento e a política de retenção junto ao provedor externo passarão por revisão jurídica antes de eventual uso fora de sala de aula? (Permanecerá marcado como `requer revisão jurídica` no documento 06).
