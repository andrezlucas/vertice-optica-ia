# Progresso da Revisão v2 (Visagismo IA)

Última atualização: Fase 4, Tasks 1 a 6 e 8 concluídas; artefatos da Task 7 preparados, avaliação real pendente.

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
- **Fase 4 (Task 5):** frontend integrado ao backend FastAPI, perguntas do quiz separadas e removidos subtom de pele, câmera traseira, chamada direta ao Gemini, fallback falso e trace simulado.
- **Fase 4 (Task 6):** Modo Demo ativado explicitamente pelo usuário, rotulado nos resultados e atendido por endpoint determinístico sem imagem, Gemini, trace ou telemetria. Incluídos estados de erro e vazio e acessibilidade básica.
- **Doc 10:** resumo do processo atualizado com os registros em `_entradas/` e o trabalho desta revisão.
- **Fase 4 (Task 8):** README atualizado com passos de execução, criado [roteiro-apresentacao.md](roteiro-apresentacao.md) e documentadas as diferenças entre v1 e v2 em [gap-prototipo.md](gap-prototipo.md).
- **Preparação da Task 7:** criado `backend/scripts/avaliar_dataset.py`, que usa o cliente Gemini existente e tolera `nao_aplicavel` no segundo avaliador. Criado o template [avaliacao-resultados.md](avaliacao-resultados.md). Os testes cobrem a lógica de rótulos e não abrem fotos nem fazem chamadas de rede.

## O que falta
- **Task 7:** executar manualmente o script com `GEMINI_API_KEY` configurada, revisar as predições e preencher os consensos antes de interpretar a acurácia. Nenhuma chamada real ou métrica foi produzida nesta etapa.
- **Entradas do autor:** `docs/_entradas/documento-sugerido.md` e revisão dos rótulos descrita em [PERGUNTAS-ABERTAS.md](PERGUNTAS-ABERTAS.md).
- **Fase 5:** verificação cruzada e `docs/11-melhorias-sugeridas.md`.

## Bloqueios
- A execução empírica da Task 7 permanece pendente de chamada real autorizada ao Gemini e revisão dos rótulos de referência. Detalhes em [PERGUNTAS-ABERTAS.md](PERGUNTAS-ABERTAS.md).
