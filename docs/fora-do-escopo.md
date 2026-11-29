# Itens Fora do Escopo (Revisão v2)

Este projeto é uma demonstração acadêmica de processo profissional de engenharia de software com IA. Para manter o sistema funcional de ponta a ponta sem complexidade desnecessária, os itens abaixo ficam explicitamente fora desta entrega:

- **Banco de dados (PostgreSQL, Supabase ou SQLite):** substituído por `/backend/data/catalogo.json` validado com Pydantic e observabilidade no Langfuse, evitando infraestrutura de persistência sem ganho para a demo.
- **Arquitetura multi-loja e gestão de tenants:** o protótipo atende uma única loja demonstrativa ("Ótica Prime"), eliminando tabelas, slugs e isolamento por loja.
- **Painel administrativo da ótica:** cadastro, edição ou importação CSV de armações não são necessários para demonstrar o fluxo consultivo nem a arquitetura.
- **Bot nativo no WhatsApp (Cloud API):** o envio no protótipo permanece como link de pré-visualização `wa.me` no cliente, sem webhooks nem integração oficial de mensageria.
- **Pesquisa de mercado e hipóteses de precificação SaaS:** fora do foco de engenharia de software e observabilidade desta demonstração.
- **RIPD completo (Relatório de Impacto à Proteção de Dados):** substituído por análise objetiva de fluxo de dados, minimização e consentimento em [06-privacidade.md](06-privacidade.md), com marcação de revisão jurídica pendente.
- **Rate limiting por loja e autenticação comercial:** desnecessários para ambiente de demonstração controlada em sala de aula.
- **Provador visual 2D/3D em tempo real:** exigiria calibração geométrica avançada de overlay de imagem sem agregar valor à demonstração das regras e da observabilidade.
- **Extração de `subtom_pele` (`DEC-02 [PROVISÓRIA]`):** removida por minimização LGPD e risco de proxy de dado sensível sem uso no motor de regras.
- **Captura por câmera traseira (`DEC-03 [PROVISÓRIA]`):** removida para evitar coleta de imagem de terceiros sem fluxo dedicado de consentimento.
