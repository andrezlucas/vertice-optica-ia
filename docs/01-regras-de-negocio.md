# 01. Regras de Negócio, Visagismo e Catálogo (v2)

Este documento define o glossário canônico, as dimensões do questionário, os filtros ópticos determinísticos e o algoritmo de pontuação do motor de recomendação.

---

## 1. Glossário e Enums Canônicos

Todos os arquivos de código, `/backend/data/catalogo.json`, schemas Pydantic, API e testes devem usar estritamente os valores abaixo (minúsculos e sem acento):

| Campo | Valores Canônicos |
| :--- | :--- |
| `formato_rosto` | `redondo`, `quadrado`, `oval`, `coracao`, `diamante`, `retangular` |
| `largura_aparente` | `estreita`, `media`, `larga` |
| `altura_ponte_nasal` | `baixa`, `media`, `alta` |
| `uso` / `categoria` | `grau`, `solar` |
| `faixa_grau` | `leve_medio`, `alto`, `nao_se_aplica` |
| `tipo_lente` | `visao_simples`, `multifocal`, `solar_sem_grau` |
| `estilo` | `classico`, `moderno`, `discreto`, `ousado` |
| `material` (catálogo) | `acetato`, `metal`, `titanio`, `misto` |
| `material_preferido` (quiz) | `indiferente`, `acetato`, `metal` (no matching, `metal` aceita `metal`, `titanio` e `misto`) |
| `formato_armacao` | `redonda`, `quadrada`, `retangular`, `aviador`, `gatinho`, `oval`, `wayfarer`, `geometrica` |
| `tipo_aro` (campo novo) | `fechado`, `meio_aro`, `fio_nylon`, `balgriff` |
| `estoque` | inteiro `>= 0` (substitui `quantidade_estoque`) |

---

## 2. Dimensões Separadas do Questionário (Quiz)

Para evitar mistura entre finalidade, grau e desenho da lente, o questionário coleta 4 campos ortogonais:
1. **`estilo`:** `classico` | `moderno` | `discreto` | `ousado`.
2. **`uso`:** `grau` | `solar`.
3. **`faixa_grau`** (habilitado quando `uso == "grau"`; caso contrário `nao_se_aplica`):
   - `leve_medio`: até `3,75` dioptrias esféricas e `< 2,00` cilíndricas `[PREMISSA: validar com óptico]`.
   - `alto`: `>= 4,00` dioptrias esféricas ou `>= 2,00` cilíndricas (em módulo) `[PREMISSA: validar com óptico]`.
4. **`tipo_lente`** (habilitado quando `uso == "grau"`; caso contrário `solar_sem_grau`):
   - `visao_simples` | `multifocal`.
5. **`material_preferido`:** `indiferente` | `acetato` | `metal`.

---

## 3. Regras Técnicas Ópticas e de Estoque (Filtros Rígidos)

As restrições técnicas têm **precedência absoluta** sobre qualquer preferência estética ou matriz de visagismo:

- **RN01 (Estoque ativo obrigatório):** entram apenas itens com `ativo == true` e `estoque > 0`.
- **RN02 (Separação por uso):** `item.categoria == quiz.uso` (`grau` ou `solar`).
- **RN03 (Grau alto):** se `quiz.faixa_grau == "alto"`, exigir `item.suporta_grau_alto == true` e `item.tipo_aro == "fechado"` (bloqueia `fio_nylon`, `balgriff` e `meio_aro`, que expõem a borda da lente) `[PREMISSA: validar com óptico]`.
- **RN04 (Multifocal):** se `quiz.tipo_lente == "multifocal"`, exigir `item.altura_aro_mm >= 30` para comportar os campos de longe, intermediário e perto `[PREMISSA: validar com óptico]`.
- **RN05 (Zero alucinação de produtos):** a IA recebe a imagem apenas para inferir atributos faciais (`formato_rosto`, `largura_aparente`, `altura_ponte_nasal`) e redigir justificativas; a seleção e o score dos SKUs são 100% determinísticos no motor de regras.

---

## 4. Matriz de Visagismo (Heurística de Demonstração)

> [!WARNING]
> Esta matriz **não foi validada por profissional óptico ou visagista** e deve ser tratada como **heurística de demonstração**. Armações classificadas como `evitada` sofrem penalização no score, mas não invalidam restrições ópticas.

| `formato_rosto` | Armações Priorizadas | Armações Evitadas | Demais |
| :--- | :--- | :--- | :--- |
| `redondo` | `retangular`, `quadrada`, `geometrica`, `wayfarer` | `redonda`, `oval` | Neutras |
| `quadrado` | `redonda`, `oval`, `aviador`, `gatinho` | `quadrada`, `retangular` | Neutras |
| `oval` | `aviador`, `retangular`, `redonda`, `geometrica`, `wayfarer` | *(nenhuma por formato base)* | Neutras |
| `coracao` | `aviador`, `redonda`, `oval` | `gatinho`, `wayfarer` | Neutras |
| `diamante` | `oval`, `gatinho`, `retangular` | `quadrada` | Neutras |
| `retangular` | `quadrada`, `aviador`, `redonda` | `retangular` | Neutras |

*(Nota: a antiga indicação de "aro fino ou meio-aro" para `coracao` foi removida da matriz de formatos para eliminar o conflito com a RN03 em casos de grau alto.)*

---

## 5. Fórmula Determinística do Score e Regra de Menos de 3 Itens

Para cada item elegível após `RN01` a `RN04`, calcula-se `score_total` inteiro (faixa real de `25` a `100` pontos, sendo `25` o mínimo `10 + 10 + 5` e `100` o máximo `50 + 30 + 20`):

$$\text{score\_total} = \text{subscore\_rosto} + \text{subscore\_estilo} + \text{subscore\_material}$$

- **`subscore_rosto` (10 a 50 pts):** `priorizada = 50`, `neutra = 30`, `evitada = 10` (penaliza sem excluir do pool elegível).
- **`subscore_estilo` (10 a 30 pts):** `item.estilo == quiz.estilo -> 30`; caso contrário `10`.
- **`subscore_material` (5 a 20 pts):** se `material_preferido == "indiferente"` -> `20`; se `acetato` e `item.material == "acetato"` -> `20` (senão `5`); se `metal` e `item.material` em `{metal, titanio, misto}` -> `20` (senão `5`).
- **Desempate:** maior `score_total`, maior `subscore_rosto`, maior `estoque`, menor `sku` em ordem alfabética.
- **RN06 (Menos de 3 itens):** preferências estéticas (`evitada`, `estilo`, `material_preferido`) apenas reduzem pontuação e nunca zeram o pool se houver itens ópticos válidos. Se o filtro óptico estrito (`RN01` a `RN04`) retornar `1` ou `2` itens, o sistema retorna exatamente esses `1` ou `2` itens sem inventar o terceiro; se retornar `0`, devolve lista vazia para exibição do estado vazio.

---

## 6. Validação de Imagem e Campos do Catálogo

- A entrada deve conter **1 rosto humano frontal** sem óculos escuros nem obstrução ocular.
- Novos campos obrigatórios no `/backend/data/catalogo.json` em relação ao protótipo v1: `tipo_aro` (`fechado` por padrão para os 24 itens em acetato/metal/misto estruturado, `meio_aro` ou `fio_nylon` onde aplicável, garantindo coerência com `suporta_grau_alto`) e `ativo` (`true`).
