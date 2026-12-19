# Vértice Óptica: Consultoria Visagista com IA

Aplicação web de visagismo óptico desenvolvida durante a Residência Tecnológica (Porto Digital/Deloitte) que recebe uma selfie, identifica atributos geométricos do rosto com um modelo multimodal e recomenda até três armações de um catálogo local. A escolha dos produtos é feita por regras determinísticas no backend; a IA não seleciona nem inventa SKUs.

> [!IMPORTANT]
> Projeto desenvolvido com foco em arquitetura de IA aplicada, não destinado a uso clínico ou comercial sem validação profissional óptica e revisão jurídica de privacidade. Na avaliação exploratória inicial com rostos sintéticos (`n=10`, acurácia de 60% com tendência à classe `oval`), identificou-se a necessidade de limitar o modelo à extração de atributos e manter toda a seleção de produtos sob regras determinísticas no backend. Detalhes em [avaliação e limitações](docs/avaliacao-resultados.md).

## O que a aplicação faz

1. Solicita consentimento e recebe uma selfie frontal pela câmera ou por upload. A imagem opcional de perfil lateral pode ser anexada.
2. Coleta estilo, uso (grau ou solar), faixa de grau, tipo de lente e preferência de material.
3. Envia a imagem ao backend, que consulta a Gemini API para extrair `formato_rosto`, `largura_aparente` e `altura_ponte_nasal` em JSON estruturado.
4. Filtra e ranqueia armações disponíveis com regras locais e, em seguida, usa a IA apenas para redigir o resumo consultivo e justificativas dos itens selecionados.
5. Exibe de uma a três opções, permite pré-visualizar uma mensagem para WhatsApp e registra feedback no Langfuse quando configurado.

O Modo Demo é ativado manualmente, gera um perfil fixo sem imagem ou chamada externa e identifica o resultado como exemplo.

## Tecnologias e ferramentas

| Camada | Tecnologias e uso |
| :--- | :--- |
| **Frontend** | HTML5, CSS3 e JavaScript sem framework. Tailwind CSS é carregado pelo CDN; as fontes Inter, Playfair Display e Plus Jakarta Sans vêm do Google Fonts. A interface tem quatro etapas, layout responsivo, câmera via `getUserMedia`, redimensionamento/compressão de imagem no `canvas` e chamadas `fetch` à API. |
| **Backend/API** | Python 3.14.7, FastAPI 0.165.0, Pydantic 2.14.4 e Uvicorn 0.55.0. FastAPI também serve a interface e os arquivos estáticos. |
| **Integração de IA** | Gemini API, acessada pelo backend via HTTP assíncrono com HTTPX 0.29.0. O cliente envia instruções de saída JSON Schema, valida as respostas com Pydantic e calcula uso/custo estimado de tokens. A chave não é enviada ao navegador. |
| **Catálogo e configuração** | Catálogo de demonstração em JSON, validado pelo Pydantic; `python-dotenv` carrega configurações do `.env`. Não há banco de dados. |
| **Observabilidade** | Langfuse Python SDK 5.2.0 para traces, spans, generations, tokens, custo, latência e scores. A integração pode ficar desativada sem credenciais. |
| **Qualidade e avaliação** | Pytest 9.2.0, FastAPI `TestClient` e mocks para testes sem chamadas de rede; script Python para avaliação exploratória do dataset com chamadas reais à Gemini API. |
| **Interface e ativos** | Fotografias locais ilustrativas provenientes do Pexels, com créditos em [`frontend/assets/oculos/CREDITS.md`](frontend/assets/oculos/CREDITS.md); ilustrações SVG são usadas como fallback. Tailwind e Google Fonts dependem de serviços externos no navegador. |

As dependências Python estão fixadas em [`backend/requirements.txt`](backend/requirements.txt). O frontend não possui etapa de build nem dependências npm.

## Arquitetura e técnicas implementadas

