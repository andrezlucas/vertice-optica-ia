# Registro de Decisões Arquiteturais e de Produto

Decisões registradas após o diagnóstico ([00-diagnostico.md](00-diagnostico.md)). Decisões que dependem de validação do autor estão marcadas como `[PROVISÓRIA]` com a opção mais conservadora e listadas em [PERGUNTAS-ABERTAS.md](PERGUNTAS-ABERTAS.md).

---

## DEC-01: Núcleo de Análise Facial (GenAI vs. Classificação) `[PROVISÓRIA]`
- **Contexto:** O sistema precisa identificar o formato do rosto e atributos visagistas para alimentar o motor de regras. O ambiente local executa Python `3.14.7`, onde pacotes com binários nativos como MediaPipe costumam ter atraso de compatibilidade de wheels.
- **Opções:**
  1. **(A) VLM Multimodal (Structured Output)** para extrair atributos faciais + gerar justificativa sobre os SKUs escolhidos pelo motor determinístico.
  2. **(B) MediaPipe Face Landmarker + razões geométricas e regras** para classificar o rosto localmente sem VLM.
  3. **(C) Híbrido** (pré-validação/extração geométrica local via MediaPipe + VLM/LLM).
- **Escolha:** Opção **A (VLM Multimodal com Structured Output no backend)** `[PROVISÓRIA]`, mantendo o motor de regras e pontuação 100% determinístico e separado da IA.
- **Motivo:** É a menor solução funcional compatível com Python `3.14.7`, evita bloqueio de dependência nativa na demo, aproveita a integração Langfuse (`generation`, tokens, custo, versão de prompt) e será comparada formalmente com as opções B e C no documento 05.
- **Consequências:** Há envio da imagem em memória ao provedor externo (exige ajuste no texto de consentimento LGPD) e custo por análise. Caso o autor prefira núcleo geométrico local (B) ou híbrido (C) com ajuste de versão Python, a troca pode ser feita após o plano comparativo.

---

## DEC-02: Atributo `subtom_pele` `[PROVISÓRIA]`
- **Contexto:** O protótipo e a arquitetura v1 extraem `subtom_pele` (`Quente`, `Frio`, `Neutro`), mas o campo não é usado pelo motor determinístico e pode atuar como proxy de dado sensível (origem racial/étnica), contradizendo o próprio prompt que proíbe inferir etnia.
- **Opções:**
  1. Manter `subtom_pele` no JSON e na interface.
  2. Remover `subtom_pele` do prompt, do schema e da interface.
- **Escolha:** **Opção 2: Remover `subtom_pele`** `[PROVISÓRIA]`.
- **Motivo:** Aplica o princípio da minimização de dados da LGPD (coletar apenas o estritamente necessário), elimina risco ético e contradição interna sem impactar o ranqueamento de armações.
- **Consequências:** O card de diagnóstico passa a exibir apenas atributos geométricos úteis ao visagismo (`formato_rosto`, `largura_aparente`, `altura_ponte_nasal`). Reintrodução futura exige justificativa técnica no motor e **revisão jurídica**.

---

## DEC-03: Câmera Traseira no Fluxo de Captura `[PROVISÓRIA]`
- **Contexto:** O protótipo adicionou botão `"Virar Câmera"` permitindo fotografar `"outra pessoa"`, enquanto o termo de consentimento na Etapa 1 é individual (`"da minha imagem facial"`).
- **Opções:**
  1. Manter alternância para câmera traseira sem alteração.
  2. Remover câmera traseira e manter apenas selfie frontal + upload de imagem com declaração de uso próprio.
  3. Manter câmera traseira com segundo fluxo explícito de consentimento de terceiros.
- **Escolha:** **Opção 2: Remover câmera traseira** `[PROVISÓRIA]`.
- **Motivo:** É a opção mais conservadora para evitar captura de imagem de terceiros sem consentimento documentado e reduz complexidade da Etapa 2 no escopo da demo.
- **Consequências:** Remove `flipCamera()` e os rótulos de câmera traseira do frontend. Caso o autor queira demonstrar atendimento assistido no balcão, será necessário incluir aceite explícito de terceiro.

---

## DEC-04: Comportamento em Falha da IA e Modo Demo
- **Contexto:** No protótipo atual, qualquer falha na API aciona `buildSmartFallbackAnalysis`, devolve `"Oval"` fixo e registra `SUCCESS_FALLBACK`, exibindo diagnóstico falso como resultado real.
- **Opções:**
  1. Manter fallback silencioso com diagnóstico fixo.
  2. Falhar de forma explícita (mensagem de erro clara + status `ERROR` no Langfuse) e oferecer um Modo Demo separado, acionado só manualmente pelo apresentador.
  3. Retornar apenas filtro do quiz sem diagnóstico facial, informando que a IA falhou.
- **Escolha:** **Opção 2: Erro explícito no fluxo normal + Modo Demo explícito e rotulado ("Resultado de exemplo")**.
- **Motivo:** Garante integridade técnica e observabilidade real (sem inflar métricas de sucesso nem enganar o usuário), mantendo segurança para a apresentação em sala se houver queda de rede.
- **Consequências:** Exige tratamento de erro na Etapa 4 com botão de tentar novamente e um seletor explícito de Modo Demo que não envia trace de sucesso falso de IA ao Langfuse.

---

## DEC-05: Stack do Backend e Persistência
- **Contexto:** A arquitetura v1 previa PostgreSQL multi-loja e Next.js, mas o escopo desta revisão veda banco de dados, multi-loja e painel admin, priorizando entrega funcional com foco no processo.
- **Opções:**
  1. FastAPI + PostgreSQL + Next.js.
  2. FastAPI (Python) + `/backend/data/catalogo.json` (Pydantic) + Langfuse SDK + frontend HTML/JS atual ligado à API.
  3. Backend em Node.js reescrevendo regras e integrações.
- **Escolha:** **Opção 2: Python + FastAPI + Pydantic + `catalogo.json` + Langfuse SDK**, mantendo o frontend HTML/Tailwind/JS integrado ao backend.
- **Motivo:** Menor solução funcional que atende todas as exigências de arquitetura, testes automatizados (`pytest`), schema estrito e observabilidade real sem infraestrutura de banco de dados.
- **Consequências:** Métricas e feedback residem exclusivamente no Langfuse; o catálogo é somente leitura a partir do arquivo JSON; o protótipo HTML é refatorado para consumir os endpoints do backend sem chaves no navegador.
