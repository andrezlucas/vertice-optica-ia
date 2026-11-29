# 04. Arquitetura do Sistema, Contratos e Orçamento

Este documento define a arquitetura simplificada da revisão v2 (`DEC-05`), os contratos HTTP/JSON, o proxy de IA no backend, o orçamento de latência e o custo estimado com base na documentação oficial consultada em `29/11/2026`.

---

## 1. Visão Geral da Arquitetura (Sem Banco de Dados)

```mermaid
flowchart LR
  U["Navegador (4 Etapas + Modo Demo)"] -->|HTTPS JSON| API["FastAPI Backend Proxy"]
  API -->|1. Valida entrada e imagem em RAM| VLM["VLM API (Gemini via .env)"]
  VLM -->|JSON facial validado por Pydantic| API
  API -->|2. Filtra e pontua Top 1-3| ENG["Motor de Regras Puro"]
  CAT["/backend/data/catalogo.json"] --> ENG
  ENG -->|Top 1-3 SKUs reais| API
  API -->|3. Redige justificativas| LLM["LLM Texto (Gemini via .env)"]
  API -->|Trace, Spans, Generation, Score| LF["Langfuse Cloud/Server"]
```

- **Segurança de chaves:** nenhuma chave de API (`GEMINI_API_KEY`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`) fica no navegador. Todas residem em `.env` no servidor (`.env.example` versionado e `.env` no `.gitignore`).
- **Efemeridade em RAM:** os bytes da imagem são mantidos apenas em variáveis locais na requisição, descartadas ao fim da chamada visual (`Estágio 1`).

---

## 2. Contratos de API e JSON

### 2.1. `POST /api/v1/recomendar` (Requisição)
```json
{
  "lgpd_aceito": true,
  "imagem_base64": "<base64_sem_prefixo_data_url>",
  "imagem_mime_type": "image/jpeg",
  "quiz": {
    "estilo": "moderno",
    "uso": "grau",
    "faixa_grau": "leve_medio",
    "tipo_lente": "visao_simples",
    "material_preferido": "acetato"
  }
}
```

### 2.2. Saída Estruturada da Análise Facial (`Estágio 1`, Pydantic)
```json
{
  "rosto_valido": true,
  "motivo_invalido": "",
  "formato_rosto": "quadrado",
  "largura_aparente": "media",
  "altura_ponte_nasal": "media",
  "observacoes_visagismo": "Maxilar marcado e testa proporcional."
}
```
*(Sem `subtom_pele`, conforme `DEC-02 [PROVISÓRIA]`.)*

### 2.3. `POST /api/v1/recomendar` (Resposta HTTP `200`)
```json
{
  "trace_id": "a1b2c3d4e5f6...",
  "perfil_facial": {
    "formato_rosto": "quadrado",
    "largura_aparente": "media",
    "altura_ponte_nasal": "media",
    "resumo_consultoria": "Linhas arredondadas ou ovais equilibram os ângulos do rosto."
  },
  "recomendacoes": [
    {
      "sku": "OP-101",
      "nome": "Milano Round Acetato",
      "marca": "Ray-Ban",
      "categoria": "grau",
      "formato_armacao": "redonda",
      "material": "acetato",
      "tipo_aro": "fechado",
      "altura_aro_mm": 41,
      "suporta_grau_alto": true,
      "cor_armacao": "Tartaruga Clássico",
      "cor_hex": "#5C3A21",
      "preco": 549.9,
      "estoque": 6,
      "match_percentual": 100,
      "justificativa": "O aro redondo em acetato suaviza os ângulos do maxilar e atende ao seu estilo."
    }
  ],
  "aviso_pool_reduzido": null
}
```

### 2.4. Demais Endpoints
- **`GET /api/v1/catalogo`:** retorna a lista validada das 24 armações de `/backend/data/catalogo.json`.
- **`POST /api/v1/feedback`:** recebe `{"trace_id": "...", "score": 0 | 1}` e envia o score `user_satisfaction` ao Langfuse.
- **Erros (`400`, `413`, `422`, `502`, `503`, `504`):** retornam `{"error_code": "...", "detail": "...", "trace_id": "..."}`.

---

## 3. Orçamento de Latência (Meta `< 8.000 ms`)

| Estágio | Responsabilidade | Orçamento Alvo |
| :--- | :--- | :--- |
| **0. Validação local** | Validação Pydantic, MIME e tamanho (`<= 5 MB`) em RAM | `< 50 ms` `[PREMISSA]` |
| **1. Extração facial (VLM)** | Chamada multimodal com schema estrito + descarte de imagem | `1.500 a 3.500 ms` `[PREMISSA]` |
| **2. Motor determinístico** | Filtros ópticos (`RN01` a `RN04`), matriz e score (`RN05`, `RN06`) | `< 10 ms` `[PREMISSA]` |
| **3. Justificativas (LLM)** | Redação personalizada apenas sobre os 1 a 3 SKUs eleitos | `800 a 1.800 ms` `[PREMISSA]` |
| **4. Telemetria Langfuse** | Envio de trace/spans/generation (flush não bloqueante) | `< 200 ms` `[PREMISSA]` |
| **Total esperado** | **Fluxo completo ponta a ponta** | **`~2,5s a 5,5s`** |

---

## 4. Modelo, Disponibilidade e Custo por Análise

Na consulta à documentação oficial da Google Gemini API (`ai.google.dev`, acesso em `29/11/2026`):
- **`gemini-2.5-flash`:** entrada (texto/imagem) a `US$ 0.30 / 1M` tokens e saída (incluindo thinking) a `US$ 2.50 / 1M` tokens.
- **`gemini-2.5-flash-lite`:** entrada a `US$ 0.10 / 1M` tokens e saída a `US$ 0.40 / 1M` tokens.
- **Disponibilidade:** a série `2.5` no Google AI Studio passou a ser restrita a contas com uso prévio ativo, com direcionamento oficial para séries mais novas (`Gemini 3.x / 3.5 / 3.8 Flash` e `Flash-Lite`). Por isso, o identificador do modelo fica configurável em `GEMINI_MODEL` no `.env`.
- **Custo estimado por análise:** usando como referência a tabela pública do `gemini-2.5-flash` com estimativa de `1.200` tokens de entrada e `250` tokens de saída nas duas chamadas `[PREMISSA]`, o custo é de aproximadamente **`US$ 0.00099`** por requisição (`(1200 * 0.30 + 250 * 2.50) / 1.000.000`). O cálculo do protótipo antigo (`$0.35 / 1M` unificado) estava incorreto por não separar entrada e saída.

---

## 5. Fontes Consultadas
- Google AI for Developers (`ai.google.dev`), documentação oficial de modelos e preços da Gemini API, acesso em `29/11/2026`.
