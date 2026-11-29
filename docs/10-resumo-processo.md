# 10. Resumo do Processo de Desenvolvimento com IA

Este documento sintetiza o histórico real de construção do projeto **Visagismo IA** usando exclusivamente os registros de [prompts-gemini.md](_entradas/prompts-gemini.md), [documento-sugerido.md](_entradas/documento-sugerido.md) e as ações executadas nesta revisão v2.

---

## 1. IAs, Ambientes e Frameworks Utilizados
- **Geração original (`18/11` a `25/11`):** modelo `Gemini 4 Hydrogen` (esforço alto) no ambiente `chat do Gemini (projeto)`, gerando documentação, PDFs, pacote `.md` (commit `17b2a20` em `19/11`) e MVP em HTML (commit `7404bc4` em `28/11` na `main`).
- **Fases 0 a 4, até a Task 4:** realizadas no Antigravity com o modelo `Gemini 4 Hydrogen High`.
- **Troca de ferramenta em `29/11/2026`:** a cota semanal dos modelos Gemini, Claude e GPT do Antigravity esgotou. O trabalho continuou no GitHub Copilot, modo Agent. O nome do modelo usado nesta etapa não está informado no contexto disponível: `[PERGUNTA EM ABERTO]`.
- **Intervenções humanas:** o autor identificou após a Task 4 a ausência do commit `refactor(rules)` e do teste de fronteira multifocal, e cobrou a correção. Também revisou as Fases 1 e 3 com apoio de Claude em chat separado, sem acesso ao repositório, e aplicou as correções. O histórico de prompts do Gemini foi commitado manualmente pelo autor. O registro completo desta etapa está em [prompts-fase4.md](_entradas/prompts-fase4.md).
- **Stack da versão v2 (`DEC-05`):** `Python 3.14.7`, `FastAPI`, `Pydantic`, `pytest`, `httpx`, `python-dotenv`, `Langfuse Python SDK 5.2.0`, `Gemini API` (via proxy no backend) e frontend `HTML + Tailwind CSS + JavaScript` com catálogo em `/backend/data/catalogo.json`.

---

## 2. Passo a Passo Executado

### Etapa Original (Extraída de `docs/_entradas/prompts-gemini.md`)
1. **Ideação e escopo (`2.1`, prompt literal):** pedido inicial de IA para loja de óculos analisando fotos de vários ângulos junto à lista de `9` entregas da disciplina. A IA contrapôs propondo `1 selfie frontal + 3 perguntas`, arquitetura híbrida e alertas de LGPD e escala métrica.
2. **Consolidação, PDFs, resumo e formato do GitHub (`2.2` a `2.5`, resumos registrados pelo autor):** solicitação de documento único organizado, conversão para PDF estilizado, resumo explicativo e consulta sobre o formato pedido pelo professor (a IA sugeriu repositório público no GitHub com `README`, `/docs` em Markdown e `.gitignore`).
3. **Pacote `.md` e pergunta de viabilidade (`2.6` e `2.7`):** aceite do ZIP (`README.md`, `docs/01` a `04` e `.gitignore`). Ao questionar se o projeto era complexo demais (`"esse projeto será que é complexo demais pra fazer?"`), o Gemini recomendou cortar PostgreSQL, MediaPipe e login multi-loja no MVP, porém os docs publicados mantiveram PostgreSQL e MediaPipe.
4. **Nome, MVP em HTML e correções iterativas (`2.8` a `2.11`):** nome do projeto e assunto de e-mail (`2.8`), MVP funcional com catálogo em memória de `12` itens (`2.9`), rodada 1 adicionando câmera traseira, `24` itens e foto lateral sem perder o aceite LGPD (`2.10`), e rodada 2 corrigindo trava no avanço do botão LGPD com remoção de `sessionStorage` (`2.11`). Os ajustes do MVP original foram feitos por prompts, sem alterações manuais no código. As revisões humanas posteriores estão descritas na seção 1.

### Etapa de Revisão v2 (`branch docs/revisao-v2`)
1. **Fase 0:** criação da branch `docs/revisao-v2`, pasta `docs/_entradas/`, `PROGRESSO.md`, `PERGUNTAS-ABERTAS.md` e leitura completa das fontes.
2. **Fase 1 (`00-diagnostico.md`):** confirmação dos `9` achados iniciais, `6` novos problemas, registro da contradição de corte (`2.7`) e da ausência de base no pedido do professor para o prazo de `"7 dias para primeira venda"`.
3. **Fase 2 (`decisoes.md`):** formalização de `DEC-01` a `DEC-05` (`[PROVISÓRIA]` para núcleo VLM, remoção de `subtom_pele` e câmera traseira; erro explícito sem dado inventado; stack sem banco de dados).
4. **Fase 3 (Docs v2):** renomeação via `git mv` e redação de `fora-do-escopo.md` e `01` a `10` + `README.md` (um commit por documento), com consulta oficial de preços Gemini, Langfuse SDK e MediaPipe.
5. **Fase 4 (Tasks 1 a 4):** ambiente `.venv` com versões fixadas (`requirements.txt`), `.gitignore` completo, `catalogo.json` (`24` SKUs), motor determinístico puro (`rules.py`), API FastAPI proxy (`main.py`, `gemini_client.py`), Langfuse (`telemetry.py`) e testes automatizados com mock.
6. **Task 5:** frontend HTML integrado ao backend FastAPI; perguntas do quiz separadas; removidos subtom de pele, câmera traseira, chamada direta ao Gemini, fallback falso e trace simulado.
7. **Task 6, Modo Demo:** ativação explícita pelo usuário, identificação `Resultado de exemplo (Modo Demo)` e endpoint permitido ou bloqueado pela configuração do servidor. O perfil é fixo e as recomendações são determinísticas; o fluxo Demo não envia imagem, não chama Gemini, não cria trace e não registra telemetria. Foram incluídos estados de erro e vazio e atributos básicos de acessibilidade.

---

## 3. Cobertura das Entregas da Disciplina

| Entrega Solicitada pelo Professor | Artefato Correspondente |
| :--- | :--- |
| Modelo de negócio (ideação) | [README.md](../README.md) e [03-prd.md](03-prd.md) |
| SDD (especificação funcional) | [02-sdd.md](02-sdd.md) e [01-regras-de-negocio.md](01-regras-de-negocio.md) |
| Wireframe e Design System | [08-design.md](08-design.md) |
| Documento de arquitetura e PRD | [04-arquitetura.md](04-arquitetura.md) e [03-prd.md](03-prd.md) |
| Documento sugerido (extra) | [documento-sugerido.md](_entradas/documento-sugerido.md): `[PREENCHER PELO AUTOR]` permanece, pois a entrada ainda não foi fornecida |
| Plano de desenvolvimento | [09-plano-desenvolvimento.md](09-plano-desenvolvimento.md) |
| GenAI OU modelo de classificação | [05-decisao-genai-vs-classificacao.md](05-decisao-genai-vs-classificacao.md) |
| Observabilidade com Langfuse | [07-observabilidade-langfuse.md](07-observabilidade-langfuse.md) e [telemetry.py](../backend/app/telemetry.py) |
| Resumo do processo (frameworks, prompts, IAs) | Este documento ([10-resumo-processo.md](10-resumo-processo.md)) |
