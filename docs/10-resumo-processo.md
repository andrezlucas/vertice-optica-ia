# 10. Resumo do Processo de Desenvolvimento com IA

Este documento sintetiza o histórico real de construção do projeto **Visagismo IA** com base exclusivamente nos registros de [prompts-gemini.md](_entradas/prompts-gemini.md), [documento-sugerido.md](_entradas/documento-sugerido.md) e nas ações executadas nesta revisão v2.

---

## 1. IAs, Ambientes e Frameworks Utilizados
- **Geração original (protótipo e docs v1):** modelo `Gemini 4 Hydrogen` (esforço alto) no chat do Gemini, entre `18/11` e `25/11` (commits `17b2a20` em `19/11` e `7404bc4` em `28/11` na `main`).
- **Revisão estruturada v2 (este processo):** agente de engenharia de software com IA em IDE local (`Gemini 4 Hydrogen`, esforço alto), operando sobre Git (`branch docs/revisao-v2`), leitura integral dos artefatos e checagem da documentação oficial (`ai.google.dev`, `langfuse.com`, `pypi.org` em `29/11/2026`).
- **Stack definida na revisão v2 (`DEC-05`):** `Python` (`3.14.7` no ambiente local), `FastAPI`, `Pydantic`, `pytest`, `Langfuse Python SDK v3+`, `Gemini API` (via proxy no backend) e frontend `HTML + Tailwind CSS + JavaScript` com catálogo em `/backend/data/catalogo.json`.

---

## 2. Passo a Passo Executado

### Etapa Original (Registrada em `docs/_entradas/prompts-gemini.md`)
1. **Ideação e escopo (`2.1`):** o autor enviou a ideia inicial (múltiplas fotos do rosto para sugerir armações) e a lista de entregas da disciplina; a IA contrapôs propondo `1 selfie + 3 perguntas`, arquitetura híbrida e alertas de LGPD.
2. **Consolidação, PDFs e pacote GitHub (`2.2` a `2.6`):** resumos fornecidos pelo autor (textos literais das rodadas `2.2` a `2.5`: `[PREENCHER PELO AUTOR]`, se desejar anexá-los na íntegra). Gerou `README.md` e `docs/01` a `04`.
3. **Questionamento de complexidade (`2.7`):** o autor perguntou se o projeto era complexo demais; a IA recomendou cortar PostgreSQL, MediaPipe e login multi-loja, porém os docs publicados mantiveram PostgreSQL e MediaPipe.
4. **Protótipo HTML e correções iterativas (`2.9` a `2.11`):** criado MVP em memória (`12` SKUs), depois expandido para `24` SKUs, câmera traseira, foto lateral opcional e correção de bug de `sessionStorage` no aceite LGPD. Sem revisão técnica independente nessa etapa.

### Etapa de Revisão v2 (Executada na Branch `docs/revisao-v2`)
1. **Fase 0 (Preparação):** criação da branch `docs/revisao-v2`, pasta `docs/_entradas/`, `PROGRESSO.md`, `PERGUNTAS-ABERTAS.md` e leitura completa das fontes.
2. **Fase 1 (`00-diagnostico.md`):** confirmação dos 9 achados iniciais (violação de `RN02`/`RN03`, fallback `"Oval"` falso, Langfuse simulado, chave no browser, omissões LGPD, quiz misturado, vocabulário inconsistente, plano de 7 dias sem base no pedido do professor e ausência de métricas), mais 6 novos problemas.
3. **Fase 2 (`decisoes.md`):** formalização de `DEC-01` a `DEC-05` com opções conservadoras `[PROVISÓRIA]` para `subtom_pele`, câmera traseira e núcleo VLM, além de erro explícito sem dado inventado.
4. **Fase 3 (Docs v2):** renomeação preservando histórico via `git mv`, definição de `fora-do-escopo.md` e redação dos documentos `01` a `10` (um commit por documento) com checagem oficial de preços Gemini, API v3 do Langfuse e suporte Python do MediaPipe.

---

## 3. Cobertura das Entregas da Disciplina

| Entrega Solicitada pelo Professor | Artefato Correspondente |
| :--- | :--- |
| Modelo de negócio (ideação) | [README.md](../README.md) e [03-prd.md](03-prd.md) |
| SDD (especificação funcional) | [02-sdd.md](02-sdd.md) e [01-regras-de-negocio.md](01-regras-de-negocio.md) |
| Wireframe e Design System | [08-design.md](08-design.md) |
| Documento de arquitetura e PRD | [04-arquitetura.md](04-arquitetura.md) e [03-prd.md](03-prd.md) |
| Documento sugerido (extra) | [documento-sugerido.md](_entradas/documento-sugerido.md): `[PREENCHER PELO AUTOR]` |
| Plano de desenvolvimento | [09-plano-desenvolvimento.md](09-plano-desenvolvimento.md) |
| GenAI OU modelo de classificação | [05-decisao-genai-vs-classificacao.md](05-decisao-genai-vs-classificacao.md) |
| Observabilidade com Langfuse | [07-observabilidade-langfuse.md](07-observabilidade-langfuse.md) |
| Resumo do processo (frameworks, prompts, IAs) | Este documento ([10-resumo-processo.md](10-resumo-processo.md)) |
