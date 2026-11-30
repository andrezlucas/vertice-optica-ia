# Avaliação Exploratória (n=10)

**Status:** template aguardando predições do modelo e revisão das referências.

## Configuração e limitações

- **Modelo:** `gemini-3.5-flash-lite`.
- **Amostra:** 10 fotos. Este tamanho reduzido permite apenas uma avaliação exploratória e não sustenta generalização para outras pessoas, condições ou populações.
- **Acurácia observada de formato:** `[PENDENTE: executar o script depois de preencher os dez consensos]`.
- **Concordância entre avaliadores:** não calculada enquanto `avaliador_2_*` estiver vazio ou marcado como `nao_aplicavel`. Não houve um segundo avaliador humano independente nesta etapa.
- **Rotulagem de referência:** revisar as referências antes de preencher `consenso_formato`. Registrar a revisão do autor e a assistência de visão computacional somente depois que essa revisão ocorrer. As predições do mesmo modelo não devem ser copiadas automaticamente como verdade de referência.
- **Confiança:** não fornecida pelo schema `AnaliseFacialVLM`; a coluna `confianca` em `predicoes_gemini.csv` fica vazia, sem estimativa inventada.

## Resultados por foto

| ID | Iluminação | Referência consensual | Formato predito | Acerto |
| :--- | :--- | :--- | :--- | :--- |
| F01 | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` |
| F02 | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` |
| F03 | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` |
| F04 | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` |
| F05 | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` |
| F06 | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` |
| F07 | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` |
| F08 | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` |
| F09 | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` |
| F10 | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` |

## Casos de erro e iluminação

`[PENDENTE: o script preencherá esta seção quando houver dez consensos e predições reais.]`

## Nota metodológica

O script compara as predições com `consenso_formato` em `rotulos.csv` e calcula acurácia exata somente quando os dez consensos estão preenchidos. Quando não há um segundo avaliador independente, a concordância entre avaliadores é não aplicável. A revisão do autor sobre as referências deve ser confirmada antes de interpretar o resultado. O script não produz previsões durante os testes e esta avaliação ainda não foi executada.
