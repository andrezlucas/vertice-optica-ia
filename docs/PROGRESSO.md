# Progresso da Revisão v2 (Visagismo IA)

Última atualização: Fase 3 concluída (aguardando comando para iniciar Fase 4).

## Feito
- **Fase 0:** branch `docs/revisao-v2` criada a partir de `main` (`7404bc4`), leitura integral das fontes e criação de `docs/_entradas/`, `PROGRESSO.md` e `PERGUNTAS-ABERTAS.md`.
- **Fase 1:** diagnóstico crítico em `docs/00-diagnostico.md` (9 achados confirmados, 6 novos problemas, tabela "docs vs protótipo" e análise de `prompts-gemini.md`).
- **Fase 2:** decisões `DEC-01` a `DEC-05` em `docs/decisoes.md` e pendências em `docs/PERGUNTAS-ABERTAS.md`.
- **Fase 3 (1 commit por documento):**
  - Renomeados `02`, `03` e `04` antigos via `git mv` preservando histórico na branch `docs/revisao-v2`.
  - Criados/atualizados: `docs/fora-do-escopo.md`, `01-regras-de-negocio.md`, `02-sdd.md`, `03-prd.md`, `04-arquitetura.md`, `05-decisao-genai-vs-classificacao.md`, `06-privacidade.md` (1 pág.), `07-observabilidade-langfuse.md` (1 pág.), `08-design.md` (1 pág.), `09-plano-desenvolvimento.md`, `10-resumo-processo.md` e `README.md`.
  - Consultadas documentações oficiais (`ai.google.dev`, `langfuse.com`, `pypi.org`) em `29/11/2026`.

## Em andamento
- Nenhum item em execução no momento (aguardando instrução `"continuar"` para a Fase 4).

## O que falta
- **Entradas do autor (`docs/_entradas/`):**
  - Preencher `docs/_entradas/documento-sugerido.md` (atualmente com `[PREENCHER PELO AUTOR]`).
  - Opcional: colar prompts literais das seções `2.2` a `2.5` em `docs/_entradas/prompts-gemini.md`.
- **Fase 4:** Código mínimo funcional (motor de regras + `pytest`, backend FastAPI + `catalogo.json`, Langfuse real, integração HTML, Modo Demo explícito, avaliação do doc 05 e `docs/avaliacao-resultados.md`, `README.md` com 3 passos, `docs/roteiro-apresentacao.md`, `docs/gap-prototipo.md`).
- **Fase 5:** Verificação cruzada e `docs/11-melhorias-sugeridas.md`.

## Bloqueios / Dependências Externas para Fase 4
- `docs/_entradas/documento-sugerido.md` segue com `[PREENCHER PELO AUTOR]`.
- Para rodar chamadas reais na Fase 4: chaves `GEMINI_API_KEY` e `LANGFUSE_*` no `.env` e `10` a `15` fotos rotuladas com consentimento (caso não disponíveis, será entregue o script e o template).
