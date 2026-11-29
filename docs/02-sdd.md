# 02. Especificação Funcional e de Software (SDD)

Este documento especifica casos de uso, fluxos, critérios de aceitação (`Dado / Quando / Então`), validações e estados de erro do **Visagismo IA**. Todas as regras numéricas e enums seguem [01-regras-de-negocio.md](01-regras-de-negocio.md).

---

## 1. Casos de Uso

| ID | Caso de Uso | Ator | Objetivo |
| :--- | :--- | :--- | :--- |
| **UC-01** | Consentimento LGPD | Cliente final | Aceitar o termo explícito antes de capturar ou enviar imagem. |
| **UC-02** | Captura de Selfie Frontal | Cliente final | Tirar selfie frontal (ou enviar foto própria) dentro dos requisitos visuais. |
| **UC-03** | Questionário Óptico | Cliente final | Informar `estilo`, `uso`, `faixa_grau`, `tipo_lente` e `material_preferido`. |
| **UC-04** | Recomendação Consultiva | Cliente final | Receber diagnóstico facial e de 1 a 3 armações compatíveis do catálogo. |
| **UC-05** | Registro de Feedback | Cliente final | Avaliar sugestões (`Gostei` / `Não curti`) enviando score ao Langfuse. |
| **UC-06** | Consulta ao Catálogo | Cliente / Apresentador | Visualizar as 24 armações reais carregadas de `catalogo.json`. |
| **UC-07** | Modo Demo Explícito | Apresentador | Exibir resultado simulado rotulado `"Resultado de exemplo"` apenas por ativação manual. |

---

## 2. Fluxo Principal e Fluxos de Exceção

### 2.1 Fluxo Principal (`UC-01` a `UC-05`)
1. Na Etapa 1, o cliente lê o aviso de privacidade (incluindo envio ao provedor de IA em memória) e marca o aceite LGPD (`DEC-02` e `DEC-03` aplicados: sem `subtom_pele` e sem câmera traseira).
2. Na Etapa 2, captura uma selfie frontal ou envia uma imagem própria (`JPG`, `PNG` ou `WEBP`, máximo `5 MB`). A foto lateral opcional foi mantida apenas se o usuário desejar anexar em caso de grau alto, sujeita à mesma validação de tamanho/formato.
3. Na Etapa 3, seleciona as respostas ortogonais do quiz e aciona `POST /api/v1/recomendar`.
4. O backend valida o payload, invoca o VLM com saída estruturada validada por Pydantic, executa o motor de regras determinístico sobre `/backend/data/catalogo.json`, gera as justificativas e descarta os bytes da imagem da RAM.
5. Na Etapa 4, a interface exibe o perfil facial, de 1 a 3 armações ranqueadas (com botão de pré-visualização de reserva no WhatsApp) e os botões de feedback (`POST /api/v1/feedback`).

### 2.2 Fluxos de Exceção (Sem Dados Inventados)
- **Foto inválida (`rosto_valido == false`):** o backend retorna HTTP `422` (`INVALID_FACE`) com o motivo objetivo; a UI exibe tela de refazer foto e limpa a imagem da memória.
- **Falha da IA ou resposta malformada (`502`/`503`/`504`):** o backend **nunca** retorna `"Oval"` padrão nem status de sucesso falso (`DEC-04`). Registra `ERROR` no Langfuse e a UI exibe alerta claro com botão `"Tentar novamente"`.
- **Pool óptico com 0 itens:** o backend retorna HTTP `200` com `recomendacoes: []` e código informativo `NO_ELIGIBLE_FRAMES`; a UI exibe estado vazio orientando o usuário a revisar opções ou consultar um atendente.

---

## 3. Critérios de Aceitação (`Dado / Quando / Então`)

### CA-01: Bloqueio por ausência de consentimento
- **Dado** que o usuário está na Etapa 1 com a caixa LGPD desmarcada, **Quando** tenta avançar ou enviar uma requisição com `lgpd_aceito = false`, **Então** o botão permanece desabilitado na UI e o backend rejeita com HTTP `400` (`CONSENT_REQUIRED`).

### CA-02: Rejeição de imagem inválida
- **Dado** uma imagem sem rosto humano, com múltiplos rostos, com óculos escuros ou inclinação severa, **Quando** enviada a `POST /api/v1/recomendar`, **Então** a IA retorna `rosto_valido = false`, o motor de regras não é executado, nenhuma armação é recomendada e a API responde HTTP `422` (`INVALID_FACE`).

