# Registro da Fase 4

## 1. Ferramentas e modelos

Fases 0 a 4 (até a Task 4) no Antigravity com o modelo Gemini 4 Hydrogen High. Em 29/11/2026 a cota semanal dos modelos Gemini e dos modelos Claude e GPT do Antigravity esgotou. O trabalho continua no GitHub Copilot (modo Agent). Modelo usado agora: [PERGUNTA EM ABERTO: o nome do modelo atual não está informado no contexto disponível].

## 2. Intervenções do autor (revisão crítica humana)

- O autor conferiu o git log depois da Task 4 e percebeu que o commit refactor(rules) solicitado antes da Task 3 não existia e a cobertura de fronteira do multifocal não havia sido criada. Cobrou a correção.
- O autor revisou a Fase 1 e a Fase 3 com apoio de um assistente externo (Claude, em chat separado) como revisor crítico, sem esse assistente ter acesso ao repositório. O autor aplicou as correções.
- O autor commitou manualmente o histórico de prompts (docs/_entradas/prompts-gemini.md).

## 3. Prompt enviado ao Copilot em 29/11/2026

Você está assumindo este trabalho no meio do caminho. O agente anterior (Antigravity) atingiu o limite de uso de todos os modelos em 29/11/2026. Antes de agir, leia docs/PROGRESSO.md, docs/decisoes.md e docs/PERGUNTAS-ABERTAS.md, e rode git log --oneline e git status para ver o estado real. Mostre um plano curto antes de editar.

REGRAS (continuam valendo)
Português do Brasil, sem travessão em nenhum texto. Conventional Commits, um commit por task. Não invente dados: sem evidência, marque [PREMISSA] ou [PERGUNTA EM ABERTO]. Mostre o plano antes de instalar algo ou usar a rede. Não faça git push. Use o Python do .venv. Nos testes, use mock (nenhuma chamada real à IA ou ao Langfuse).

TAREFAS (pule o que já estiver feito e commitado, e diga o que encontrou)

A) Registro do processo (faça primeiro, em 1 commit: docs(processo): registra intervenções e troca de ferramenta)
Crie docs/_entradas/prompts-fase4.md com estas seções, usando SOMENTE os fatos abaixo, sem acrescentar nada:
1. Ferramentas e modelos: Fases 0 a 4 (até a Task 4) no Antigravity com o modelo Gemini 4 Hydrogen High. Em 29/11/2026 a cota semanal dos modelos Gemini e dos modelos Claude e GPT do Antigravity esgotou. O trabalho continua no GitHub Copilot (modo Agent). Anote o nome do modelo que você está usando agora, que você conhece.
2. Intervenções do autor (revisão crítica humana):
 - O autor conferiu o git log depois da Task 4 e percebeu que o commit refactor(rules) solicitado antes da Task 3 não existia e a cobertura de fronteira do multifocal não havia sido criada. Cobrou a correção.
 - O autor revisou a Fase 1 e a Fase 3 com apoio de um assistente externo (Claude, em chat separado) como revisor crítico, sem esse assistente ter acesso ao repositório. O autor aplicou as correções.
 - O autor commitou manualmente o histórico de prompts (docs/_entradas/prompts-gemini.md).
3. Prompt desta etapa: copie para o arquivo, literalmente, o texto desta mensagem que você recebeu, sob o título "Prompt enviado ao Copilot em 29/11/2026".
Atualize também docs/PROGRESSO.md com uma seção "Intervenções humanas" que aponte para esse arquivo.

B) Pendência da Task 3 (commit: refactor(rules): extrair limiares e pesos para constantes nomeadas)
ALTURA_MIN_MULTIFOCAL_MM com comentário [PREMISSA: validar com óptico], pesos do score (rosto, estilo, material) como constantes nomeadas, docstring de calcular_score com a faixa real (25 a 100), doc 01 consistente com isso, e teste de fronteira do multifocal (altura 30 passa, 29 não). Mostre o pytest.

C) Verificações (sem commit, só relatório)
Mostre o texto do warning do pytest. Confirme com git grep que nenhuma imagem nem dado pessoal é enviado ao Langfuse em telemetry.py. Sem as chaves do Langfuse, o app deve subir com aviso explícito no log (corrija em commit separado se não fizer).

D) Doc 10
docs/_entradas/prompts-gemini.md está preenchido e commitado. Atualize docs/10-resumo-processo.md usando esse conteúdo e o novo docs/_entradas/prompts-fase4.md, removendo os marcadores [PREENCHER PELO AUTOR] que passaram a ter entrada. Não invente nada além do que está em docs/_entradas e do que foi feito nesta revisão.

E) Task 5 (frontend integrado)
Não altere o visual do protótipo além do necessário. Remover: subtom_pele, câmera traseira, chamada direta ao Gemini, fallback falso e trace simulado. Ligar ao backend FastAPI e separar as perguntas do quiz.

F) Task 6 (Modo Demo)
Modo Demo explícito, rotulado "Resultado de exemplo (Modo Demo)", usado só se o usuário ativar. Estados de erro e vazio e acessibilidade básica.

PARADA
Pare ao fim da Task 6. Mostre o pytest e o git log --oneline e resuma em até 10 linhas. Aguarde eu dizer "continuar".

Current workspace structure (file names only):
```text
c:\\Users\\André-PC\\Downloads\\André\\Programação\\vertice-optica-ia
README.md
prototypes/visagismo_ia_consultor_ptico_inteligente_mvp.html
backend/
	requirements.txt
	app/
		__init__.py
		config.py
		gemini_client.py
		main.py
		models.py
		rules.py
		telemetry.py
	tests/
		test_api.py
		test_rules.py
		test_telemetry.py
docs/
	00-diagnostico.md
	01-regras-de-negocio.md
	02-sdd.md
	03-prd.md
	04-arquitetura.md
	05-decisao-genai-vs-classificacao.md
	06-privacidade.md
	07-observabilidade-langfuse.md
	08-design.md
	09-plano-desenvolvimento.md
	10-resumo-processo.md
	PERGUNTAS-ABERTAS.md
	PROGRESSO.md
	decisoes.md
	fora-do-escopo.md
	_entradas/
		documento-sugerido.md
		prompts-gemini.md
```
