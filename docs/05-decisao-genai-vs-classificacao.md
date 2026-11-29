# 05. Decisão Técnica: GenAI vs. Classificação Geométrica

Este documento compara três abordagens para extração e classificação facial no **Visagismo IA**, define o protocolo de avaliação empírica e declara a opção oficial do projeto.

---

## 1. Matriz Comparativa (A vs. B vs. C)

| Critério | (A) VLM Multimodal (Structured Output) | (B) MediaPipe Face Landmarker + Razões Geométricas + Regras | (C) Híbrido (MediaPipe Local + VLM/LLM) |
| :--- | :--- | :--- | :--- |
| **Custo por análise** | Variável por token (`~US$ 0.001` est. no `gemini-2.5-flash` `[PREMISSA]`). | Zero por chamada (execução em CPU local). | Reduz custo em fotos inválidas (bloqueio local) ou usa só LLM de texto sobre JSON geométrico. |
| **Latência** | Média (`1,5s a 3,5s` para visão + `0,8s a 1,8s` texto `[PREMISSA]`). | Muito baixa (`< 150 ms` local `[PREMISSA]`). | Média (`~150 ms` pré-filtro + chamada IA quando válida `[PREMISSA]`). |
| **Acurácia** | Sem medição local ainda; depende de prompt e qualidade da foto (`[PERGUNTA EM ABERTO]`). | Depende de calibração empírica de razões (testa/maçãs/mandíbula/altura) em fotos 2D; sensível a perspectiva/pose. | Combina checagem geométrica objetiva de ângulo/rosto com interpretação semântica do VLM/LLM. |
| **Explicabilidade** | Baixa na classificação interna (caixa preta), alta na redação consultiva em linguagem natural. | Alta e 100% auditável (razões numéricas e limiares explícitos); justificativa rígida por templates se sem LLM. | Alta na etapa de validação/medidas e natural na redação consultiva. |
| **Privacidade (LGPD)** | Menor: envia bytes da selfie a provedor externo em RAM. | Máxima: imagem nunca sai do servidor; apenas JSON numérico segue adiante. | Intermediária (se VLM recebe foto válida) ou máxima (se só razões geométricas vão ao LLM). |
| **Esforço na demo** | **Baixo:** 1 integração HTTP + schema Pydantic, sem calibrar heurísticas de landmarks. | **Médio/Alto:** extrair 468/478 landmarks, corrigir rotação e calibrar limiares para 6 classes sem dataset prévio. | **Alto:** mantém duas pipelines (dependências nativas + API externa) e dobra pontos de falha na demo. |

*(Nota sobre ambiente: verificação no PyPI em `29/11/2026` confirma que `mediapipe` lista suporte oficial de Python `3.9` a `3.14`, removendo o bloqueio técnico de versão da `DEC-01`, porém o esforço de calibração sem dataset permanece.)*

---

## 2. Escolha Oficial do Núcleo

- **Opção Oficial Escolhida:** **(A) VLM Multimodal com Structured Output** para extração de atributos faciais + geração de justificativa sobre os SKUs já eleitos pelo **motor determinístico de regras**.
- **Justificativa:** é a menor solução funcional com acurácia zero-shot viável para 6 formatos sem dataset prévio de calibração, entrega justificativa natural exigida pela consultoria e gera telemetria completa (`generation`, custo, tokens, versão de prompt) no Langfuse.
- **Uso da Opção (B) como Baseline:** MediaPipe Face Landmarker + razões geométricas será comparado contra (A) no plano de avaliação abaixo para medir objetivamente o ganho (ou perda) de acurácia antes de eventual migração para (C).

---

## 3. Plano de Avaliação Empírica (10 a 15 Fotos)

1. **Coleta e Consentimento:** reunir `10` a `15` fotos frontais variadas (iluminação, formatos distintos e `2` a `3` casos negativos como óculos escuros ou perfil), mediante consentimento explícito dos participantes apenas para esta avaliação acadêmica.
2. **Dupla Rotulagem Humana:** `2` avaliadores rotulam independentemente cada foto em `rosto_valido` (`true`/`false`) e `formato_rosto` (6 classes canônicas). Casos divergentes são resolvidos por consenso para formar o gabarito.
3. **Métricas Calculadas:**
   - **Concordância entre avaliadores:** percentual de acordo simples e Kappa de Cohen (`\kappa`).
   - **Acurácia e Matriz de Confusão (`6 x 6`):** acertos exatos do modelo (A) e do baseline geométrico (B) frente ao gabarito consensual.
   - **Taxa de detecção de inválidos:** acerto em bloquear óculos escuros / foto inválida (`rosto_valido == false`).
4. **Critério de Aprovação para a Demo `[PREMISSA]`:**
   - Concordância inter-avaliadores `>= 70%` (mostrando que a tarefa visual é consistente);
   - Acurácia do núcleo oficial (A) `>= 70%` nas fotos válidas ou superior ao baseline geométrico (B);
   - `100%` de bloqueio nos casos negativos críticos (óculos escuros) e `100%` de aderência ao schema JSON.

---

## 4. Fontes Consultadas
- Google AI for Developers (`ai.google.dev`), preços e modelos da Gemini API, acesso em `29/11/2026`.
- PyPI e Google AI Edge (`pypi.org`, `ai.google.dev`), suporte Python `3.9` a `3.14` para `mediapipe`, acesso em `29/11/2026`.
