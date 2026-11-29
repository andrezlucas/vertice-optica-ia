# 03. PRD Enxuto (Product Requirements Document)

Este PRD define o escopo mínimo funcional do **Visagismo IA** para a demonstração acadêmica de processo profissional de software com IA. Detalhes de itens excluídos estão em [fora-do-escopo.md](fora-do-escopo.md).

---

## 1. Problema e Proposta da Demo
- **Problema:** clientes de ótica sentem dúvida ao escolher armações compatíveis com o formato do rosto e com restrições técnicas de sua receita (grau alto, multifocal), enquanto vendedores precisam explicar critérios técnicos repetidamente e checar disponibilidade real em estoque.
- **Solução da demo:** um fluxo web de 4 etapas (Consentimento, Selfie Frontal, Quiz Óptico e Resultado) que extrai atributos faciais com IA, aplica um motor determinístico de regras sobre um catálogo em JSON (`24` SKUs) e exibe até `3` opções compatíveis com justificativa consultiva, observabilidade real no Langfuse e testes automatizados.

---

## 2. Personas

| Persona | Perfil e Contexto | Necessidade Principal na Demo |
| :--- | :--- | :--- |
| **Cliente Final** | Usuário no celular (ou navegador desktop em sala) escolhendo óculos de grau ou sol. | Entender por que a armação combina com seu rosto e serve na sua lente, com garantia clara de que a foto não fica armazenada. |
| **Vendedor / Consultor Óptico** | Atendente no balcão que recebe a escolha do cliente ou demonstra o sistema. | Receber indicação coerente apenas com itens disponíveis (`estoque > 0`), pronta para reserva via mensagem de WhatsApp sem promessas técnicas inviáveis. |

---

## 3. Métricas de Sucesso da Demonstração

Por tratar-se de demonstração acadêmica (sem produto comercial em produção), os critérios de sucesso medem confiabilidade técnica e processo:
1. **Confiabilidade das regras (`100%`):** todos os testes unitários do motor determinístico (`RN01` a `RN06` e casos de borda) passando sem exceções.
2. **Integridade de contrato (`100%`):** zero recomendações fora de `catalogo.json`, zero fallback silencioso mascarado e zero chave de API exposta no navegador.
3. **Observabilidade real (`100%` das execuções):** cada requisição válida ou com erro gera trace no Langfuse com spans, versão de prompt, tokens/custo, latência e registro de `user_satisfaction` ao votar.
4. **Avaliação empírica executada:** protocolo de `10` a `15` fotos com dupla rotulagem documentado em [05-decisao-genai-vs-classificacao.md](05-decisao-genai-vs-classificacao.md) (ou script/template prontos caso faltem fotos).
5. **Latência alvo da demo:** resposta ponta a ponta abaixo de `8s` no fluxo normal (`[PREMISSA]` sujeita à rede local e provedor de IA).

---

## 4. Escopo: O que Entra vs. O que Fica Fora

| Entra na Entrega v2 | Fica Fora (ver [fora-do-escopo.md](fora-do-escopo.md)) |
| :--- | :--- |
| Backend FastAPI + `/backend/data/catalogo.json` validado com Pydantic. | Banco de dados PostgreSQL / Supabase / SQLite. |
| Motor de regras puro e testado (`pytest`) separado da IA. | Multi-loja, login e painel administrativo. |
| Proxy de IA no servidor via `.env` (`.env.example` no repo). | Bot nativo no WhatsApp (Cloud API). |
| Integração real com Langfuse (traces, spans, generation, scores). | Pesquisa de mercado, precificação SaaS e RIPD completo. |
| Front HTML atual ligado à API + Modo Demo manual rotulado. | `subtom_pele`, câmera traseira e provador virtual 2D/3D. |