### CA-03: Falha transparente da IA
- **Dado** indisponibilidade, timeout ou JSON inválido do provedor de IA, **Quando** `POST /api/v1/recomendar` falha após validação, **Então** o backend retorna HTTP `502` (`AI_SCHEMA_ERROR`) ou `503` (`AI_UNAVAILABLE`), registra erro no Langfuse e a UI exibe mensagem explícita de falha sem fabricar diagnóstico.

### CA-04: Estoque ativo e separação por uso (`RN01`, `RN02`)
- **Dado** um catálogo com itens inativos (`ativo = false`), zerados (`estoque = 0`), `grau` e `solar`, **Quando** o usuário solicita `uso = "solar"`, **Então** somente itens com `ativo = true`, `estoque > 0` e `categoria = "solar"` entram no ranqueamento.

### CA-05: Precedência de grau alto (`RN03`)
- **Dado** um cliente com `formato_rosto = "coracao"`, `uso = "grau"` e `faixa_grau = "alto"`, **Quando** o catálogo contém armações `aviador` com `tipo_aro = "fio_nylon"` ou `suporta_grau_alto = false`, **Então** essas armações são **excluídas** do pool mesmo sendo `priorizada` na matriz de visagismo, restando apenas itens `suporta_grau_alto = true` e `tipo_aro = "fechado"`.

### CA-06: Altura mínima para multifocal (`RN04`)
- **Dado** `uso = "grau"` e `tipo_lente = "multifocal"`, **Quando** o catálogo possui o item `OP-102` (`altura_aro_mm = 29`), **Então** `OP-102` é excluído e apenas itens com `altura_aro_mm >= 30` permanecem elegíveis.

### CA-07: Cálculo determinístico do score e penalização de evitadas (`RN05`)
- **Dado** itens elegíveis após filtros ópticos, **Quando** o motor calcula o score para `formato_rosto = "redondo"`, **Então** itens `priorizada` recebem `50` pts no subscore facial, `neutras` recebem `30` pts e `evitadas` recebem `10` pts (sem exclusão), somados a `subscore_estilo` (`30` ou `10`) e `subscore_material` (`20` ou `5`), ordenados do maior `score_total` até no máximo 3 itens.

### CA-08: Pool menor que 3 itens e pool vazio (`RN06`)
- **Dado** um conjunto restrito de filtros ópticos onde restam `1` ou `2` itens válidos (ou `0` itens), **Quando** o motor gera a resposta, **Então** retorna exatamente os `1` ou `2` itens reais sem inventar o terceiro (ou `[]` com estado vazio na UI quando `0`).

### CA-09: Feedback real no Langfuse (`UC-05`)
- **Dado** um `trace_id` retornado por `/api/v1/recomendar`, **Quando** o usuário clica em `Gostei` (`1`) ou `Não curti` (`0`), **Então** o frontend chama `POST /api/v1/feedback` e o backend registra `user_satisfaction` no Langfuse.

### CA-10: Modo Demo explícito (`UC-07`)
- **Dado** ativação manual do interruptor `"Modo Demo"` pelo apresentador, **Quando** executa a consulta simulada offline, **Então** a tela exibe selo fixo `"Resultado de exemplo (Modo Demo)"` e não contabiliza resultado simulado como análise real da IA.

---

## 4. Validações e Tabela de Erros

| Código HTTP | Código Interno | Condição | Ação na UI |
| :--- | :--- | :--- | :--- |
| `400` | `CONSENT_REQUIRED` | `lgpd_aceito != true` ou quiz incompleto | Retornar à Etapa 1/3 com destaque do campo pendente |
| `400` | `INVALID_IMAGE_FORMAT` | MIME fora de `image/jpeg`, `image/png`, `image/webp` | Banner de erro pedindo imagem válida |
| `413` | `IMAGE_TOO_LARGE` | Imagem `> 5 MB` | Banner de erro pedindo foto menor |
| `422` | `INVALID_FACE` | `rosto_valido == false` | Tela "Não foi possível validar o rosto" + botão refazer |
| `502` | `AI_SCHEMA_ERROR` | Resposta da IA fora do schema Pydantic | Tela de erro técnico + botão "Tentar novamente" |
| `503` | `AI_UNAVAILABLE` | Falha de rede/chave/cota no provedor de IA | Tela de erro + botão "Tentar novamente" (ou Modo Demo manual) |
| `504` | `AI_TIMEOUT` | Timeout na chamada ao provedor (`> 15s`) | Tela de erro de tempo esgotado + botão "Tentar novamente" |
