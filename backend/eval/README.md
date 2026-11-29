# Pasta de Avaliação Empírica (`doc 05`)

- Coloque as `10` fotos consentidas em `backend/eval/fotos/` nomeadas `F01.jpg` até `F10.jpg` (ou `.png`). O conteúdo de `fotos/` é ignorado pelo `.gitignore` para nunca expor imagens pessoais no repositório.
- Preencha `backend/eval/fontes.csv` apenas com IDs e registro de consentimento (sem nomes pessoais).
- Preencha `backend/eval/rotulos.csv` com a rotulagem independente dos 2 avaliadores e o consenso.
- Execute o script `backend/scripts/avaliar_dataset.py` para gerar as métricas em `docs/avaliacao-resultados.md`.
