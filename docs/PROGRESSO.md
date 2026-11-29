# Progresso da Revisão v2 (Visagismo IA)

Última atualização: Fase 4, Tasks 1 e 2 concluídas (aguardando `"continuar"` para Tasks 3 e 4).

## Feito
- **Fase 0 a Fase 3:** concluídas (diagnóstico `00`, decisões `decisoes.md`, `fora-do-escopo.md`, docs `01` a `10` e `README.md` na branch `docs/revisao-v2`).
- **Fase 4 (Setup + Task 1, commit `b498124`):**
  - Criado `.venv` com versões fixadas em `backend/requirements.txt`.
  - Criados `.gitignore` (cobrindo `.venv/`, `.env` e `backend/eval/fotos/*`), `.env.example`, `backend/data/catalogo.json` (`24` SKUs padronizados com `tipo_aro` e `ativo`), `backend/app/models.py` e pasta `backend/eval/` (`README.md`, `fotos/.gitkeep`, `fontes.csv`, `rotulos.csv`).
- **Fase 4 (Task 2):**
  - Implementado motor determinístico puro em `backend/app/rules.py` (`RN01` a `RN06`, matriz heurística, fórmula `50/30/20`, regra `< 3` itens).
  - Criados e executados `9` testes automatizados em `backend/tests/test_rules.py` (`9 passed in 0.15s`).

## Em andamento
- Checkpoint pós-Task 2: aguardando `"continuar"` para implementar Task 3 (FastAPI proxy) e Task 4 (Langfuse real).

## O que falta
- **Entradas do autor:** `docs/_entradas/documento-sugerido.md` e preenchimento das fotos em `backend/eval/fotos/` + `backend/eval/rotulos.csv` + `backend/eval/fontes.csv`.
- **Fase 4 (restante):** Tasks 3 e 4 (backend FastAPI + Langfuse), Tasks 5 e 6 (integração HTML + Modo Demo), Task 7 (avaliação do doc 05), Task 8 (`README` 3 passos, `roteiro-apresentacao.md`, `gap-prototipo.md`).
- **Fase 5:** verificação cruzada e `docs/11-melhorias-sugeridas.md`.

## Bloqueios
- Nenhum bloqueio técnico no momento.
