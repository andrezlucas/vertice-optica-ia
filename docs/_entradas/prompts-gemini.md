# Prompts e IAs da Geração Original

## 1. Ferramentas e Modelos Utilizados
- Modelo: Gemini 4 Hydrogen, esforço alto
- Ambiente: chat do Gemini (projeto)
- Artefatos gerados pelo próprio chat: documentação completa, PDFs, ZIP com .md, MVP em HTML
- Datas visíveis no histórico: 18/11 (documentação), 19/11 (resumo em PDF), 25/11 (MVP e ajustes)

## 2. Sequência de Prompts Originais

> Nota: as seções 2.2 a 2.5 são resumos dos pedidos feitos no chat, não transcrições literais. O histórico completo está no chat original do Gemini.

### 2.1 Ideação e escopo (prompt inicial)
Texto do autor, como enviado:
> "eu preciso fazer isso: minha ideia é colocar uma ia em loja de oculos, por exemplo, a pessoa manda a foto do rosto de varios angulos e a ia vai saber qual o tipo de oculos fica bom pro rosto dela e sugerir algumas armações especificas"

Lista de entregas colada no mesmo prompt: modelo de negócio, SDD, wireframe (design system), documento de arquitetura PRD, documento sugerido, plano de desenvolvimento, resumo do passo a passo (frameworks, prompts e IAs), GenAI OU classificação, observabilidade com Langfuse.

Resposta relevante da IA: análise crítica da ideia. Contrapôs a exigência de várias fotos (propôs 1 selfie frontal mais 3 perguntas), propôs arquitetura híbrida, alertou sobre LGPD e falta de escala métrica.

### 2.2 Consolidação em documento único
Pedi um arquivo bem dividido e organizado com todas as estruturas, aproveitando a análise crítica inicial.

### 2.3 Conversão para PDF
Pedi a conversão do arquivo para PDF mantendo o conteúdo, com visual mais estilizado.

### 2.4 Resumo para explicar o projeto
Pedi um resumo dos principais pontos para explicar a outras pessoas, e depois o mesmo resumo em PDF.

### 2.5 Formato pedido pelo professor
Enviei prints das mensagens do professor e perguntei se ele queria Markdown. A IA recomendou repositório público no GitHub com README e pasta /docs em Markdown, e alertou sobre chaves de API no .gitignore.

### 2.6 Geração do pacote para o GitHub
> "Quero sim" (aceitando a oferta do ZIP com 5 arquivos .md)
Resultado: README.md, docs/01 a 04 e .gitignore.

### 2.7 Pergunta de viabilidade
> "esse projeto será que é complexo demais pra fazer?"
Resposta relevante da IA: a arquitetura completa seria complexa demais; recomendou cortar PostgreSQL, MediaPipe e login multi-loja no MVP.
Observação do autor: a documentação publicada manteve PostgreSQL e MediaPipe mesmo após essa recomendação.

### 2.8 Nome do projeto e e-mail ao professor
> "qual o nome geral do projeto?" e "qual nome eu coloco em assunto pra mandar o emai lpra o professor"

### 2.9 MVP funcional
> "Quero que faça um mvp funcional para testar aqui rápido, não tenho como conectar em banco ou algo assim"
Resultado: HTML com catálogo em memória (12 itens), 4 telas e integração com Gemini.

### 2.10 Ajustes do MVP (rodada 1)
> "O mvp ficou excelente, Faça uma modificacao no projeto para conseguir clicar para virar a câmera, pra eu conseguir usar tanto a câmera de selfie quanto a câmera de trás, quero que coloque mais modelos de óculos também e que você quando eu clicar pra aceitar o uso da câmera, ele não precise volta pra tela inicial pra eu aceitar novamente o lgpd"
Resultado: alternância de câmera, catálogo de 24 itens, foto lateral opcional.

### 2.11 Correção de bug (rodada 2)
> "Tá com algum problema, eu Clico no botão de lgp e Clico pra avançar mas não avança mais"
Resultado: remoção do sessionStorage e reestruturação da navegação entre etapas.

## 3. Observações do Autor
- Ajustes manuais realizados após a geração: nenhum. Todas as correções foram pedidas por novos prompts (seções 2.10 e 2.11).
- Erros da IA percebidos pelo autor:
  - O MVP original não permitia alternar para a câmera traseira.
  - Ao aceitar o uso da câmera no navegador, o app voltava à tela inicial e exigia aceitar o LGPD de novo (corrigido no prompt 2.10).
  - Após essa correção, o botão de aceite do LGPD deixou de avançar para a próxima etapa (corrigido no prompt 2.11, com remoção do sessionStorage).
- Nota: os documentos foram aceitos sem revisão técnica independente antes desta revisão v2.

## 4. Pedido do professor (transcrição)

Lista de entregas:
- modelo de negócio (ideação)
- SDD (uma especificação funcional do projeto)
- um wireframe (design system) como vai ficar
- um documento de arquitetura PRD
- documento que foi sugerido (traz para a gente discutir)
- um plano de desenvolvimento
- resumo do passo a passo que vocês fizeram, quais frameworks usaram (prompts e IA usadas)
- Gen.ai OU um modelo de classificação
- observabilidade do projeto usando Langfuse

Mensagem de 19/11/2026 (WhatsApp, registrada também no Discord):
"Preciso do link do github do que tínhamos combinado nas semanas anteriores com as documentações das ideias de vcs. Vou tentar dar uma revisada nesse fds"