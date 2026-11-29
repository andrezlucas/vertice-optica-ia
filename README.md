# Visagismo IA: Consultor Óptico Inteligente (Revisão v2)

Demonstração acadêmica de engenharia de software profissional com IA: um consultor óptico web que analisa uma selfie frontal, aplica regras determinísticas sobre um catálogo real em JSON (`24` SKUs) e recomenda de `1` a `3` armações compatíveis com observabilidade real no Langfuse.

> [!NOTE]
> Este repositório prioriza especificação antes do código, decisões arquiteturais registradas, testes automatizados, commits atômicos e observabilidade real. O código executável da fatia vertical mínima será entregue na Fase 4 conforme [09-plano-desenvolvimento.md](docs/09-plano-desenvolvimento.md).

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
- **Frontend:** HTML5 + Tailwind CSS + JavaScript (`visagismo_ia_consultor_ptico_inteligente_mvp.html` integrado via HTTP ao backend na Fase 4, sem chaves no navegador).
- **Backend:** `Python` (`3.14`) + `FastAPI` + `Pydantic` (proxy de IA e descarte da imagem em memória RAM).
- **Catálogo e Regras:** `/backend/data/catalogo.json` (`24` SKUs validados por schema Pydantic) + motor determinístico puro (`pytest`), sem banco de dados.
- **IA Multimodal (`DEC-01`):** Gemini API (configurada via `GEMINI_MODEL` e `GEMINI_API_KEY` no `.env`) com saída estruturada validada.
- **Observabilidade:** `Langfuse Python SDK v3+` (`traces`, `spans`, `generations`, custo/latência e `create_score`).

---

## 3. Índice da Documentação v2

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
- Entradas e Acompanhamento: [Progresso](docs/PROGRESSO.md), [Prompts Originais](docs/_entradas/prompts-gemini.md), [Documento Sugerido](docs/_entradas/documento-sugerido.md)
