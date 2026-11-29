# 08. Design System, Wireframes e Acessibilidade (Resumo de 1 Página)

## 1. Design System e Acessibilidade Básica
- **Paleta:** fundo `#F8F9FA`, cards `#FFFFFF`, borda `#E2E8F0`, primária `#0F172A`, destaque `#0D9488`, texto principal `#1E293B`, secundário `#64748B`, sucesso `#16A34A`, erro `#DC2626`.
- **Tipografia:** `Plus Jakarta Sans` (títulos) e `Inter` (corpo).
- **Acessibilidade obrigatória (correção do protótipo):**
  - **Fonte mínima:** corpo `>= 14px` e rótulos auxiliares `>= 12px` (substituindo textos `10px`/`11px`).
  - **Contraste:** mínimo `4.5:1` (`WCAG AA`) entre texto e fundo.
  - **Alvo de toque:** mínimo `44x44px` em chips, botões de modal, fechar e feedback.
  - **Semântica:** modais com `role="dialog"`, `aria-modal="true"` e fechamento via `Esc`.

## 2. Wireframe das 4 Etapas e Estados Especiais

```text
+-------------------------------+  +-------------------------------+
| ETAPA 1/4: INÍCIO E LGPD      |  | ETAPA 2/4: SELFIE FRONTAL     |
| Ótica Prime [Catálogo] [Demo] |  | < Voltar       Câmera Frontal |
| 1. Selfie frontal             |  | [Visor 4:3 com guia oval]     |
| 2. Quiz óptico e de estilo    |  | (Tirar Foto) / [Galeria]      |
| 3. Até 3 sugestões reais      |  | + Foto lateral (opcional)     |
| [x] Aceite LGPD (c/ provedor)  |  | [Continuar para Perguntas]    |
| [Começar Análise]             |  +-------------------------------+
+-------------------------------+
+-------------------------------+  +-------------------------------+
| ETAPA 3/4: QUIZ SEPARADO      |  | ETAPA 4/4: RESULTADO / ERRO   |
| 1. Estilo (4 chips)           |  | [Selo DEMO se modo manual]    |
| 2. Uso: [Grau] [Solar]        |  | Rosto: Quadrado (sem subtom)  |
| 3. Faixa grau* / Tipo lente*  |  | Cards 1..3 (SVG, Score, Just.)|
| 4. Material (3 chips)         |  | [Reservar no WhatsApp]        |
| (*ocultos se Solar)           |  | [Gostei] [Não curti]          |
+-------------------------------+  +-------------------------------+
```

- **Estado de Erro (`422` rosto inválido ou `502`/`503`/`504` falha de IA):** banner destacado `#DC2626` explicando o motivo real (sem diagnóstico falso), com botão `"Enviar Nova Foto"` ou `"Tentar Novamente"`.
- **Estado Vazio (`0` armações elegíveis):** card neutro informando que nenhuma armação do estoque atual atende às restrições ópticas selecionadas, com botão `"Ajustar Preferências"` ou contato com atendente.
- **Estado Modo Demo:** banner fixo amarelo/âmbar `"Resultado de exemplo (Modo Demo)"` quando ativado manualmente no cabeçalho.
