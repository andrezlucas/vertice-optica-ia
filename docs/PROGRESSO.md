# Progresso da Revisão v2 (Visagismo IA)

Última atualização: Fase 2 concluída (aguardando comando para iniciar Fase 3).

## Feito
- **Fase 0:**
  - Branch `docs/revisao-v2` criada a partir de `main` (`7404bc4`).
  - Leitura integral das fontes originais concluída (`README.md`, `docs/01` a `04` e `visagismo_ia_consultor_ptico_inteligente_mvp.html`).
  - Pasta `docs/_entradas/` criada (`prompts-gemini.md` preenchido pelo autor; `documento-sugerido.md` pendente).
- **Fase 1:**
  - Diagnóstico crítico criado em `docs/00-diagnostico.md` com os 9 achados, 6 novos problemas, tabela "docs vs protótipo" e análise do contexto de geração (`prompts-gemini.md`).
- **Fase 2:**
  - Registro de decisões criado em `docs/decisoes.md` (DEC-01 a DEC-05: núcleo GenAI vs classificação `[PROVISÓRIA]`, remoção de `subtom_pele` `[PROVISÓRIA]`, remoção de câmera traseira `[PROVISÓRIA]`, erro explícito + modo demo, stack FastAPI + Pydantic + `catalogo.json` + Langfuse SDK).
  - Atualizado `docs/PERGUNTAS-ABERTAS.md` com as decisões provisórias e insumos necessários do autor (fotos rotuladas, chaves `.env`, validações óptica e jurídica).

## Em andamento
- Nenhum item em execução no momento (aguardando instrução `"continuar"` para a Fase 3).

## O que falta
- **Entradas do autor (`docs/_entradas/`):**
  - Preencher `docs/_entradas/documento-sugerido.md` (documento extra pedido na disciplina).
- **Fase 3:** Documentação v2 (`docs/fora-do-escopo.md`, docs `01` a `10` e atualização do `README.md`, um commit por documento).
- **Fase 4:** Código mínimo funcional (motor de regras, backend FastAPI, Langfuse real, integração do frontend, modo demo explícito, avaliação, `docs/avaliacao-resultados.md`, `docs/roteiro-apresentacao.md` e `docs/gap-prototipo.md`).
- **Fase 5:** Verificação cruzada e `docs/11-melhorias-sugeridas.md`.

## Bloqueios
- `docs/_entradas/documento-sugerido.md` segue com `[PREENCHER PELO AUTOR]` (não bloqueia o início da Fase 3, mas os docs de processo/resumo usarão `[PREENCHER PELO AUTOR]` se continuar vazio).
