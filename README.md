# Vértice Óptica: Consultoria Visagista & Armações (Revisão v2)

Demonstração acadêmica de engenharia de software profissional com IA: a Vértice Óptica oferece uma consultoria visagista web que analisa uma selfie frontal, aplica regras determinísticas sobre um catálogo real em JSON (`24` SKUs) e recomenda de `1` a `3` armações compatíveis com observabilidade real no Langfuse.

> [!NOTE]
> Esta é uma demonstração acadêmica. O fluxo normal usa o backend FastAPI; o Modo Demo é ilustrativo e só roda quando ativado pelo usuário. A validação jurídica e a avaliação empírica ainda têm pendências registradas na documentação.

---

## 1. Ideação e Modelo de Negócio (Conceitual)

| Bloco (Lean Canvas) | Definição na Ideação |
| :--- | :--- |
| **Problema** | Dúvida do cliente na escolha estética e técnica da armação e atendimento demorado no balcão. |
| **Proposta de Valor** | Consultoria rápida (`1` selfie + questionário óptico) cruzada com regras de lentes e estoque disponível. |
| **Segmento e Canais** | Óticas e clientes finais via navegador web (link ou QR Code no balcão). |
| **Estrutura de Custos** | Chamadas à API multimodal de IA (tokens), hospedagem da API e observabilidade (Langfuse). |
| **Métricas-Chave** | Acurácia facial, aderência estrita ao catálogo (`0%` alucinação), latência e `user_satisfaction`. |

*(Itens comerciais avançados como multi-loja, painel admin, bot de WhatsApp e hipóteses de preço estão fora do escopo desta demonstração em [fora-do-escopo.md](docs/fora-do-escopo.md).)*

---

## 2. Arquitetura e Stack (v2)
- **Frontend:** HTML5 + Tailwind CSS + JavaScript em `frontend/index.html`, `frontend/styles.css` e `frontend/app.js`, com a identidade Vértice Óptica e emblema SVG original, servido pelo FastAPI na rota `/`, sem chaves no navegador. O protótipo monolítico original permanece na raiz como referência.
- **Backend:** `Python` (`3.14`) + `FastAPI` + `Pydantic` (proxy de IA e descarte da imagem em memória RAM).
- **Catálogo e Regras:** `/backend/data/catalogo.json` (`24` SKUs validados por schema Pydantic), com fotografias locais em `frontend/assets/oculos/`, + motor determinístico puro (`pytest`), sem banco de dados.
- **IA Multimodal (`DEC-01`):** Gemini API, modelo padrão `gemini-3.5-flash-lite`, configurável por `GEMINI_MODEL` e `GEMINI_API_KEY` no `.env`. O backend usa transporte IPv4 no cliente HTTP.
- **Observabilidade:** `Langfuse Python SDK 5.2.0` (`traces`, `spans`, `generations`, custo/latência e `create_score`), sem envio de imagem ou dados pessoais.

## 3 passos para executar

Execute os comandos a partir da raiz do repositório.

### 1. Criar e ativar o ambiente, instalar dependências

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
```

No macOS ou Linux, ative o ambiente com `source .venv/bin/activate`. Use o Python e o pip desse ambiente.

### 2. Configurar o arquivo `.env`

Copie `.env.example` para `.env` e preencha `GEMINI_API_KEY` para habilitar o fluxo de análise real. O padrão é `GEMINI_MODEL=gemini-3.5-flash-lite`; o valor pode ser substituído no `.env`. As chaves Langfuse são opcionais, e a aplicação registra um aviso se estiverem ausentes.

```powershell
Copy-Item .env.example .env
```

No macOS ou Linux, use `cp .env.example .env`.

### 3. Iniciar a aplicação

```powershell
python -m uvicorn backend.app.main:app --reload
```

Abra `http://127.0.0.1:8000`. Para executar os testes automatizados, use `python -m pytest` na raiz do repositório. Os testes usam mocks e não chamam Gemini nem Langfuse.

---

## Índice da Documentação v2

- [00. Diagnóstico Técnico e de Produto](docs/00-diagnostico.md)
- [Decisões Arquiteturais e de Produto](docs/decisoes.md) | [Perguntas Abertas](docs/PERGUNTAS-ABERTAS.md) | [Fora do Escopo](docs/fora-do-escopo.md)
- [01. Regras de Negócio, Visagismo e Catálogo (v2)](docs/01-regras-de-negocio.md)
- [02. Especificação Funcional e de Software (SDD)](docs/02-sdd.md)
- [03. PRD Enxuto](docs/03-prd.md)
- [04. Arquitetura, Contratos e Orçamento](docs/04-arquitetura.md)
- [05. Decisão Técnica: GenAI vs. Classificação](docs/05-decisao-genai-vs-classificacao.md)
- [06. Privacidade e LGPD (1 Página)](docs/06-privacidade.md)
- [07. Observabilidade com Langfuse (1 Página)](docs/07-observabilidade-langfuse.md)
- [08. Design System, Wireframes e Acessibilidade (1 Página)](docs/08-design.md)
- [09. Plano de Desenvolvimento](docs/09-plano-desenvolvimento.md)
- [10. Resumo do Processo](docs/10-resumo-processo.md)
- [Roteiro de Apresentação](docs/roteiro-apresentacao.md) | [Diferenças entre protótipos v1 e v2](docs/gap-prototipo.md)
- Entradas e Acompanhamento: [Progresso](docs/PROGRESSO.md), [Prompts Originais](docs/_entradas/prompts-gemini.md), [Documento Sugerido](docs/_entradas/documento-sugerido.md)
