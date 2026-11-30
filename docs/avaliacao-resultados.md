# Avaliação Exploratória (n=10)

- **Modelo:** `gemini-3.5-flash-lite`.
- **Acurácia observada de formato:** 6/10 (60.0%).
- **Latência média observada:** aproximadamente 1,96 s.
- **Concordância entre avaliadores:** Não calculada: não há rótulos de um segundo avaliador independente (campos vazios ou `nao_aplicavel`).

## Resultados por foto

| ID | Referência | Predição | Acerto | Iluminação |
| :--- | :--- | :--- | :--- | :--- |
| F01 | quadrado | quadrado | sim | não informada |
| F02 | redondo | redondo | sim | não informada |
| F03 | oval | oval | sim | não informada |
| F04 | oval | oval | sim | não informada |
| F05 | retangular | oval | não | não informada |
| F06 | oval | oval | sim | não informada |
| F07 | coracao | oval | não | não informada |
| F08 | retangular | oval | não | não informada |
| F09 | oval | oval | sim | não informada |
| F10 | retangular | oval | não | não informada |

## Iluminação

| Condição | Casos avaliados | Erros de formato |
| :--- | ---: | ---: |
| não informada | 10 | 4 |

## Casos de erro

- `F05`: referência `retangular`, previsão `oval`, iluminação `não informada`.
- `F07`: referência `coracao`, previsão `oval`, iluminação `não informada`.
- `F08`: referência `retangular`, previsão `oval`, iluminação `não informada`.
- `F10`: referência `retangular`, previsão `oval`, iluminação `não informada`.

## Nota metodológica e limitações

Esta é uma avaliação exploratória de uma amostra reduzida de 10 fotos, sem pretensão de generalizar os resultados. A rotina compara as predições com `consenso_formato` em `rotulos.csv`; ela não cria rótulos de referência a partir das próprias predições.

As 10 imagens da amostra contêm rostos sintéticos, sem exposição de dados biométricos de pessoas reais. A rotulagem de consenso foi realizada com apoio de um guia visual de proporções faciais, sem duplo avaliador óptico independente.

O principal achado técnico foi a tendência do `gemini-3.5-flash-lite` em classificar rostos `retangular` e `coracao` como `oval`, contribuindo para a acurácia observada de 60%. Esse resultado reforça o papel da IA como apoio, e não como sistema decisório.

O schema `AnaliseFacialVLM` não fornece uma confiança calibrada. Por isso, a coluna `confianca` em `predicoes_gemini.csv` fica vazia e nenhum valor de confiança é estimado.
