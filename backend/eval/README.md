# Pasta de Avaliação Empírica (`doc 05`)

- Coloque as `10` fotos consentidas em `backend/eval/fotos/` nomeadas `F01.jpg` até `F10.jpg` (ou `.png`). O conteúdo de `fotos/` é ignorado pelo `.gitignore` para nunca expor imagens pessoais no repositório.
- Preencha `backend/eval/fontes.csv` apenas com IDs e registro de consentimento (sem nomes pessoais).
- Configure `GEMINI_API_KEY` no `.env`. O script usa `gemini-3.5-flash-lite` e exige `consentimento_obtido=sim` para cada foto antes de enviar qualquer imagem.
- Execute da raiz do repositório com `.\.venv\Scripts\python.exe -m backend.scripts.avaliar_dataset`. Quando `consenso_formato` estiver vazio, as predições são salvas em `backend/eval/predicoes_gemini.csv` para revisão. O campo de confiança fica vazio porque o schema do modelo não fornece esse valor.
- Depois da revisão humana, preencha `consenso_formato` com as referências validadas. Os campos do segundo avaliador podem conter `nao_aplicavel`; nesse caso, o script não calcula concordância entre avaliadores. Com os dez consensos preenchidos, o script calcula a acurácia observada e atualiza `docs/avaliacao-resultados.md`.
- A execução do script faz chamadas reais ao Gemini e transmite as fotos consentidas ao provedor. Ela não é executada pelos testes.
