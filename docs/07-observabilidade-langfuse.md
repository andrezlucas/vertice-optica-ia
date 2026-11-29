# 07. Observabilidade com Langfuse (Resumo de 1 Página)

## 1. API Atual do Langfuse Python SDK (Verificação em `29/11/2026`)
A chamada `langfuse.score(...)` da versão antiga foi substituída na arquitetura OpenTelemetry do **Langfuse Python SDK v3+** pelos métodos atuais:
- Inicialização: `langfuse = get_client()` (lê `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_BASE_URL` do `.env`).
- Contexto de Trace/Span/Generation: `with langfuse.start_as_current_observation(as_type="span" | "generation", name=...)` combinado com `propagate_attributes(session_id=...)`.
- Registro de avaliação: `langfuse.create_score(trace_id=..., name=..., value=..., data_type="NUMERIC" | "BOOLEAN", comment=...)`.

## 2. Estrutura do Trace (`consultoria_visagismo`)
| Observação | Tipo | Dados Registrados (Sem Imagem nem PII) |
| :--- | :--- | :--- |
| `consultoria_visagismo` | `span` raiz | `session_id`, status (`SUCCESS`, `INVALID_FACE`, `ERROR`), latência total |
| `extracao_facial_vlm` | `generation` | `model`, versão do prompt, `usage` (input/output tokens), custo USD, latência |
| `motor_regras_deterministico` | `span` | `quiz`, quantidade elegível após `RN01` a `RN04`, SKUs e `score_total` |
| `geracao_justificativa` | `generation` | `model`, versão do prompt, tokens, custo USD, justificativas geradas |

## 3. Scores e Dataset de Avaliação (Ligado ao Doc 05)
- **`user_satisfaction`** (`NUMERIC`, `0` ou `1`): gravado pelo backend em `POST /api/v1/feedback` via `langfuse.create_score(...)` usando o `trace_id` retornado pela API.
- **`schema_valido`** (`BOOLEAN`, `1` ou `0`): gravado automaticamente após validação Pydantic da saída do VLM.
- **`sku_elegivel`** (`NUMERIC`, `1` ou `0`): verifica se `100%` dos SKUs exibidos pertencem ao conjunto retornado pelo motor determinístico.
- **`coerencia_justificativa`** (opcional, LLM-as-a-Judge): avalia se a justificativa cita corretamente o formato de rosto e restrições do quiz.
- **Dataset (`visagismo-eval-v1`):** armazena os `10` a `15` casos rotulados do plano de avaliação ([05-decisao-genai-vs-classificacao.md](05-decisao-genai-vs-classificacao.md)) usando identificadores locais anônimos (sem subir fotos pessoais ao servidor) para comparar acurácia entre versões de prompt.

## 4. Fonte Consultada
- Langfuse Documentation (`langfuse.com`), Python SDK v3+ (`get_client`, `start_as_current_observation`, `create_score`), acesso em `29/11/2026`.
