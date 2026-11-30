# 09. Plano de Desenvolvimento (Roteiro da Demo e Apresentação)

Este plano substitui o cronograma comercial de 7 dias por uma **fatia vertical mínima** focada no processo de engenharia (especificação antes do código, commits atômicos, testes e observabilidade real).

---

## 1. Plano de Tasks (Máximo 1 Dia por Task)

| ID | Task (1 commit por task) | Esforço | Dep. | Definição de Pronto (DoD) |
| :--- | :--- | :--- | :--- | :--- |
| **T1** | Criar `.gitignore`, `.env.example`, `/backend/data/catalogo.json` (24 SKUs com `tipo_aro` e `ativo`) e schemas Pydantic. | 0,5 dia | - | `catalogo.json` carrega e valida 100% no schema Pydantic sem erros. |
| **T2** | Implementar motor de regras puro (`RN01` a `RN06`, matriz, score `50/30/20`) e testes automatizados (`pytest`). | 1,0 dia | T1 | Testes passam para todas as regras e bordas (`< 3` itens, grau alto + multifocal, solar, estoque `0`). |
| **T3** | Implementar API FastAPI (`POST /api/v1/recomendar`, `GET /api/v1/catalogo`) com proxy Gemini e descarte em RAM. | 1,0 dia | T1, T2 | Chave só no `.env`; erro da IA retorna `502`/`503`/`504` explícito sem dado inventado. |
| **T4** | Instrumentar Langfuse SDK v3+ (`start_as_current_observation`, spans, generations, custo, `POST /api/v1/feedback`). | 0,5 dia | T3 | Trace completo e score `user_satisfaction` gravados no Langfuse sem imagem nem PII. |
| **T5** | Integrar frontend HTML ao backend, separar quiz, remover `subtom_pele`, câmera traseira e chamadas diretas. | 1,0 dia | T3, T4 | Fluxo de 4 etapas funciona ponta a ponta via API; zero chaves ou traces simulados no JS. |
| **T6** | Implementar estados de erro/vazio, ajustes de acessibilidade e Modo Demo explícito (`"Resultado de exemplo"`). | 0,5 dia | T5 | Erro de rede exibe aviso claro; Modo Demo só ativa manualmente e com selo visível. |
| **T7** | Criar script de avaliação (`doc 05`) e rodar com `10` a `15` fotos rotuladas (ou entregar template/pendência se faltarem). | 1,0 dia | T3 | Resultados ou protocolo executável salvos em `docs/avaliacao-resultados.md`. |
| **T8** | Consolidar `docs/gap-prototipo.md`, `docs/roteiro-apresentacao.md`, `README.md` (3 passos) e checagem cruzada. | 0,5 dia | T5, T6, T7 | Rastreabilidade 100% fechada entre regras (`01`), SDD (`02`), código e testes. |

---

## 2. Cortes Previstos se Estourar o Tempo

| Prioridade de Corte | Item Cortado | Impacto na Demo |
| :--- | :--- | :--- |
| **1º corte** | Score opcional `coerencia_justificativa` (LLM-as-a-Judge) no Langfuse. | Mantém `user_satisfaction`, `schema_valido` e `sku_elegivel` intactos. |
| **2º corte** | Chamada LLM separada de justificativa (`Estágio 3`), usando template determinístico parametrizado pelos atributos do VLM e do SKU. | Reduz latência e custo mantendo extração VLM, motor puro e observabilidade. |
| **3º corte** | Execução ao vivo da coleta de `10` a `15` fotos se houver bloqueio externo de consentimento. | Entrega o script reproduzível e o template pronto em `docs/avaliacao-resultados.md`. |

*(Invariantes que nunca são cortadas: `T2` testes do motor de regras, `T3` proxy sem chave no browser/sem fallback falso, `T4` Langfuse real.)*

---

## 3. Uso como Roteiro da Apresentação em Sala

O roteiro detalhado está em [roteiro-apresentacao.md](roteiro-apresentacao.md).

1. **Problema e Escopo:** mostrar `03-prd.md` e `fora-do-escopo.md` (por que sem banco/multi-loja).
2. **Diagnóstico e Decisões:** mostrar `00-diagnostico.md` e `decisoes.md` (erros da IA original corrigidos).
3. **Spec antes do Código:** mostrar `01-regras-de-negocio.md`, `02-sdd.md` e o histórico de commits pequenos.
4. **Qualidade e Código:** rodar `pytest` ao vivo provando regras ópticas e casos de borda.
5. **Execução e Observabilidade:** demonstrar fluxo no navegador + trace ao vivo no painel do Langfuse + Modo Demo rotulado como plano B.
