// =========================================================================
    // 1. CATÁLOGO EM MEMÓRIA (24 ARMAÇÕES REAIS VARIADAS - OP-101 A OP-124)
    // =========================================================================
    let CATALOGO_OTICA = [];

    // 2. ESTADO PURAMENTE EM MEMÓRIA (SEM SESSIONSTORAGE / LOCALSTORAGE)
    // =========================================================================
    const appState = {
      lgpdAccepted: false,
      currentStep: 1,
      demoMode: false,
      imageBase64: null,
      imageMimeType: null,
      sideImageBase64: null,
      cameraStream: null,
      catalogFilter: "todos",
      quiz: {
        estilo: null,
        uso: null,
        faixa_grau: null,
        tipo_lente: null,
        material_preferido: null
      },
      lastAnalysisResult: null,
      traceId: null
    };

    // =========================================================================
    // 3. GERADOR DE ILUSTRAÇÃO VETORIAL SVG PARA OS 8 FORMATOS E 4 MATERIAIS
    // =========================================================================
    function renderArmacaoSVG(item, widthClass = "w-full h-24") {
      const strokeColor = item.cor_hex || "#0F172A";
      const isThick = item.material === "acetato" || item.material === "misto";
      const strokeWidth = isThick ? 4.3 : item.material === "titanio" ? 1.9 : 2.5;
      const isSolar = item.categoria === "solar";
      const lensFill = isSolar ? "rgba(15, 23, 42, 0.78)" : "rgba(13, 148, 136, 0.06)";
      const sheenColor = isSolar ? "rgba(255, 255, 255, 0.25)" : "rgba(255, 255, 255, 0.75)";

      let leftLens = "";
      let rightLens = "";
      let bridge = `<path d="M 98 34 Q 110 29 122 34" fill="none" stroke="${strokeColor}" stroke-width="${strokeWidth}" stroke-linecap="round"/>`;
      let extraBrow = "";

      switch (item.formato_armacao) {
        case "redonda":
          leftLens = `<circle cx="68" cy="38" r="26" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}"/>`;
          rightLens = `<circle cx="152" cy="38" r="26" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}"/>`;
          bridge = `<path d="M 94 35 Q 110 29 126 35" fill="none" stroke="${strokeColor}" stroke-width="${strokeWidth}" stroke-linecap="round"/>`;
          break;
        case "quadrada":
          leftLens = `<rect x="38" y="16" width="58" height="44" rx="10" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}"/>`;
          rightLens = `<rect x="124" y="16" width="58" height="44" rx="10" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}"/>`;
          bridge = `<path d="M 96 31 Q 110 27 124 31" fill="none" stroke="${strokeColor}" stroke-width="${strokeWidth}" stroke-linecap="round"/>`;
          break;
        case "retangular":
          leftLens = `<rect x="35" y="21" width="62" height="34" rx="7" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}"/>`;
          rightLens = `<rect x="123" y="21" width="62" height="34" rx="7" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}"/>`;
          bridge = `<path d="M 97 32 L 123 32" fill="none" stroke="${strokeColor}" stroke-width="${strokeWidth}" stroke-linecap="round"/>`;
          break;
        case "aviador":
          leftLens = `<path d="M 38 18 L 94 18 C 98 38, 86 62, 63 62 C 42 62, 34 40, 38 18 Z" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}"/>`;
          rightLens = `<path d="M 126 18 L 182 18 C 186 40, 178 62, 157 62 C 134 62, 122 38, 126 18 Z" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}"/>`;
          extraBrow = `<line x1="92" y1="18" x2="128" y2="18" stroke="${strokeColor}" stroke-width="${strokeWidth}"/>`;
          bridge = `<path d="M 95 28 Q 110 24 125 28" fill="none" stroke="${strokeColor}" stroke-width="${strokeWidth * 0.85}"/>`;
          break;
        case "gatinho":
          leftLens = `<path d="M 32 14 C 54 18, 82 18, 96 26 C 98 46, 84 58, 64 58 C 44 58, 34 38, 32 14 Z" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}"/>`;
          rightLens = `<path d="M 188 14 C 166 18, 138 18, 124 26 C 122 46, 136 58, 156 58 C 176 58, 186 38, 188 14 Z" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}"/>`;
          bridge = `<path d="M 96 29 Q 110 24 124 29" fill="none" stroke="${strokeColor}" stroke-width="${strokeWidth}"/>`;
          break;
        case "geometrica":
          leftLens = `<polygon points="46,16 86,16 98,35 84,58 48,58 34,35" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}" stroke-linejoin="round"/>`;
          rightLens = `<polygon points="134,16 174,16 186,35 172,58 136,58 122,35" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}" stroke-linejoin="round"/>`;
          bridge = `<path d="M 96 31 L 124 31" fill="none" stroke="${strokeColor}" stroke-width="${strokeWidth}" stroke-linecap="round"/>`;
          break;
        case "wayfarer":
          leftLens = `<path d="M 34 17 L 96 20 L 90 56 C 88 59, 44 59, 41 55 Z" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}" stroke-linejoin="round"/>`;
          rightLens = `<path d="M 186 17 L 124 20 L 130 56 C 132 59, 176 59, 179 55 Z" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}" stroke-linejoin="round"/>`;
          bridge = `<path d="M 95 25 Q 110 22 125 25" fill="none" stroke="${strokeColor}" stroke-width="${strokeWidth + 0.8}" stroke-linecap="round"/>`;
          break;
        case "oval":
        default:
          leftLens = `<ellipse cx="67" cy="38" rx="30" ry="21" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}"/>`;
          rightLens = `<ellipse cx="153" cy="38" rx="30" ry="21" fill="${lensFill}" stroke="${strokeColor}" stroke-width="${strokeWidth}"/>`;
          bridge = `<path d="M 97 35 Q 110 30 123 35" fill="none" stroke="${strokeColor}" stroke-width="${strokeWidth}"/>`;
          break;
      }

      const lowerRimAccent = item.material === "misto"
        ? `<path d="M 42 57 L 90 57 M 130 57 L 178 57" stroke="#CA8A04" stroke-width="1.6" stroke-linecap="round"/>`
        : "";

      return `
        <svg viewBox="0 0 220 76" class="${widthClass}" aria-label="Ilustração da armação ${item.nome}">
          <path d="M 34 25 L 14 21" stroke="${strokeColor}" stroke-width="${strokeWidth * 0.85}" stroke-linecap="round"/>
          <path d="M 186 25 L 206 21" stroke="${strokeColor}" stroke-width="${strokeWidth * 0.85}" stroke-linecap="round"/>
          ${extraBrow}
          ${bridge}
          ${leftLens}
          ${rightLens}
          ${lowerRimAccent}
          <path d="M 52 24 L 62 46" stroke="${sheenColor}" stroke-width="2.5" stroke-linecap="round"/>
          <path d="M 138 24 L 148 46" stroke="${sheenColor}" stroke-width="2.5" stroke-linecap="round"/>
        </svg>
      `;
    }

    function renderProductPhoto(item) {
      const svgFallback = renderArmacaoSVG(item, "frame-fallback");
      const fallbackMarkup = `<div class="product-svg-fallback"${item.imagem ? " hidden" : ""}>${svgFallback}</div>`;
      const caption = '<span class="photo-caption" aria-hidden="true">Imagem ilustrativa</span>';
      if (!item.imagem) {
        return `<div class="product-media">${fallbackMarkup}${caption}</div>`;
      }

      return `
        <div class="product-media">
          <img src="${item.imagem}" alt="Imagem ilustrativa de armação ${item.formato_armacao}" loading="lazy" decoding="async" onerror="this.hidden = true; this.nextElementSibling.hidden = false">
          ${fallbackMarkup}
          ${caption}
        </div>
      `;
    }

    // =========================================================================
    // 4. FLUXO LGPD E TRANSIÇÃO DE ETAPAS (100% EM MEMÓRIA E NÃO BLOQUEANTE)
    // =========================================================================
    function onLgpdCheckboxChange() {
      const checkbox = document.getElementById("lgpd-check");
      const btnStart = document.getElementById("btn-start");
      const lgpdCard = document.getElementById("lgpdCard");

      appState.lgpdAccepted = Boolean(checkbox && checkbox.checked);
      btnStart.disabled = !appState.lgpdAccepted && !appState.demoMode;

      if (appState.lgpdAccepted) {
        btnStart.className = "tactile-btn w-full py-3.5 px-5 rounded-xl font-heading font-semibold text-sm text-white bg-[#0F172A] hover:bg-[#1E293B] opacity-100 cursor-pointer shadow-sm flex items-center justify-center gap-2";
        lgpdCard.classList.add("border-[#0D9488]", "bg-[#0D9488]/5");
        lgpdCard.classList.remove("border-[#E2E8F0]", "bg-[#F8F9FA]");
      } else {
        btnStart.className = "tactile-btn w-full py-3.5 px-5 rounded-xl font-heading font-semibold text-sm text-white bg-[#0F172A]/40 opacity-60 cursor-not-allowed shadow-sm flex items-center justify-center gap-2";
        lgpdCard.classList.remove("border-[#0D9488]", "bg-[#0D9488]/5");
        lgpdCard.classList.add("border-[#E2E8F0]", "bg-[#F8F9FA]");
      }
      updateStartButtonLabel();
    }

    function updateStartButtonLabel() {
      const button = document.getElementById("btn-start");
      button.disabled = !appState.lgpdAccepted && !appState.demoMode;
      button.querySelector("span").textContent = appState.demoMode ? "Iniciar exemplo" : "Começar Análise";
      if (appState.demoMode || appState.lgpdAccepted) {
        button.className = "tactile-btn w-full py-3.5 px-5 rounded-xl font-heading font-semibold text-sm text-white bg-[#0F172A] hover:bg-[#1E293B] opacity-100 cursor-pointer shadow-sm flex items-center justify-center gap-2";
      } else {
        button.className = "tactile-btn w-full py-3.5 px-5 rounded-xl font-heading font-semibold text-sm text-white bg-[#0F172A]/40 opacity-60 cursor-not-allowed shadow-sm flex items-center justify-center gap-2";
      }
    }

    function toggleDemoMode() {
      if (appState.currentStep !== 1) return;
      appState.demoMode = !appState.demoMode;
      const button = document.getElementById("demoModeToggle");
      button.setAttribute("aria-pressed", String(appState.demoMode));
      button.textContent = appState.demoMode ? "Modo Demo: ativado" : "Modo Demo: desativado";
      document.getElementById("demoModeBanner").classList.toggle("hidden", !appState.demoMode);
      if (appState.demoMode) {
        resetPhoto();
        stopCameraStreamOnly();
      }
      updateStartButtonLabel();
    }

    function handleStartAnalysisClick() {
      if (appState.demoMode) {
        goToStep(3);
        return;
      }
      if (!appState.lgpdAccepted) return;
      goToStep(2);
    }

    function goToStep(step) {
      hideBanner();

      // Garante que nunca volte para Etapa 1 se LGPD já foi aceito
      if (step > 1 && !appState.lgpdAccepted && !appState.demoMode) {
        step = 1;
      }

      if (step !== 2) {
        stopCameraStreamOnly();
      }

      appState.currentStep = step;
      document.getElementById("demoModeToggle").disabled = step !== 1;

      // 1. Alterna visibilidade das seções imediatamente
      for (let i = 1; i <= 4; i++) {
        const sectionEl = document.getElementById(`step-${i}`);
        if (sectionEl) {
          sectionEl.classList.toggle("hidden", i !== step);
        }
      }

      // 2. Atualiza barra de progresso imediatamente
      const labels = {
        1: "Etapa 1 de 4: Privacidade e Início",
        2: "Etapa 2 de 4: Captura Guiada",
        3: "Etapa 3 de 4: Preferências e Lente",
        4: "Etapa 4 de 4: Resultado Consultivo"
      };
      document.getElementById("stepLabel").textContent = labels[step] || "";
      document.getElementById("stepPercent").textContent = `${step * 25}%`;
      document.getElementById("progressBar").style.width = `${step * 25}%`;
      document.getElementById("progressBarTrack").setAttribute("aria-valuenow", String(step));
      document.getElementById("quickGuidePanel").classList.toggle("hidden", step === 4);
      document.getElementById("diagnosticContextPanel").classList.toggle("hidden", step !== 4);
      document.querySelectorAll(".context-guide-step").forEach(item => {
        item.classList.toggle("is-active", Number(item.dataset.contextStep) === step);
      });
      if (step === 4) {
        document.getElementById("asideDiagFormat").textContent = "Em análise";
        document.getElementById("asideDiagSummary").textContent = "A análise consultiva está em andamento.";
      }
      window.scrollTo({ top: 0, behavior: "smooth" });

      // 3. Somente depois da troca visual, tenta iniciar a câmera de forma não bloqueante na Etapa 2
      if (step === 2 && !appState.imageBase64 && !appState.demoMode) startCamera();
    }

    function showBanner(type, title, text) {
      const banner = document.getElementById("globalBanner");
      const titleEl = document.getElementById("globalBannerTitle");
      const textEl = document.getElementById("globalBannerText");
      const iconEl = document.getElementById("globalBannerIcon");

      banner.className = "mb-4 p-3.5 rounded-2xl border text-sm flex items-start gap-3";
      if (type === "error") {
        banner.classList.add("bg-[#DC2626]/10", "border-[#DC2626]/30", "text-[#991B1B]");
        iconEl.innerHTML = `<svg class="w-5 h-5 text-[#DC2626]" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>`;
      } else {
        banner.classList.add("bg-[#0D9488]/10", "border-[#0D9488]/30", "text-[#0F172A]");
        iconEl.innerHTML = `<svg class="w-5 h-5 text-[#0D9488]" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="12" cy="12" r="10"></circle><path d="m9 12 2 2 4-4"></path></svg>`;
      }

      titleEl.textContent = title;
      textEl.textContent = text;
      banner.classList.remove("hidden");
    }

    function hideBanner() {
      document.getElementById("globalBanner").classList.add("hidden");
    }

    // =========================================================================
    // 5. CAPTURA DE CÂMERA FRONTAL E UPLOAD DE IMAGEM
    // =========================================================================
    let cameraNoticeTimer = null;

    function showCameraNotice(message) {
      const toast = document.getElementById("cameraNoticeToast");
      if (!toast) return;
      toast.textContent = message;
      toast.classList.remove("hidden");
      if (cameraNoticeTimer) {
        clearTimeout(cameraNoticeTimer);
      }
      cameraNoticeTimer = setTimeout(() => {
        toast.classList.add("hidden");
      }, 3600);
    }

    function stopCameraStreamOnly() {
      if (appState.cameraStream) {
        appState.cameraStream.getTracks().forEach(track => {
          try {
            track.stop();
          } catch (e) {
            // Ignora falha ao encerrar track já parada
          }
        });
        appState.cameraStream = null;
      }
      const video = document.getElementById("cameraVideo");
      if (video) {
        video.srcObject = null;
        video.classList.add("hidden");
      }
      const overlay = document.getElementById("ovalGuideOverlay");
      if (overlay) {
        overlay.classList.add("hidden");
      }
      const hud = document.getElementById("cameraViewfinderHud");
      if (hud) {
        hud.classList.add("hidden");
      }
    }

    function stopCameraAndShowInitial() {
      stopCameraStreamOnly();
      document.getElementById("capturePlaceholder").classList.remove("hidden");
      document.getElementById("captureControlsCamera").classList.add("hidden");
      document.getElementById("captureControlsPreview").classList.add("hidden");
      document.getElementById("captureControlsInitial").classList.remove("hidden");
    }

    async function startCamera() {
      stopCameraStreamOnly();

      try {
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
          stopCameraAndShowInitial();
          showCameraNotice("Câmera indisponível neste navegador. Use 'Enviar Foto da Galeria' abaixo.");
          return false;
        }

        const stream = await navigator.mediaDevices.getUserMedia({
          video: {
            facingMode: { ideal: "user" },
            width: { ideal: 960 },
            height: { ideal: 720 }
          },
          audio: false
        });

        appState.cameraStream = stream;

        const video = document.getElementById("cameraVideo");
        video.srcObject = stream;
        await video.play().catch(() => {});

        document.getElementById("capturePlaceholder").classList.add("hidden");
        document.getElementById("photoPreview").classList.add("hidden");
        video.classList.remove("hidden");
        document.getElementById("cameraViewfinderHud").classList.remove("hidden");
        document.getElementById("ovalGuideOverlay").classList.remove("hidden");

        document.getElementById("captureControlsInitial").classList.add("hidden");
        document.getElementById("captureControlsPreview").classList.add("hidden");
        document.getElementById("captureControlsCamera").classList.remove("hidden");
        return true;
      } catch {
        stopCameraAndShowInitial();
        showCameraNotice("Permissão de câmera negada ou indisponível. Envie uma foto da galeria abaixo.");
        return false;
      }
    }

    function takeSnapshot() {
      const video = document.getElementById("cameraVideo");
      const canvas = document.getElementById("captureCanvas");
      if (!video.videoWidth || !video.videoHeight) return;

      const maxDim = 800;
      let width = video.videoWidth;
      let height = video.videoHeight;
      if (width > maxDim || height > maxDim) {
        if (width > height) {
          height = Math.round((height * maxDim) / width);
          width = maxDim;
        } else {
          width = Math.round((width * maxDim) / height);
          height = maxDim;
        }
      }

      canvas.width = width;
      canvas.height = height;
      const ctx = canvas.getContext("2d");
      ctx.save();

      ctx.drawImage(video, 0, 0, width, height);
      ctx.restore();

      const dataUrl = canvas.toDataURL("image/jpeg", 0.85);
      stopCameraStreamOnly();
      setCapturedPhoto(dataUrl, "image/jpeg");
    }

    function handleFileUpload(event) {
      hideBanner();
      const file = event.target.files?.[0];
      if (!file) return;

      if (!file.type.startsWith("image/")) {
        showBanner("error", "Arquivo inválido", "Por favor, envie uma imagem nos formatos JPG, PNG ou WEBP.");
        return;
      }

      const reader = new FileReader();
      reader.onload = function(e) {
        const img = new Image();
        img.onload = function() {
          const canvas = document.getElementById("captureCanvas");
          const maxDim = 800;
          let width = img.width;
          let height = img.height;
          if (width > maxDim || height > maxDim) {
            if (width > height) {
              height = Math.round((height * maxDim) / width);
              width = maxDim;
            } else {
              width = Math.round((width * maxDim) / height);
              height = maxDim;
            }
          }
          canvas.width = width;
          canvas.height = height;
          const ctx = canvas.getContext("2d");
          ctx.drawImage(img, 0, 0, width, height);

          const compressedDataUrl = canvas.toDataURL("image/jpeg", 0.85);
          stopCameraStreamOnly();
          setCapturedPhoto(compressedDataUrl, "image/jpeg");
        };
        img.src = e.target.result;
      };
      reader.readAsDataURL(file);
    }

    function handleSidePhotoUpload(event) {
      const file = event.target.files?.[0];
      if (!file || !file.type.startsWith("image/")) return;

      const reader = new FileReader();
      reader.onload = function(e) {
        const base64Clean = String(e.target.result).split(",")[1];
        appState.sideImageBase64 = base64Clean;
        document.getElementById("sidePhotoStatusText").textContent = `Perfil lateral anexado (${file.name})`;
        document.getElementById("btnAddSidePhoto").classList.add("hidden");
        document.getElementById("btnRemoveSidePhoto").classList.remove("hidden");
      };
      reader.readAsDataURL(file);
    }

    function removeSidePhoto() {
      appState.sideImageBase64 = null;
      const sideInput = document.getElementById("sideFileInput");
      if (sideInput) sideInput.value = "";
      document.getElementById("sidePhotoStatusText").textContent = "Recomendado para avaliar espessura em grau alto.";
      document.getElementById("btnAddSidePhoto").classList.remove("hidden");
      document.getElementById("btnRemoveSidePhoto").classList.add("hidden");
    }

    function setCapturedPhoto(dataUrl, mimeType) {
      const base64Clean = dataUrl.split(",")[1];
      appState.imageBase64 = base64Clean;
      appState.imageMimeType = mimeType;

      const preview = document.getElementById("photoPreview");
      preview.src = dataUrl;
      preview.classList.remove("hidden");

      document.getElementById("capturePlaceholder").classList.add("hidden");
      document.getElementById("captureControlsInitial").classList.add("hidden");
      document.getElementById("captureControlsCamera").classList.add("hidden");
      document.getElementById("captureControlsPreview").classList.remove("hidden");
    }

    function resetPhoto() {
      appState.imageBase64 = null;
      appState.imageMimeType = null;
      removeSidePhoto();
      const preview = document.getElementById("photoPreview");
      preview.src = "";
      preview.classList.add("hidden");
      document.getElementById("fileInput").value = "";

      document.getElementById("capturePlaceholder").classList.remove("hidden");
      document.getElementById("captureControlsPreview").classList.add("hidden");
      document.getElementById("captureControlsCamera").classList.add("hidden");
      document.getElementById("captureControlsInitial").classList.remove("hidden");
    }

    function retakeWithCamera() {
      resetPhoto();
      startCamera();
    }

    // =========================================================================
    // 6. QUIZ OPTICO E INTEGRACAO COM A API FASTAPI
    function updateQuizDependencies() {
      const usesPrescription = appState.quiz.uso === "grau";
      document.getElementById("gradeRangeQuestion").classList.toggle("hidden", !usesPrescription);
      document.getElementById("lensTypeQuestion").classList.toggle("hidden", !usesPrescription);
      if (!usesPrescription) {
        appState.quiz.faixa_grau = "nao_se_aplica";
        appState.quiz.tipo_lente = "solar_sem_grau";
        ["faixa_grau", "tipo_lente"].forEach(group => {
          document.querySelectorAll(`[data-quiz-group="${group}"] .quiz-chip`).forEach(button => {
            button.classList.remove("border-[#0D9488]", "bg-[#0D9488]/10", "ring-1", "ring-[#0D9488]");
            button.classList.add("border-[#E2E8F0]", "bg-[#F8F9FA]");
            button.setAttribute("aria-pressed", "false");
          });
        });
      } else if (appState.quiz.faixa_grau === "nao_se_aplica") {
        appState.quiz.faixa_grau = null;
        appState.quiz.tipo_lente = null;
      }
      updateQuizSubmitState();
    }

    function updateQuizSubmitState() {
      const usesPrescription = appState.quiz.uso === "grau";
      const complete = Boolean(
        appState.quiz.estilo && appState.quiz.uso && appState.quiz.material_preferido &&
        (!usesPrescription || (appState.quiz.faixa_grau && appState.quiz.tipo_lente))
      );
      document.getElementById("btnRunAnalysis").disabled = !complete;
    }

    function selectChip(group, value, buttonEl) {
      appState.quiz[group] = value;
      const container = document.querySelector(`[data-quiz-group="${group}"]`);
      container.querySelectorAll(".quiz-chip").forEach(button => {
        button.classList.remove("border-[#0D9488]", "bg-[#0D9488]/10", "ring-1", "ring-[#0D9488]");
        button.classList.add("border-[#E2E8F0]", "bg-[#F8F9FA]");
        button.setAttribute("aria-pressed", "false");
      });
      buttonEl.classList.remove("border-[#E2E8F0]", "bg-[#F8F9FA]");
      buttonEl.classList.add("border-[#0D9488]", "bg-[#0D9488]/10", "ring-1", "ring-[#0D9488]");
      buttonEl.setAttribute("aria-pressed", "true");
      if (group === "uso") updateQuizDependencies();
      else updateQuizSubmitState();
    }

    async function loadCatalog() {
      const button = document.getElementById("btnOpenCatalog");
      try {
        const response = await fetch("/api/v1/catalogo");
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const catalog = await response.json();
        if (!Array.isArray(catalog)) throw new Error("Resposta de catalogo invalida");
        CATALOGO_OTICA = catalog;
        button.querySelector("span").textContent = `Catálogo (${catalog.length})`;
        button.classList.remove("hidden");
      } catch (error) {
        button.classList.add("hidden");
        showBanner("error", "Backend indisponível", "Não foi possível carregar o catálogo. Acesse esta página pelo servidor FastAPI e tente novamente.");
        console.error("Falha ao carregar catálogo da API:", error);
      }
    }

    async function runAnalysis() {
      const isDemo = appState.demoMode;
      if (!isDemo && !appState.imageBase64) {
        goToStep(2);
        showBanner("error", "Foto necess\u00e1ria", "Capture ou envie uma foto frontal antes de continuar.");
        return;
      }

      goToStep(4);
      document.getElementById("loadingTitle").textContent = isDemo
        ? "Preparando resultado de exemplo..."
        : "Analisando proporções faciais...";
      document.getElementById("loadingDescription").textContent = isDemo
        ? "Este resultado ilustrativo usa um perfil fixo e não analisa uma foto."
        : "Extraindo formato do rosto, ponte nasal e cruzando com as 24 armações do estoque da Vértice Óptica.";
      document.getElementById("loadingState").classList.remove("hidden");
      document.getElementById("invalidFaceState").classList.add("hidden");
      document.getElementById("errorState").classList.add("hidden");
      document.getElementById("resultsContainer").classList.add("hidden");
      appState.traceId = null;
      const startedAt = performance.now();
      const requestBody = isDemo
        ? { quiz: appState.quiz }
        : {
            lgpd_aceito: appState.lgpdAccepted,
            imagem_base64: appState.imageBase64,
            imagem_mime_type: appState.imageMimeType || "image/jpeg",
            imagem_lateral_base64: appState.sideImageBase64,
            quiz: appState.quiz
          };

      try {
        const response = await fetch(
          isDemo ? "/api/v1/demo" : "/api/v1/recomendar",
          {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(requestBody)
          }
        );
        const data = await response.json();
        if (!response.ok) {
          if (data.error_code === "INVALID_FACE") {
            document.getElementById("loadingState").classList.add("hidden");
            document.getElementById("invalidFaceReason").textContent = sanitizeText(data.detail);
            document.getElementById("invalidFaceState").classList.remove("hidden");
            document.getElementById("asideDiagFormat").textContent = "Análise inconclusiva";
            document.getElementById("asideDiagSummary").textContent = sanitizeText(data.detail);
            return;
          }
          throw new Error(data.detail || `Falha na consulta (HTTP ${response.status})`);
        }

        appState.traceId = isDemo ? null : data.trace_id;
        appState.lastAnalysisResult = data;
        renderResults(data, Math.round(performance.now() - startedAt));
      } catch (error) {
        document.getElementById("loadingState").classList.add("hidden");
        document.getElementById("errorMessage").textContent =
          error.message || "O backend n\u00e3o respondeu. Tente novamente.";
        document.getElementById("asideDiagFormat").textContent = "Resultado indisponível";
        document.getElementById("asideDiagSummary").textContent =
          error.message || "O backend não respondeu. Tente novamente.";
        document.getElementById("errorRetryButton").textContent = isDemo
          ? "Tentar novamente"
          : "Voltar para a captura";
        document.getElementById("errorState").classList.remove("hidden");
      } finally {
        appState.imageBase64 = null;
        appState.imageMimeType = null;
        appState.sideImageBase64 = null;
        const preview = document.getElementById("photoPreview");
        if (preview) preview.src = "";
        document.getElementById("fileInput").value = "";
        document.getElementById("sideFileInput").value = "";
        stopCameraStreamOnly();
      }
    }

    function retryAfterError() {
      document.getElementById("errorState").classList.add("hidden");
      if (appState.demoMode) {
        runAnalysis();
        return;
      }
      resetPhoto();
      goToStep(2);
    }

    function sanitizeText(value) {
      if (!value) return "";
      return String(value).replace(/\u2014/g, "-").replace(/\u2013/g, "-");
    }

    // 9. RENDERIZAÇÃO DOS RESULTADOS E AÇÕES DO CLIENTE
    // =========================================================================
    function renderResults(result, totalLatencyMs) {
      document.getElementById("loadingState").classList.add("hidden");
      document.getElementById("resultsContainer").classList.remove("hidden");
      document.getElementById("demoResultLabel").classList.toggle("hidden", !appState.demoMode);
      document.getElementById("feedbackCard").classList.toggle("hidden", appState.demoMode);
      document.getElementById("privacyResultText").textContent = appState.demoMode
        ? "Modo Demo: nenhuma imagem foi enviada ou analisada."
        : "Privacidade LGPD: sua imagem já foi descartada da memória.";
      document.getElementById("emptyState").classList.toggle("hidden", result.recomendacoes.length > 0);
      document.getElementById("recommendationsSection").classList.toggle("hidden", result.recomendacoes.length === 0);

      document.getElementById("resultLatencyBadge").textContent = `${(totalLatencyMs / 1000).toFixed(1)}s`;
      document.getElementById("diagFormato").textContent = sanitizeText(result.perfil_facial.formato_rosto);
      document.getElementById("diagResumo").textContent = sanitizeText(result.perfil_facial.resumo_consultoria);
      document.getElementById("diagLargura").textContent = sanitizeText(result.perfil_facial.largura_aparente);
      document.getElementById("diagPonte").textContent = sanitizeText(result.perfil_facial.altura_ponte_nasal);
      document.getElementById("asideDiagFormat").textContent = sanitizeText(result.perfil_facial.formato_rosto);
      document.getElementById("asideDiagSummary").textContent = sanitizeText(result.perfil_facial.resumo_consultoria);
      document.getElementById("asidePrivacySeal").lastElementChild.textContent = appState.demoMode
        ? "Selo LGPD: nenhuma imagem foi enviada."
        : "Selo LGPD: imagem descartada após a análise.";

      document.getElementById("btnVoteUp").classList.remove("bg-[#16A34A]", "text-white", "border-[#16A34A]");
      document.getElementById("btnVoteDown").classList.remove("bg-[#DC2626]", "text-white", "border-[#DC2626]");
      document.getElementById("feedbackStatusText").textContent = "Seu voto ajuda a avaliar as sugestões.";

      const listContainer = document.getElementById("recommendationsList");
      listContainer.innerHTML = "";

      result.recomendacoes.forEach((rec, index) => {
        const item = rec;
        const catalogItem = CATALOGO_OTICA.find(catalogFrame => catalogFrame.sku === item.sku);
        const photoItem = { ...item, imagem: catalogItem?.imagem };

        const formattedPrice = item.preco.toLocaleString("pt-BR", {
          style: "currency",
          currency: "BRL"
        });

        const card = document.createElement("article");
        card.className = "product-card bg-[#FFFFFF] border border-[#E2E8F0] rounded-2xl p-4 shadow-sm space-y-3.5 transition hover:border-[#0D9488]/50";
        card.innerHTML = `
          <div class="flex items-center justify-between gap-2">
            <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-bold bg-[#0D9488]/10 text-[#0D9488]">
              <span>${rec.match_percentual}% Match</span>
            </span>
            <span class="text-[11px] font-medium text-[#64748B]">Opção #${index + 1} - SKU ${item.sku}</span>
          </div>

          ${renderProductPhoto(photoItem)}
          <span class="block text-[11px] text-[#64748B]">${item.cor_armacao} - ${capitalize(item.material)}</span>

          <div class="flex items-start justify-between gap-3">
            <div>
              <span class="text-[11px] font-semibold uppercase tracking-wide text-[#64748B]">${item.marca}</span>
              <h4 class="font-heading font-bold text-base text-[#0F172A]">${item.nome}</h4>
            </div>
            <div class="text-right shrink-0">
              <span class="font-heading font-bold text-base text-[#0F172A] block">${formattedPrice}</span>
              <span class="text-[10px] text-[#16A34A] font-medium">${item.estoque} un. em estoque</span>
            </div>
          </div>

          <div class="flex flex-wrap gap-1.5">
            <span class="px-2 py-0.5 rounded-md bg-[#F8F9FA] border border-[#E2E8F0] text-[11px] text-[#1E293B]">Formato: ${capitalize(item.formato_armacao)}</span>
            <span class="px-2 py-0.5 rounded-md bg-[#F8F9FA] border border-[#E2E8F0] text-[11px] text-[#1E293B]">Aro: ${item.altura_aro_mm}mm</span>
            <span class="px-2 py-0.5 rounded-md bg-[#F8F9FA] border border-[#E2E8F0] text-[11px] text-[#1E293B]">${item.suporta_grau_alto ? "Suporta grau alto" : "Grau leve/médio"}</span>
          </div>

          <div class="p-3 rounded-xl bg-[#0D9488]/5 border border-[#0D9488]/20">
            <p class="text-[11px] font-semibold text-[#0D9488] mb-0.5">Por que combina com você:</p>
            <p class="text-xs text-[#1E293B] leading-relaxed">${sanitizeText(rec.justificativa)}</p>
          </div>

          <button type="button" onclick="openWhatsappPreview('${item.sku}', ${rec.match_percentual})" class="tactile-btn w-full py-3 px-4 rounded-xl font-heading font-semibold text-xs text-white bg-[#0F172A] hover:bg-[#1E293B] flex items-center justify-center gap-2 shadow-sm">
            <svg class="w-4 h-4 text-[#16A34A]" viewBox="0 0 24 24" fill="currentColor">
              <path d="M12.031 6.172c-3.181 0-5.767 2.586-5.768 5.766-.001 1.298.38 2.27 1.019 3.287l-.582 2.128 2.182-.573c.978.58 1.911.928 3.145.929 3.178 0 5.767-2.587 5.768-5.766.001-3.187-2.575-5.77-5.764-5.771zm3.392 8.244c-.144.405-.837.774-1.17.824-.299.045-.677.063-1.092-.069-.252-.08-.575-.187-.988-.365-1.739-.751-2.874-2.502-2.961-2.617-.087-.116-.708-.94-.708-1.793s.448-1.273.607-1.446c.159-.173.346-.217.462-.217l.332.006c.106.005.249-.04.39.298.144.347.491 1.2.534 1.287.043.087.072.188.014.304-.058.116-.087.188-.173.289l-.26.304c-.087.086-.177.18-.076.354.101.174.449.741.964 1.201.662.591 1.221.774 1.394.86s.274.072.376-.043c.101-.116.433-.506.549-.68.116-.173.231-.145.39-.087s1.011.477 1.184.564.289.13.332.202c.045.072.045.419-.1.824z"/>
            </svg>
            <span>Reservar no WhatsApp</span>
          </button>
        `;
        listContainer.appendChild(card);
      });
    }

    function capitalize(text) {
      if (!text) return "";
      return text.charAt(0).toUpperCase() + text.slice(1);
    }

    // =========================================================================
    // 10. PRÉ-VISUALIZAÇÃO DA MENSAGEM NO WHATSAPP
    // =========================================================================
    function openWhatsappPreview(sku, matchPercent) {
      const item = CATALOGO_OTICA.find(c => c.sku === sku);
      if (!item) return;

      const formattedPrice = item.preco.toLocaleString("pt-BR", {
        style: "currency",
        currency: "BRL"
      });

      const formatoRosto = appState.lastAnalysisResult?.perfil_facial?.formato_rosto || "Analisado";
      const hasAnalysis = Boolean(appState.lastAnalysisResult);
      const message = [
        `Olá, equipe Vértice Óptica!`,
        hasAnalysis
          ? "Fiz minha consultoria no Visagismo IA e gostaria de reservar esta armação:"
          : "Encontrei este modelo no catálogo e gostaria de reservá-lo:",
        `- Modelo: ${item.nome} (${item.marca})`,
        `- Código SKU: ${item.sku}`,
        `- Valor: ${formattedPrice}`,
        ...(Number.isFinite(matchPercent)
          ? [`- Compatibilidade: ${matchPercent}% Match (Perfil: Rosto ${formatoRosto}, uso ${appState.quiz.uso})`]
          : []),
        `Ela está disponível para eu experimentar na loja?`
      ].join("\n");

      document.getElementById("whatsappMessageBox").value = message;
      document.getElementById("copySuccessHint").classList.add("hidden");

      const encodedMsg = encodeURIComponent(message);
      document.getElementById("whatsappDirectLink").href = `https://wa.me/5511999999999?text=${encodedMsg}`;

      openModal("modalWhatsapp");
    }

    function copyWhatsappMessage() {
      const textarea = document.getElementById("whatsappMessageBox");
      textarea.select();
      textarea.setSelectionRange(0, 99999);
      try {
        document.execCommand("copy");
        document.getElementById("copySuccessHint").classList.remove("hidden");
      } catch (e) {
        showBanner("error", "Não foi possível copiar", "Selecione o texto manualmente e copie.");
      }
    }

    // =========================================================================
    // 11. FEEDBACK DA API E REINICIALIZAÇÃO
    // =========================================================================
    async function submitFeedback(score) {
      if (!appState.traceId) {
        showBanner("error", "Feedback indisponível", "Não há um trace real associado a este resultado.");
        return;
      }
      const btnUp = document.getElementById("btnVoteUp");
      const btnDown = document.getElementById("btnVoteDown");
      try {
        const response = await fetch("/api/v1/feedback", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ trace_id: appState.traceId, score })
        });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const result = await response.json();
        btnUp.classList.toggle("bg-[#16A34A]", score === 1);
        btnUp.classList.toggle("text-white", score === 1);
        btnDown.classList.toggle("bg-[#DC2626]", score === 0);
        btnDown.classList.toggle("text-white", score === 0);
        document.getElementById("feedbackStatusText").textContent = result.langfuse_enabled
          ? "Obrigado pelo feedback."
          : "Feedback não enviado: Langfuse está desativado.";
      } catch (error) {
        showBanner("error", "Feedback não registrado", "Não foi possível enviar sua avaliação. Tente novamente.");
        console.error("Falha ao registrar feedback:", error);
      }
    }

    function retryWithNewPhoto() {
      resetPhoto();
      goToStep(2);
    }

    function restartAll() {
      resetPhoto();
      appState.quiz = {
        estilo: null,
        uso: null,
        faixa_grau: null,
        tipo_lente: null,
        material_preferido: null
      };
      appState.lastAnalysisResult = null;
      appState.traceId = null;

      document.querySelectorAll(".quiz-chip").forEach(btn => {
        btn.classList.remove("border-[#0D9488]", "bg-[#0D9488]/10", "ring-1", "ring-[#0D9488]");
        btn.classList.add("border-[#E2E8F0]", "bg-[#F8F9FA]");
        btn.setAttribute("aria-pressed", "false");
      });
      document.getElementById("btnRunAnalysis").disabled = true;
      document.getElementById("gradeRangeQuestion").classList.add("hidden");
      document.getElementById("lensTypeQuestion").classList.add("hidden");
      goToStep(appState.demoMode ? 3 : 2);
    }

    // =========================================================================
    // 12. MODAL DO CATÁLOGO
    // =========================================================================
    function openModal(modalId) {
      if (modalId === "modalCatalog") {
        renderCatalogModal();
      }
      const modal = document.getElementById(modalId);
      modal.classList.remove("hidden");
      requestAnimationFrame(() => {
        modal.classList.add("is-open");
      });
    }

    function closeModal(modalId) {
      const modal = document.getElementById(modalId);
      modal.classList.remove("is-open");
      setTimeout(() => {
        modal.classList.add("hidden");
      }, 180);
    }

    function handleBackdropClick(event, modalId) {
      if (event.target.id === modalId) {
        closeModal(modalId);
      }
    }

    function setCatalogFilter(filterKey) {
      appState.catalogFilter = filterKey;
      document.querySelectorAll(".cat-filter-btn").forEach(btn => {
        const active = btn.getAttribute("data-cat-filter") === filterKey;
        btn.className = active
          ? "tactile-btn cat-filter-btn px-3 py-1.5 rounded-lg text-xs font-semibold bg-[#0F172A] text-white shrink-0"
          : "tactile-btn cat-filter-btn px-3 py-1.5 rounded-lg text-xs font-semibold bg-[#F8F9FA] text-[#1E293B] border border-[#E2E8F0] shrink-0";
      });
      renderCatalogModal();
    }

    function renderCatalogModal() {
      const body = document.getElementById("catalogModalBody");
      const recommendationsBySku = new Map(
        (appState.lastAnalysisResult?.recomendacoes || []).map(item => [item.sku, item])
      );

      const filter = appState.catalogFilter || "todos";
      const filteredCatalog = CATALOGO_OTICA.filter(item => {
        if (filter === "todos") return true;
        if (filter === "grau") return item.categoria === "grau";
        if (filter === "solar") return item.categoria === "solar";
        if (filter === "acetato") return item.material === "acetato";
        if (filter === "metal") return item.material === "metal" || item.material === "titanio" || item.material === "misto";
        return true;
      });

      body.innerHTML = filteredCatalog.map(item => {
        const recommendation = recommendationsBySku.get(item.sku);
        const isRecommended = Boolean(recommendation);
        const formattedPrice = item.preco.toLocaleString("pt-BR", {
          style: "currency",
          currency: "BRL"
        });
        const matchArgument = recommendation ? recommendation.match_percentual : "null";

        return `
          <article class="catalog-card bg-[#FFFFFF] border ${isRecommended ? "border-[#0D9488] ring-1 ring-[#0D9488]" : "border-[#E2E8F0]"} rounded-2xl p-3.5 space-y-2.5">
            <div class="flex items-center justify-between gap-2">
              <span class="font-mono text-[11px] font-bold px-2 py-0.5 rounded bg-[#0F172A] text-white">${item.sku}</span>
              ${isRecommended
                ? `<span class="text-[10px] font-bold px-2 py-0.5 rounded-full bg-[#0D9488]/10 text-[#0D9488]">${recommendation.match_percentual}% Match</span>`
                : `<span class="text-[11px] text-[#64748B] capitalize">${item.categoria}</span>`
              }
            </div>

            ${renderProductPhoto(item)}
            <span class="block text-[10px] text-[#64748B]">${item.cor_armacao}</span>

            <div>
              <p class="text-[10px] font-semibold uppercase text-[#64748B]">${item.marca}</p>
              <h4 class="font-heading font-bold text-xs text-[#0F172A]">${item.nome}</h4>
              <p class="font-heading font-semibold text-xs text-[#0D9488] mt-0.5">${formattedPrice} - Estoque: ${item.estoque}</p>
            </div>

            <div class="flex flex-wrap gap-1 pt-1 border-t border-[#E2E8F0] text-[10px] text-[#1E293B]">
              <span class="px-1.5 py-0.5 rounded bg-[#F8F9FA] border border-[#E2E8F0]">${item.formato_armacao}</span>
              <span class="px-1.5 py-0.5 rounded bg-[#F8F9FA] border border-[#E2E8F0]">${item.material}</span>
              <span class="px-1.5 py-0.5 rounded bg-[#F8F9FA] border border-[#E2E8F0]">estilo: ${item.estilo}</span>
              <span class="px-1.5 py-0.5 rounded bg-[#F8F9FA] border border-[#E2E8F0]">aro: ${item.altura_aro_mm}mm</span>
              <span class="px-1.5 py-0.5 rounded ${item.suporta_grau_alto ? "bg-[#16A34A]/10 text-[#16A34A]" : "bg-[#DC2626]/10 text-[#DC2626]"}">
                ${item.suporta_grau_alto ? "grau alto: sim" : "grau alto: não"}
              </span>
            </div>

            <button type="button" onclick="openWhatsappPreview('${item.sku}', ${matchArgument})" class="tactile-btn w-full py-2.5 px-3 rounded-xl font-semibold text-xs text-white bg-[#0F172A] hover:bg-[#1E293B]">
              Reservar no WhatsApp
            </button>
          </article>
        `;
      }).join("");
    }

        document.querySelectorAll(".quiz-chip").forEach(button => {
          button.setAttribute("aria-pressed", "false");
        });
        loadCatalog();