```text
Navegador
  └── FastAPI
       ├── Gemini VLM: extrai atributos faciais em saída estruturada
       ├── Motor Python: filtra e ranqueia catálogo local
       ├── Gemini LLM: explica apenas os SKUs previamente selecionados
       └── Langfuse: registra telemetria sem imagem
```

- **IA limitada a tarefas específicas:** uma geração multimodal extrai atributos faciais; uma segunda geração redige justificativas. O motor determinístico fica entre elas e controla quais produtos podem aparecer.
- **Saída estruturada e validação:** enums e modelos Pydantic validam catálogo, quiz, análise facial e respostas HTTP; respostas de IA fora do schema geram erro explícito, sem diagnóstico ou produto substituto inventado.
- **Filtros ópticos com precedência sobre preferências:** exige produto ativo, estoque positivo e categoria compatível; para grau alto exige suporte estrutural e aro fechado; para multifocal, altura de aro de pelo menos 30 mm.
- **Pontuação explicável:** soma sub-scores de formato do rosto (50/30/10), estilo (30/10) e material (20/5). O desempate usa score facial, estoque e SKU. Preferências estéticas podem diminuir a pontuação, mas não removem itens tecnicamente elegíveis; se houver menos de três opções, não se inventa o restante.
- **Resiliência e erros transparentes:** valida consentimento, conteúdo Base64, tipo de imagem e limite de 5 MB; expõe erros de validação, rosto inválido, indisponibilidade, timeout ou schema inválido. O cliente HTTP assíncrono fixa o transporte IPv4.
- **Minimização de dados:** o frontend não persiste dados em `localStorage` ou `sessionStorage`; o backend mantém a imagem em memória durante o processamento e descarta as referências após a chamada visual. A imagem é transmitida ao Google Gemini e nunca deve ser enviada ao Langfuse.
- **Privacidade na observabilidade:** traces usam identificador aleatório e podem conter resumo do quiz, enums faciais, SKUs, tokens, custo, latência e scores; não incluem imagem ou dados pessoais diretos. Sem as chaves do Langfuse, a API continua operando sem enviar traces.
- **Sem fallback enganoso:** falhas da IA não são convertidas em um rosto oval nem em uma recomendação apresentada como resultado real. A demonstração offline é um endpoint distinto, opt-in e rotulado.

As regras são premissas para demonstração e estão detalhadas em [Regras de Negócio](docs/01-regras-de-negocio.md). O consentimento técnico não elimina a necessidade de avaliar retenção e tratamento de dados pelo provedor externo; veja [Privacidade e LGPD](docs/06-privacidade.md).

## Endpoints da API

| Método e rota | Finalidade |
| :--- | :--- |
| `GET /health` | Estado da API e quantidade de itens carregados. |
| `GET /api/v1/catalogo` | Catálogo validado pelo backend. |
| `POST /api/v1/recomendar` | Fluxo real: consentimento, imagem, quiz, análise Gemini, motor de regras e justificativas. |
| `POST /api/v1/feedback` | Registra score `0` ou `1` associado ao `trace_id` no Langfuse. |
| `POST /api/v1/demo` | Retorna exemplo determinístico sem imagem, Gemini, trace ou telemetria; controlado por `DEMO_MODE_ALLOWED`. |

A documentação interativa do FastAPI fica em `http://127.0.0.1:8000/docs` enquanto o servidor estiver ativo.

## Executar localmente

Execute os comandos a partir da raiz do repositório.

### 1. Criar ambiente virtual e instalar dependências

No PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
```

No macOS/Linux, ative com `source .venv/bin/activate` e instale com `python -m pip install -r backend/requirements.txt`.

### 2. Configurar variáveis de ambiente

```powershell
Copy-Item .env.example .env
```

Preencha `GEMINI_API_KEY` no `.env` para usar análises reais. O modelo padrão é `gemini-3.5-flash-lite`, alterável por `GEMINI_MODEL`. `LANGFUSE_PUBLIC_KEY` e `LANGFUSE_SECRET_KEY` são opcionais; sem elas, a aplicação registra um aviso e não envia telemetria. Veja [`.env.example`](.env.example) para as demais opções.

**Não versione o `.env` nem compartilhe chaves.** O `.gitignore` já exclui esse arquivo; `.env.example` contém apenas valores ilustrativos.

### 3. Iniciar a aplicação

```powershell
python -m uvicorn backend.app.main:app --reload
```

Abra `http://127.0.0.1:8000`. O backend serve o frontend na rota `/` e os recursos estáticos. Para captura por câmera, permita o acesso no navegador; também é possível enviar uma imagem.

## Testes e avaliação

### Testes automatizados

```powershell
python -m pytest
```

Os testes cobrem API, schemas, filtros e ordenação determinística, integração de IA, telemetria e script de avaliação. Gemini e Langfuse são simulados com mocks, portanto a suíte não precisa de chaves nem faz chamadas externas.

### Avaliação exploratória do modelo

O script executa chamadas reais à Gemini API. Antes de executá-lo:

1. Coloque as imagens consentidas `F01` a `F10` em `backend/eval/fotos/` (essa pasta é ignorada pelo Git).
2. Confira os registros de consentimento em `backend/eval/fontes.csv` e os rótulos/referências em `backend/eval/rotulos.csv`.
3. Configure `GEMINI_API_KEY` no `.env`.
4. Execute:

```powershell
python -m backend.scripts.avaliar_dataset
```

O script usa `gemini-3.5-flash-lite`, salva predições em `backend/eval/predicoes_gemini.csv` e, quando há consenso completo, atualiza `docs/avaliacao-resultados.md`. Não executa como parte dos testes automatizados. Os resultados existentes são exploratórios, têm amostra pequena e não devem ser interpretados como validação profissional.

## Estrutura do repositório

```text
backend/
  app/                 API, configuração, schemas, regras, Gemini e Langfuse
  data/catalogo.json   catálogo demonstrativo validado pelo Pydantic
  eval/                dados de avaliação, consentimentos e instruções
  scripts/             execução da avaliação empírica
  tests/               testes automatizados com mocks
frontend/
  index.html           estrutura da aplicação
  styles.css           identidade visual e responsividade
  app.js               fluxo de tela, câmera, API e renderização
  assets/oculos/       fotografias ilustrativas e créditos
docs/                  requisitos, decisões, arquitetura, privacidade e avaliação
prototypes/
  visagismo_ia_consultor_ptico_inteligente_mvp.html
                       protótipo monolítico original, mantido como referência
```

## Documentação do projeto

- [Diagnóstico técnico e de produto](docs/00-diagnostico.md)
- [Regras de negócio, visagismo e catálogo](docs/01-regras-de-negocio.md)
- [Especificação funcional e de software (SDD)](docs/02-sdd.md)
- [PRD](docs/03-prd.md)
- [Arquitetura, contratos e orçamento](docs/04-arquitetura.md)
- [Decisão GenAI vs. classificação](docs/05-decisao-genai-vs-classificacao.md)
- [Privacidade e LGPD](docs/06-privacidade.md)
- [Observabilidade com Langfuse](docs/07-observabilidade-langfuse.md)
- [Design, wireframes e acessibilidade](docs/08-design.md)
- [Plano de desenvolvimento](docs/09-plano-desenvolvimento.md)
- [Resumo do processo](docs/10-resumo-processo.md)
- [Resultados da avaliação](docs/avaliacao-resultados.md)
- [Decisões arquiteturais](docs/decisoes.md), [perguntas abertas](docs/PERGUNTAS-ABERTAS.md) e [itens fora do escopo](docs/fora-do-escopo.md)
- [Roteiro de apresentação](docs/roteiro-apresentacao.md) e [diferenças entre protótipos](docs/gap-prototipo.md)
