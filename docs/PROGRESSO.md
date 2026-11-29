# Progresso da Revisão v2 (Visagismo IA)

Última atualização: Fase 4, Tasks 3 e 4 concluídas (aguardando `"continuar"` para Tasks 5 e 6).

## Feito
- **Fase 0 a Fase 3:** concluídas na branch `docs/revisao-v2`.
- **Intervenções humanas:** registradas em [prompts-fase4.md](_entradas/prompts-fase4.md).
- **Fase 4 (Tasks 1 e 2):** `.venv`, `backend/requirements.txt`, `.gitignore`, `.env.example`, `backend/data/catalogo.json`, `backend/app/models.py`, `backend/app/rules.py`, `backend/tests/test_rules.py` e pasta `backend/eval/`.
- **Fase 4 (Task 3, commit `f7c5541`):**
  - Implementado proxy FastAPI (`backend/app/config.py`, `backend/app/gemini_client.py`, `backend/app/main.py`) com validação de consentimento, MIME e tamanho (`<= 5 MB`), descarte em RAM após chamada ao VLM e erros explícitos (`400`, `413`, `422`, `502`, `503`, `504`).
  - Criados `6` testes de API com mock em `backend/tests/test_api.py`.
- **Fase 4 (Task 4):**
  - Implementada observabilidade real com `Langfuse SDK 5.2.0` em `backend/app/telemetry.py` (`get_client`, `start_as_current_observation`, `propagate_attributes`, `create_score`) e endpoint `POST /api/v1/feedback`, sem enviar imagens ou PII.
  - Criados `3` testes de telemetria com mock em `backend/tests/test_telemetry.py` (`18 passed in 0.72s`).

## Em andamento
- Checkpoint pós-Task 4: aguardando `"continuar"` para implementar Task 5 (integrar frontend HTML ao backend) e Task 6 (Modo Demo explícito + acessibilidade).

## O que falta
- **Entradas do autor:** `docs/_entradas/documento-sugerido.md` e preenchimento das fotos em `backend/eval/fotos/` + `backend/eval/rotulos.csv` + `backend/eval/fontes.csv`.
- **Fase 4 (restante):** Tasks 5 e 6 (frontend + Modo Demo), Task 7 (script e avaliação do doc 05), Task 8 (`README` 3 passos, `roteiro-apresentacao.md`, `gap-prototipo.md`).
- **Fase 5:** verificação cruzada e `docs/11-melhorias-sugeridas.md`.

## Bloqueios
- Nenhum bloqueio técnico no momento.
