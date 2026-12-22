// ============================================================================
// PlantGuard AI v2 - Bilingual Smart Agriculture, Voice AI & Hardware App
// ============================================================================

window.currentLang = localStorage.getItem("pg_lang") || "en";
window.latestWeather = null;
window.latestSoilPayload = null;
window.latestDiseaseResult = null;
window.latestSmartGarden = null;
window.currentSoilMode = "live";
window.currentTargetCrop = "cotton";
window.currentMarketFilter = "all";
window.currentSchemeCat = "all";

// Camera state
let browserStream = null;
let browserFacingMode = "environment";

// Voice & Speech-to-Speech state
let recognition = null;
let isListeningSingle = false;
let isSpeechToSpeech = false;
let activeAudio = null;
let lastBotMessage = "";

document.addEventListener("DOMContentLoaded", () => {
  initLanguageUI();
  initDragAndDrop();
  fetchSensorStats();
  fetchSmartGarden();
  setInterval(fetchSensorStats, 25000);
  setInterval(fetchSmartGarden, 5000);

  // Top weather strip
  detectGpsWeather(true);

  // Preload soil, market, schemes in background
  loadSoilReport("live");
  loadMarketplace();
  loadSchemes();
  initChatbotWelcome();
});

// ============================================================================
// 1. MULTI-LANGUAGE (HINDI & ENGLISH)
// ============================================================================
function setLanguage(lang) {
  window.currentLang = lang === "hi" ? "hi" : "en";
  localStorage.setItem("pg_lang", window.currentLang);

  fetch("/api/set_language", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ lang: window.currentLang }),
  }).catch(() => {});

  initLanguageUI();

  // Re-render dynamic panels in new language
  if (window.latestWeather) renderWeatherStrip(window.latestWeather);
  if (window.latestSoilPayload) renderSoilAndAdvisor(window.latestSoilPayload);
  if (window.latestDiseaseResult) displayResults(window.latestDiseaseResult, true);
  loadMarketplace();
  loadSchemes();
  initChatbotWelcome(true);
}

function initLanguageUI() {
  const lang = window.currentLang;
  document.documentElement.lang = lang;

  const btnEn = document.getElementById("langBtnEn");
  const btnHi = document.getElementById("langBtnHi");
  if (btnEn && btnHi) {
    btnEn.classList.toggle("active", lang === "en");
    btnHi.classList.toggle("active", lang === "hi");
  }

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    const val = t(key, lang);
    if (val) el.innerHTML = val;
  });

  document.querySelectorAll("[data-i18n-ph]").forEach((el) => {
    const key = el.getAttribute("data-i18n-ph");
    const val = t(key, lang);
    if (val) el.placeholder = val;
  });
}

// ============================================================================
// 2. WORKSPACE NAVIGATION
// ============================================================================
function toggleMobileSidebar(open) {
  const sb = document.getElementById("appSidebar");
  const bd = document.getElementById("sidebarBackdrop");
  if (!sb || !bd) return;
  sb.classList.toggle("open", !!open);
  bd.classList.toggle("show", !!open);
}

function switchWorkspaceTab(tabName) {
  document.querySelectorAll(".ws-tab-panel").forEach((el) => (el.style.display = "none"));
  document.querySelectorAll(".sidebar-nav-item").forEach((el) => el.classList.remove("active"));

  const panel = document.getElementById("wsTab-" + tabName);
  if (panel) panel.style.display = "block";

  const wsBtn = document.getElementById("wsBtn-" + tabName);
  if (wsBtn) wsBtn.classList.add("active");

  if (tabName === "soil" && !window.latestSoilPayload) loadSoilReport("live");
  if (tabName === "advisor") {
    if (!window.latestSoilPayload) loadSoilReport("live");
  }
  if (tabName === "market") loadMarketplace();
  if (tabName === "schemes") loadSchemes();

  if (tabName !== "disease") stopBrowserCamera();
  toggleMobileSidebar(false);
}

function switchMethod(method) {
  document.querySelectorAll(".method-nav-sub").forEach((btn) => {
    btn.classList.remove("active", "btn-success");
    btn.classList.add("btn-outline-success");
  });
  document.querySelectorAll(".method-content").forEach((c) => (c.style.display = "none"));

  if (method !== "browsercam") stopBrowserCamera();

  const map = {
    upload: ["uploadMethod", "uploadContent"],
    browsercam: ["browserCamMethod", "browserCamContent"],
    webcam: ["webcamMethod", "webcamContent"],
    history: ["historyMethod", "historyContent"],
  };
  const pair = map[method];
  if (!pair) return;

  const btn = document.getElementById(pair[0]);
  const content = document.getElementById(pair[1]);
  if (btn) {
    btn.classList.add("active", "btn-success");
    btn.classList.remove("btn-outline-success");
  }
  if (content) content.style.display = "block";

  if (method === "upload") {
    const drop = document.getElementById("dropArea");
    const preview = document.getElementById("imagePreview");
    if (drop && preview && preview.style.display === "none") {
      drop.style.display = "block";
    }
  }
  if (method === "webcam") {
    const feed = document.getElementById("cameraFeed");
    if (feed && !feed.src) feed.src = "/webcam_feed";
  }
  if (method === "history") loadHistory();
}

// ============================================================================
// 3. TOP LIVE WEATHER REPORT (LOCATION-BASED)
// ============================================================================
function detectGpsWeather(silentFallback = false) {
  if (navigator.geolocation) {
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        fetchWeather({ lat: pos.coords.latitude, lon: pos.coords.longitude });
      },
      () => {
        fetchWeather({});
      },
      { timeout: 5000 }
    );
  } else if (silentFallback) {
    fetchWeather({});
  }
}

function searchWeatherByCity() {
  const city = (document.getElementById("weatherCityInput").value || "").trim();
  if (!city) return;
  fetchWeather({ city });
}

function fetchWeather(params) {
  const qs = new URLSearchParams();
  if (params.lat != null && params.lon != null) {
    qs.set("lat", params.lat);
    qs.set("lon", params.lon);
  } else if (params.city) {
    qs.set("city", params.city);
  }

  fetch("/api/weather?" + qs.toString())
    .then((r) => r.json())
    .then((data) => {
      if (data.success) {
        window.latestWeather = data;
        renderWeatherStrip(data);
      }
    })
    .catch((e) => console.error("Weather fetch error:", e));
}

function renderWeatherStrip(data) {
  const lang = window.currentLang;
  document.getElementById("weatherLocName").textContent = data.location;
  document.getElementById("weatherTempPill").style.display = "inline-flex";
  document.getElementById("weatherHumidityChip").style.display = "inline-flex";
  document.getElementById("weatherWindChip").style.display = "inline-flex";
  document.getElementById("weatherRainChip").style.display = "inline-flex";

  document.getElementById("weatherCondIcon").className = `fas ${data.icon || "fa-sun"} text-warning`;
  document.getElementById("weatherTempVal").textContent = `${data.temperature}°C`;
  document.getElementById("weatherCondText").textContent = lang === "hi" ? data.condition_hi : data.condition_en;
  document.getElementById("weatherHumidityVal").textContent = `${data.humidity}%`;
  document.getElementById("weatherWindVal").textContent = `${data.wind_speed} km/h`;
  document.getElementById("weatherRainVal").textContent = `${data.rain_prob}%`;

  const advLine = document.getElementById("weatherAdvisoryLine");
  advLine.style.display = "flex";
  document.getElementById("weatherAdvisoryText").textContent = lang === "hi" ? data.advisory_hi : data.advisory_en;

  const forecastBox = document.getElementById("weatherForecastMini");
  if (forecastBox && Array.isArray(data.forecast)) {
    forecastBox.innerHTML = data.forecast
      .map((d) => {
        const dt = d.date.slice(5);
        return `<div class="weather-day-chip"><i class="fas ${d.icon} text-warning"></i><span>${dt}</span><strong>${Math.round(d.min)}–${Math.round(d.max)}°C</strong></div>`;
      })
      .join("");
  }
}

// ============================================================================
// 4. TELEMETRY & CAMERA DISEASE DETECTION
// ============================================================================
function fetchSensorStats() {
  fetch("/sensor_stats")
    .then((r) => r.json())
    .then((data) => {
      const set = (id, v) => {
        const el = document.getElementById(id);
        if (el) el.textContent = v;
      };
      set("statTemp", data.temperature || "--°C");
      set("statHumidity", data.humidity || "--%");
      set("statSoilMoisture", data.soil_moisture || "--");
      set("statSoilStatus", data.soil_status || "Optimal");
      set("statTotalAnalysis", (data.total_analysis || 0) + (window.currentLang === "hi" ? " जांच" : " Scans"));
      set("statHistoryCount", (data.history_count || 0) + (window.currentLang === "hi" ? " रिकॉर्ड" : " Records"));
      set("statLatestDisease", data.latest_disease || "--");
      if (data.smart_garden) renderSmartGardenStrip(data.smart_garden);
    })
    .catch(() => {});
}

function fetchSmartGarden(alsoRefreshSoil = false) {
  fetch("/api/smart_garden")
    .then((r) => r.json())
    .then((data) => {
      if (data.success) {
        window.latestSmartGarden = data;
        renderSmartGardenStrip(data);
        if (alsoRefreshSoil && window.currentSoilMode === "live") {
          loadSoilReport("live");
        }
      }
    })
    .catch(() => {});
}

function renderSmartGardenStrip(sg) {
  if (!sg || !sg.sensors) return;
  const s = sg.sensors || {};
  const act = sg.actuators || {};
  const ctrl = sg.controls || {};
  const dev = sg.device || {};
  const alerts = sg.alerts || {};

  const devStatus = (dev.status || "offline").toLowerCase();
  const devBadge = document.getElementById("sgDeviceBadge");
  const devStatusEl = document.getElementById("sgDeviceStatus");
  const devIpEl = document.getElementById("sgDeviceIp");
  if (devStatusEl) devStatusEl.textContent = devStatus.toUpperCase();
  if (devBadge) {
    devBadge.className = `badge rounded-pill px-2 py-1 ${
      devStatus === "online" ? "bg-success text-white" : "bg-secondary text-white"
    }`;
  }
  if (devIpEl) devIpEl.textContent = dev.ip ? `ESP32 IP: ${dev.ip} • Firebase RTDB` : "Firebase RTDB: /smart_agri_container";

  const setNpkCard = (valId, badgeId, rawVal) => {
    const valEl = document.getElementById(valId);
    const badgeEl = document.getElementById(badgeId);
    const num = Number(rawVal);
    const valid = rawVal != null && !Number.isNaN(num) && num >= 0;
    if (valEl) {
      valEl.innerHTML = valid
        ? `${num} <span class="fs-6 fw-normal text-muted">mg/kg</span>`
        : `ERR <span class="fs-6 fw-normal text-muted">(${rawVal ?? "--"})</span>`;
    }
    if (badgeEl) {
      badgeEl.textContent = valid ? "OK" : "ERR";
      badgeEl.className = `soil-status-pill ${valid ? "soil-status-optimal" : "soil-status-high"}`;
    }
  };
  setNpkCard("sgNVal", "sgNBadge", s.N);
  setNpkCard("sgPVal", "sgPBadge", s.P);
  setNpkCard("sgKVal", "sgKBadge", s.K);

  const tempEl = document.getElementById("sgTempVal");
  if (tempEl) {
    tempEl.innerHTML = `${s.temperature != null ? s.temperature : "--"} <span class="fs-6 fw-normal text-muted">°C</span>`;
  }

  const humEl = document.getElementById("sgHumVal");
  if (humEl) {
    humEl.innerHTML = `${s.humidity != null ? s.humidity : "--"} <span class="fs-6 fw-normal text-muted">%</span>`;
  }

  const setSoilCard = (valId, badgeId, status, pct, raw) => {
    const st = (status || "--").toUpperCase();
    const isWet = st === "WET";
    const isDry = st === "DRY";
    const badgeEl = document.getElementById(badgeId);
    const valEl = document.getElementById(valId);
    if (badgeEl) {
      badgeEl.textContent = st;
      badgeEl.className = `soil-status-pill ${isWet ? "soil-status-optimal" : isDry ? "soil-status-low" : "bg-secondary-subtle text-dark"}`;
    }
    if (valEl) {
      valEl.innerHTML = `${st} <span class="fs-6 fw-normal text-muted">(${pct ?? 0}% • raw ${raw ?? "--"})</span>`;
    }
  };
  setSoilCard("sgSoil1Val", "sgSoil1Badge", s.soil1_status, s.soil1_percent, s.soil1_raw);
  setSoilCard("sgSoil2Val", "sgSoil2Badge", s.soil2_status, s.soil2_percent, s.soil2_raw);

  const isGasAlarm = (s.gas_status || "").toUpperCase().includes("DETECTED");
  const gasBadge = document.getElementById("sgGasBadge");
  const gasVal = document.getElementById("sgGasVal");
  if (gasBadge) {
    gasBadge.textContent = isGasAlarm ? "GAS!" : "SAFE";
    gasBadge.className = `soil-status-pill ${isGasAlarm ? "soil-status-high" : "soil-status-optimal"}`;
  }
  if (gasVal) {
    gasVal.innerHTML = `${s.gas_value ?? "--"} <span class="fs-6 fw-normal text-muted">ADC</span>`;
  }

  const tdsEl = document.getElementById("sgTdsVal");
  if (tdsEl) {
    tdsEl.innerHTML = `${Math.round(Number(s.tds_ppm || 0))} <span class="fs-6 fw-normal text-muted">ppm</span>`;
  }

  const pumpOn = Number(act.pump || 0) === 1;
  const pumpBadge = document.getElementById("sgPumpBadge");
  const pumpVal = document.getElementById("sgPumpVal");
  if (pumpBadge) {
    pumpBadge.textContent = pumpOn ? "ON" : "OFF";
    pumpBadge.className = `soil-status-pill ${pumpOn ? "soil-status-optimal" : "bg-secondary-subtle text-dark"}`;
  }
  if (pumpVal) pumpVal.textContent = pumpOn ? "Running" : "Standby";

  const fanOn = Number(act.fan || 0) === 1;
  const fanBadge = document.getElementById("sgFanBadge");
  const fanVal = document.getElementById("sgFanVal");
  if (fanBadge) {
    fanBadge.textContent = fanOn ? "ON" : "OFF";
    fanBadge.className = `soil-status-pill ${fanOn ? "soil-status-high" : "bg-secondary-subtle text-dark"}`;
  }
  if (fanVal) fanVal.textContent = fanOn ? `ON (${act.fan_reason || "AUTO"})` : "OFF";

  const alertEl = document.getElementById("sgAlertVal");
  if (alertEl) {
    const msgs = [alerts.pump_alert, alerts.fan_alert].filter((x) => x && x !== "OK");
    alertEl.textContent = msgs.length ? msgs.join(" • ") : (isGasAlarm ? "Gas Alert Active" : "All Normal");
  }

  const led1On = Number(ctrl.led1 ?? act.led1 ?? 0) === 1;
  const led2On = Number(ctrl.led2 ?? act.led2 ?? 0) === 1;
  const updateLedBtn = (btnId, stateId, isOn) => {
    const btn = document.getElementById(btnId);
    const st = document.getElementById(stateId);
    if (st) st.textContent = isOn ? "ON" : "OFF";
    if (btn) {
      btn.classList.toggle("btn-success", isOn);
      btn.classList.toggle("btn-outline-success", !isOn);
    }
  };
  updateLedBtn("sgLed1Btn", "sgLed1State", led1On);
  updateLedBtn("sgLed2Btn", "sgLed2State", led2On);
}

function toggleSmartGardenLed(ledKey) {
  const sg = window.latestSmartGarden || {};
  const ctrl = sg.controls || {};
  const act = sg.actuators || {};
  const current = Number(ctrl[ledKey] ?? act[ledKey] ?? 0) === 1;
  const nextVal = current ? 0 : 1;

  fetch("/api/smart_garden/controls", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ [ledKey]: nextVal }),
  })
    .then((r) => r.json())
    .then((data) => {
      if (data.success) {
        if (!window.latestSmartGarden) window.latestSmartGarden = { sensors: {}, actuators: {}, device: {}, controls: {} };
        window.latestSmartGarden.controls = data.controls;
        renderSmartGardenStrip(window.latestSmartGarden);
      } else {
        alert(data.error || "Failed to update LED control");
      }
    })
    .catch(() => alert("Failed to reach server for Firebase LED control"));
}

function initDragAndDrop() {
  const dropArea = document.getElementById("dropArea");
  if (!dropArea) return;
  ["dragenter", "dragover", "dragleave", "drop"].forEach((ev) => {
    dropArea.addEventListener(ev, (e) => {
      e.preventDefault();
      e.stopPropagation();
    });
  });
  ["dragenter", "dragover"].forEach((ev) => dropArea.addEventListener(ev, () => dropArea.classList.add("dragover")));
  ["dragleave", "drop"].forEach((ev) => dropArea.addEventListener(ev, () => dropArea.classList.remove("dragover")));
  dropArea.addEventListener("drop", (e) => {
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) handleFileSelect(e.dataTransfer.files);
  });
}

function handleFileSelect(files) {
  const file = files[0];
  if (!file || !file.type.startsWith("image/")) {
    alert("Please upload a valid PNG/JPG image.");
    return;
  }
  if (file.size > 8 * 1024 * 1024) {
    alert("Image size exceeds 8MB limit.");
    return;
  }
  const reader = new FileReader();
  reader.onload = (e) => {
    document.getElementById("previewImg").src = e.target.result;
    document.getElementById("dropArea").style.display = "none";
    document.getElementById("imagePreview").style.display = "block";
    document.getElementById("resultContainer").style.display = "none";
  };
  reader.readAsDataURL(file);
}

function resetUpload() {
  document.getElementById("dropArea").style.display = "block";
  document.getElementById("imagePreview").style.display = "none";
  document.getElementById("resultContainer").style.display = "none";
  document.getElementById("fileInput").value = "";
}

function uploadAnotherImage(openPicker = false) {
  switchMethod("upload");
  resetUpload();
  const drop = document.getElementById("dropArea");
  if (drop) drop.scrollIntoView({ behavior: "smooth", block: "center" });
  if (openPicker) {
    const inp = document.getElementById("fileInput");
    if (inp) inp.click();
  }
}

function analyzeImage() {
  const file = document.getElementById("fileInput").files[0];
  if (!file) return;
  document.getElementById("loadingSpinner").style.display = "block";
  document.getElementById("imagePreview").style.display = "none";
  document.getElementById("resultContainer").style.display = "none";

  const fd = new FormData();
  fd.append("image", file);
  fd.append("lang", window.currentLang);

  fetch("/analyze", { method: "POST", body: fd })
    .then((r) => r.json())
    .then((data) => {
      document.getElementById("loadingSpinner").style.display = "none";
      if (data.success) displayResults(data);
      else {
        alert(data.error || "Analysis failed");
        document.getElementById("imagePreview").style.display = "block";
      }
    })
    .catch(() => {
      document.getElementById("loadingSpinner").style.display = "none";
      document.getElementById("imagePreview").style.display = "block";
    });
}

// Browser WebRTC Camera
async function startBrowserCamera() {
  stopBrowserCamera();
  try {
    browserStream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: browserFacingMode, width: { ideal: 1280 }, height: { ideal: 720 } },
      audio: false,
    });
    const vid = document.getElementById("browserVideo");
    vid.srcObject = browserStream;
    document.getElementById("captureBrowserBtn").disabled = false;
  } catch (err) {
    alert(
      window.currentLang === "hi"
        ? "कैमरा एक्सेस नहीं मिला। कृपया ब्राउज़र अनुमति दें या फोटो अपलोड करें।"
        : "Camera access denied or unavailable. Please allow camera permission or upload an image."
    );
  }
}

function stopBrowserCamera() {
  if (browserStream) {
    browserStream.getTracks().forEach((tr) => tr.stop());
    browserStream = null;
  }
  const btn = document.getElementById("captureBrowserBtn");
  if (btn) btn.disabled = true;
}

function switchBrowserFacingMode() {
  browserFacingMode = browserFacingMode === "environment" ? "user" : "environment";
  startBrowserCamera();
}

function captureBrowserCamera() {
  const vid = document.getElementById("browserVideo");
  const canvas = document.getElementById("browserCanvas");
  if (!vid || !vid.videoWidth) return;

  canvas.width = vid.videoWidth;
  canvas.height = vid.videoHeight;
  canvas.getContext("2d").drawImage(vid, 0, 0);
  const dataUrl = canvas.toDataURL("image/jpeg", 0.88);

  document.getElementById("loadingSpinner").style.display = "block";
  document.getElementById("resultContainer").style.display = "none";

  fetch("/analyze_base64", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ image: dataUrl, lang: window.currentLang }),
  })
    .then((r) => r.json())
    .then((data) => {
      document.getElementById("loadingSpinner").style.display = "none";
      if (data.success) displayResults(data);
      else alert(data.error || "Capture failed");
    })
    .catch(() => {
      document.getElementById("loadingSpinner").style.display = "none";
    });
}

function refreshWebcam() {
  const f = document.getElementById("cameraFeed");
  if (f) f.src = "/webcam_feed?" + Date.now();
}

function captureWebcam() {
  document.getElementById("loadingSpinner").style.display = "block";
  fetch("/capture_webcam?lang=" + window.currentLang)
    .then((r) => r.json())
    .then((data) => {
      document.getElementById("loadingSpinner").style.display = "none";
      if (data.success) displayResults(data);
      else alert(data.error || "Hardware camera capture failed");
    })
    .catch(() => {
      document.getElementById("loadingSpinner").style.display = "none";
    });
}

function loadHistory() {
  fetch("/get_history")
    .then((r) => r.json())
    .then((data) => {
      const box = document.getElementById("historyList");
      if (!box) return;
      if (!data.history || !data.history.length) {
        box.innerHTML = `<p class="text-center text-muted py-4">${t("history_empty")}</p>`;
        return;
      }
      box.innerHTML = data.history
        .slice()
        .reverse()
        .map(
          (item) => `
          <div class="history-card-item" onclick="window.open('/static/uploads/${item.image}', '_blank')">
            <div class="d-flex align-items-center gap-3">
              <img src="/static/uploads/${item.image}" style="width:56px;height:56px;object-fit:cover;border-radius:12px;">
              <div>
                <h6 class="mb-1 text-dark fw-bold">${item.disease}</h6>
                <small class="text-muted">${item.timestamp} &bull; <span class="text-emerald fw-bold">${item.confidence}</span></small>
              </div>
            </div>
            <i class="fas fa-external-link-alt text-emerald"></i>
          </div>`
        )
        .join("");
    });
}

function clearHistory() {
  fetch("/clear_history")
    .then((r) => r.json())
    .then((d) => {
      if (d.success) {
        loadHistory();
        fetchSensorStats();
      }
    });
}

function displayResults(data, skipScroll = false) {
  window.latestDiseaseResult = data;
  fetchSensorStats();
  const lang = window.currentLang;
  const isHealthy = data.health_status === "healthy" || (data.disease_name || "").toLowerCase().includes("healthy");
  const badgeClass = isHealthy ? "badge-healthy" : "badge-unhealthy";
  const badgeIcon = isHealthy ? "fa-circle-check" : "fa-triangle-exclamation";

  let probHtml = "";
  for (const [cls, prob] of Object.entries(data.probabilities || {})) {
    const pct = (prob * 100).toFixed(1);
    probHtml += `
      <div class="prediction-progress-item">
        <div class="d-flex justify-content-between"><span class="lbl">${cls}</span><span class="val">${pct}%</span></div>
        <div class="progress-track-custom"><div class="progress-fill-custom" style="width:${pct}%"></div></div>
      </div>`;
  }

  const titleText = data.display_name || data.disease_name;
  const html = `
    <div class="result-card-container">
      <div class="row g-4">
        <div class="col-lg-5">
          <img src="${data.image_url}" class="preview-img-styled mb-3" alt="Analyzed leaf">
          <div class="disease-badge-pill ${badgeClass} w-100 justify-content-center">
            <i class="fas ${badgeIcon}"></i> ${titleText}
          </div>
          <div class="p-3 mb-4 rounded-3 bg-light border">
            <div class="d-flex justify-content-between align-items-center mb-2">
              <span class="text-muted fw-bold">${t("res_confidence", lang)}</span>
              <span class="text-emerald fw-bold fs-5">${(data.confidence * 100).toFixed(1)}%</span>
            </div>
            <div class="progress-track-custom"><div class="progress-fill-custom" style="width:${data.confidence * 100}%"></div></div>
          </div>
          <h6 class="fw-bold text-dark mb-3"><i class="fas fa-chart-bar text-emerald me-2"></i>${t("res_probs", lang)}</h6>
          ${probHtml}
        </div>
        <div class="col-lg-7">
          <div class="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-3">
            <h3 class="fw-bold mb-0 text-dark">${t("res_plan_title", lang)}</h3>
            <div class="d-flex gap-2 flex-wrap">
              <button class="btn btn-sm btn-outline-success rounded-pill px-3 fw-bold" onclick="uploadAnotherImage(true)">
                <i class="fas fa-plus me-1"></i> ${t("res_upload_another", lang)}
              </button>
              <button class="btn btn-sm btn-success rounded-pill px-3 fw-bold" onclick="askAiAboutDisease()">
                <i class="fas fa-volume-high me-1"></i> ${t("res_ask_ai", lang)}
              </button>
            </div>
          </div>
          <div class="p-3 mb-4 rounded-3" style="background:var(--emerald-50);border:1px solid var(--emerald-100);">
            <h6 class="fw-bold text-emerald mb-1">${t("res_overview", lang)}</h6>
            <p class="mb-0 text-body">${data.description}</p>
          </div>
          <ul class="nav remedy-nav-tabs" role="tablist">
            <li class="nav-item"><button class="nav-link active" data-bs-toggle="tab" data-bs-target="#supplements" type="button">${t("res_tab_supp", lang)}</button></li>
            <li class="nav-item"><button class="nav-link" data-bs-toggle="tab" data-bs-target="#precautions" type="button">${t("res_tab_prec", lang)}</button></li>
            <li class="nav-item"><button class="nav-link" data-bs-toggle="tab" data-bs-target="#treatment" type="button">${t("res_tab_steps", lang)}</button></li>
          </ul>
          <div class="tab-content">
            <div class="tab-pane fade show active" id="supplements">
              <h6 class="fw-bold mb-2">${t("res_rec_supp", lang)}</h6>
              ${(data.supplements || []).map((s) => `<div class="remedy-card-item"><i class="fas fa-seedling text-emerald"></i><span>${s}</span></div>`).join("")}
              <h6 class="fw-bold mt-3 mb-2">${t("res_org_rem", lang)}</h6>
              ${(data.organic_remedies || []).map((r) => `<div class="remedy-card-item"><i class="fas fa-leaf text-emerald"></i><span>${r}</span></div>`).join("")}
              <h6 class="fw-bold mt-3 mb-2">${t("res_chem_ctrl", lang)}</h6>
              ${(data.chemical_control || []).map((c) => `<div class="remedy-card-item"><i class="fas fa-flask text-warning"></i><span>${c}</span></div>`).join("")}
            </div>
            <div class="tab-pane fade" id="precautions">
              <h6 class="fw-bold mb-2">${t("res_imm_prec", lang)}</h6>
              ${(data.precautions || []).map((p) => `<div class="remedy-card-item"><i class="fas fa-triangle-exclamation text-danger"></i><span>${p}</span></div>`).join("")}
              <h6 class="fw-bold mt-3 mb-2">${t("res_prev_tips", lang)}</h6>
              ${(data.prevention_tips || []).map((p) => `<div class="remedy-card-item"><i class="fas fa-shield-halved text-emerald"></i><span>${p}</span></div>`).join("")}
            </div>
            <div class="tab-pane fade" id="treatment">
              <h6 class="fw-bold mb-3">${t("res_step_plan", lang)}</h6>
              ${(data.treatment_steps || []).map((step, i) => `<div class="remedy-card-item"><span class="badge rounded-pill bg-success">${i + 1}</span><span>${step}</span></div>`).join("")}
            </div>
          </div>
          <div class="mt-4 d-flex gap-2 justify-content-end flex-wrap">
            <button class="btn-outline-emerald py-2 px-3" onclick="uploadAnotherImage(true)"><i class="fas fa-camera-rotate me-1"></i>${t("res_upload_another", lang)}</button>
            <button class="btn-outline-emerald py-2 px-3" onclick="downloadDiseaseReport()"><i class="fas fa-download me-1"></i>${t("res_download", lang)}</button>
            <button class="btn-primary-emerald py-2 px-4" onclick="window.print()"><i class="fas fa-print me-1"></i>${t("res_print", lang)}</button>
          </div>
        </div>
      </div>
    </div>`;

  const box = document.getElementById("resultContainer");
  box.innerHTML = html;
  box.style.display = "block";
  if (!skipScroll) box.scrollIntoView({ behavior: "smooth" });
}

function downloadDiseaseReport() {
  const data = window.latestDiseaseResult;
  if (!data) return;
  const txt = `PLANTGUARD AI DIAGNOSTIC REPORT\nDate: ${new Date().toLocaleString()}\nResult: ${data.display_name || data.disease_name} (${(data.confidence * 100).toFixed(1)}%)\n\n${data.description}\n\nTreatment Steps:\n${(data.treatment_steps || []).map((s, i) => `${i + 1}. ${s}`).join("\n")}`;
  const blob = new Blob([txt], { type: "text/plain" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `plantguard_leaf_report_${Date.now()}.txt`;
  a.click();
}

function askAiAboutDisease() {
  const d = window.latestDiseaseResult;
  if (!d) return;
  openVoiceChatbot(false);
  const q =
    window.currentLang === "hi"
      ? `${d.display_name || d.disease_name} का आसान भाषा में इलाज बताओ`
      : `Explain treatment for ${d.disease_name} in simple words`;
  sendChatMessage(q, true);
}

// ============================================================================
// 5. HARDWARE SOIL ANALYSIS + CROP & FERTILIZER RECOMMENDATIONS
// ============================================================================
function toggleCustomSoilForm() {
  const box = document.getElementById("customSoilFormBox");
  box.style.display = box.style.display === "none" ? "block" : "none";
}

function applyCustomSoil() {
  window.currentSoilMode = "custom";
  const soil = {
    nutrient_unit: document.getElementById("customNutrientUnit")?.value || "ppm",
    nitrogen_ppm: parseFloat(document.getElementById("customN").value) || 0,
    phosphorus_ppm: parseFloat(document.getElementById("customP").value) || 0,
    potassium_ppm: parseFloat(document.getElementById("customK").value) || 0,
    ph: parseFloat(document.getElementById("customPh").value) || 6.5,
    moisture_percent: parseFloat(document.getElementById("customMoisture").value) || 50,
    soil_ec_dS_per_m: parseFloat(document.getElementById("customEc").value) || 0.8,
    temperature_C: parseFloat(document.getElementById("customTemp").value) || 26,
    soil_type_id: parseInt(document.getElementById("customSoilType").value) || 1,
    tds_ppm: (parseFloat(document.getElementById("customEc").value) || 0.8) * 460,
  };
  loadSoilReport("custom", soil);
}

function loadSoilReport(mode = "live", customSoil = null) {
  window.currentSoilMode = mode;
  fetch("/api/soil_analysis", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      mode,
      soil: customSoil,
      target_crop: window.currentTargetCrop,
    }),
  })
    .then((r) => r.json())
    .then((data) => {
      if (data.success) {
        window.latestSoilPayload = data;
        renderSoilAndAdvisor(data);
      }
    })
    .catch((e) => console.error("Soil report error:", e));
}

function updateFertilizerForCrop(cropId) {
  window.currentTargetCrop = cropId;
  const rawSoil = window.latestSoilPayload ? window.latestSoilPayload.raw : null;
  const mode = window.currentSoilMode === "custom" ? "custom" : window.currentSoilMode;
  loadSoilReport(mode, mode === "custom" ? rawSoil : null);
}

function renderSoilAndAdvisor(payload) {
  const lang = window.currentLang;
  const rep = payload.report;
  const m = rep.metrics;
  const st = rep.statuses;

  const idleAlert = document.getElementById("probeIdleAlert");
  if (idleAlert) {
    idleAlert.style.setProperty("display", payload.is_probe_idle ? "flex" : "none", "important");
  }

  const statusLbl = (s) => {
    if (lang === "hi") return s === "optimal" ? "उत्तम" : s === "low" ? "कम" : "अधिक";
    return s.toUpperCase();
  };

  const metricCard = (title, val, unit, statusKey, icon) => `
    <div class="col-lg-3 col-md-4 col-6">
      <div class="soil-metric-card">
        <div class="d-flex justify-content-between align-items-center mb-2">
          <span class="small fw-bold text-muted"><i class="fas ${icon} text-emerald me-1"></i>${title}</span>
          ${statusKey ? `<span class="soil-status-pill soil-status-${statusKey}">${statusLbl(statusKey)}</span>` : ""}
        </div>
        <div class="fs-4 fw-bold text-dark">${val} <span class="fs-6 fw-normal text-muted">${unit}</span></div>
      </div>
    </div>`;

  const soilTypeLabel = lang === "hi" ? m.soil_type_hi : m.soil_type_en;
  const gradeLabel = lang === "hi" ? rep.grade_hi : rep.grade_en;
  const insights = lang === "hi" ? rep.insights_hi : rep.insights_en;

  document.getElementById("soilReportBody").innerHTML = `
    <div class="row g-4 align-items-center mb-4 p-3 rounded-4 bg-light border">
      <div class="col-md-3 text-center">
        <div class="soil-score-circle" style="--score:${rep.score};">
          <div class="soil-score-inner">
            <span class="fs-3">${rep.score}</span>
            <small class="text-muted" style="font-size:0.65rem;">/ 100</small>
          </div>
        </div>
        <div class="mt-2 fw-bold text-emerald">${gradeLabel}</div>
      </div>
      <div class="col-md-9">
        <div class="d-flex flex-wrap gap-2 mb-2">
          <span class="badge bg-success-subtle text-success border border-success-subtle px-3 py-2 rounded-pill">
            <i class="fas fa-microchip me-1"></i> ${payload.raw.device_name || "ESP32_Soil_Estimator"} (${payload.source.replace(/_/g, " ")})
          </span>
          <span class="badge bg-light text-dark border px-3 py-2 rounded-pill">
            <i class="fas fa-layer-group me-1"></i> ${t("soil_type_lbl", lang)}: <strong>${soilTypeLabel}</strong>
          </span>
        </div>
        <h6 class="fw-bold text-dark mb-2">${t("soil_insights_title", lang)}</h6>
        ${insights.map((ins) => `<div class="small text-body mb-1"><i class="fas fa-circle-check text-emerald me-2"></i>${ins}</div>`).join("")}
      </div>
    </div>

    <div class="row g-3">
      ${metricCard(lang === "hi" ? "नाइट्रोजन (N)" : "Nitrogen (N)", m.nitrogen_kg_ha, `kg/Ha (${m.nitrogen_ppm} ppm)`, st.nitrogen, "fa-atom")}
      ${metricCard(lang === "hi" ? "फास्फोरस (P)" : "Phosphorus (P)", m.phosphorus_kg_ha, `kg/Ha (${m.phosphorus_ppm} ppm)`, st.phosphorus, "fa-flask")}
      ${metricCard(lang === "hi" ? "पोटाश (K)" : "Potassium (K)", m.potassium_kg_ha, `kg/Ha (${m.potassium_ppm} ppm)`, st.potassium, "fa-gem")}
      ${metricCard(lang === "hi" ? "मिट्टी का pH" : "Soil pH", m.ph, "", st.ph, "fa-vial-circle-check")}
      ${metricCard(lang === "hi" ? "नमी (Moisture)" : "Soil Moisture", m.moisture_percent, "%", st.moisture, "fa-droplet")}
      ${metricCard(lang === "hi" ? "लवणता (EC)" : "Soil EC", m.soil_ec_dS_per_m, "dS/m", st.ec, "fa-bolt")}
      ${metricCard(lang === "hi" ? "TDS (घुलित लवण)" : "TDS", m.tds_ppm, "ppm", null, "fa-water")}
      ${metricCard(lang === "hi" ? "मिट्टी तापमान" : "Soil Temp", m.temperature_C, "°C", null, "fa-temperature-half")}
      ${payload.raw?.soil1_status ? metricCard(lang === "hi" ? "मिट्टी सेंसर 1" : "Soil Sensor 1", payload.raw.soil1_status, `${payload.raw.soil1_percent ?? 0}%`, null, "fa-droplet") : ""}
      ${payload.raw?.soil2_status ? metricCard(lang === "hi" ? "मिट्टी सेंसर 2" : "Soil Sensor 2", payload.raw.soil2_status, `${payload.raw.soil2_percent ?? 0}%`, null, "fa-droplet") : ""}
      ${payload.raw?.gas_status ? metricCard(lang === "hi" ? "गैस सेंसर (MQ2)" : "Gas (MQ2)", `${payload.raw.gas_value ?? 0}`, payload.raw.gas_status, null, "fa-wind") : ""}
      ${payload.raw?.actuators ? metricCard(lang === "hi" ? "पानी का पंप" : "Water Pump", payload.raw.actuators.pump ? "ON" : "OFF", "", null, "fa-faucet-drip") : ""}
      ${payload.raw?.actuators ? metricCard(lang === "hi" ? "पंखा (Fan)" : "Exhaust Fan", payload.raw.actuators.fan ? "ON" : "OFF", payload.raw.actuators.fan_reason || "", null, "fa-fan") : ""}
      ${metricCard(lang === "hi" ? "उपलब्ध पानी" : "Available Water", m.available_water_mm, "mm", null, "fa-fill-drip")}
      ${metricCard(lang === "hi" ? "कठोरता (Compaction)" : "Compaction", m.compaction_index, "/100", null, "fa-compress")}
      ${metricCard(lang === "hi" ? "जल रिसाव दर" : "Infiltration", m.infiltration_mm_per_hr, "mm/hr", null, "fa-arrow-down-short-wide")}
    </div>`;

  // Render Crop Recommendations
  const crops = payload.recommended_crops || [];
  document.getElementById("cropRecommendationsGrid").innerHTML = crops
    .map((c) => {
      const cname = lang === "hi" ? c.name_hi : c.name_en;
      const season = lang === "hi" ? c.season_hi : c.season_en;
      const water = lang === "hi" ? c.water_hi : c.water_en;
      const reasons = lang === "hi" ? c.reasons_hi : c.reasons_en;
      return `
      <div class="col-lg-4 col-md-6">
        <div class="crop-rec-card">
          <div>
            <div class="d-flex justify-content-between align-items-center mb-2">
              <h5 class="fw-bold text-dark mb-0">${cname}</h5>
              <span class="badge rounded-pill bg-success">${c.match_percent}%</span>
            </div>
            <div class="progress-track-custom mb-3"><div class="progress-fill-custom" style="width:${c.match_percent}%"></div></div>
            <div class="small text-muted mb-2"><i class="fas fa-calendar me-1 text-emerald"></i>${season} &bull; <i class="fas fa-droplet ms-1 me-1 text-info"></i>${water}</div>
            ${reasons.map((r) => `<div class="small text-body mb-1"><i class="fas fa-check text-emerald me-1"></i>${r}</div>`).join("")}
          </div>
          <button class="btn btn-sm btn-outline-success rounded-pill mt-3 fw-bold" onclick="document.getElementById('targetCropSelect').value='${c.id}'; updateFertilizerForCrop('${c.id}');">
            <i class="fas fa-flask me-1"></i> ${lang === "hi" ? "इसके लिए खाद योजना देखें" : "Get Fertilizer Plan"}
          </button>
        </div>
      </div>`;
    })
    .join("");

  // Render Fertilizer Plan (Agriculture College 6-Tier Dosage Formula)
  const f = payload.fertilizer_plan;
  if (f) {
    const unitHa = lang === "hi" ? "किग्रा/हेक्टेयर" : "kg/Ha";
    const unitAcre = lang === "hi" ? "किग्रा/एकड़" : "kg/Acre";
    const chem = lang === "hi" ? f.chemical_plan_hi : f.chemical_plan_en;
    const org = lang === "hi" ? f.organic_plan_hi : f.organic_plan_en;
    const amend = lang === "hi" ? f.amendment_hi : f.amendment_en;
    const sched = lang === "hi" ? f.schedule_hi : f.schedule_en;

    const adjRow = (label, avail, base, adj, updated) => {
      const sign = adj.pct_change > 0 ? `+${adj.pct_change}%` : `${adj.pct_change}%`;
      const badgeCls = adj.pct_change > 0 ? "bg-warning text-dark" : adj.pct_change < 0 ? "bg-info text-dark" : "bg-success text-white";
      return `
        <tr>
          <td class="fw-bold">${label}</td>
          <td>${avail} kg/Ha</td>
          <td>${base} kg/Ha</td>
          <td><span class="badge ${badgeCls} rounded-pill">${sign} (${lang === "hi" ? adj.label_hi : adj.label_en})</span></td>
          <td class="fw-bold text-emerald fs-6">${updated} kg/Ha</td>
        </tr>`;
    };

    document.getElementById("fertilizerPlanBody").innerHTML = `
      <div class="table-responsive mb-4 rounded-4 border bg-white">
        <table class="table table-sm align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th>${lang === "hi" ? "पोषक तत्व" : "Nutrient"}</th>
              <th>${lang === "hi" ? "मिट्टी में उपलब्ध" : "Soil Available"}</th>
              <th>${lang === "hi" ? "फसल मानक (RDF)" : "Crop Base Dose (RDF)"}</th>
              <th>${lang === "hi" ? "कृषि कॉलेज बदलाव" : "Agri College Tier Adjustment"}</th>
              <th>${lang === "hi" ? "अद्यतन खाद मात्रा" : "Updated Dose"}</th>
            </tr>
          </thead>
          <tbody>
            ${adjRow(lang === "hi" ? "नाइट्रोजन (N)" : "Nitrogen (N)", f.available_kg_ha.nitrogen, f.base_rdf_kg_ha.nitrogen, f.adjustments.nitrogen, f.updated_dose_kg_ha.nitrogen)}
            ${adjRow(lang === "hi" ? "फास्फोरस (P)" : "Phosphorus (P)", f.available_kg_ha.phosphorus, f.base_rdf_kg_ha.phosphorus, f.adjustments.phosphorus, f.updated_dose_kg_ha.phosphorus)}
            ${adjRow(lang === "hi" ? "पोटाश (K)" : "Potassium (K)", f.available_kg_ha.potassium, f.base_rdf_kg_ha.potassium, f.adjustments.potassium, f.updated_dose_kg_ha.potassium)}
          </tbody>
        </table>
      </div>

      <div class="row g-3 mb-4">
        <div class="col-md-4">
          <div class="dosage-box">
            <div class="small fw-bold text-muted">${t("urea_lbl", lang)}</div>
            <div class="fs-3 fw-bold text-emerald">${f.dosages_kg_per_ha.urea} <span class="fs-6">${unitHa}</span></div>
            <div class="small text-muted fw-semibold">(${f.dosages_kg_per_acre.urea} ${unitAcre})</div>
          </div>
        </div>
        <div class="col-md-4">
          <div class="dosage-box">
            <div class="small fw-bold text-muted">${t("dap_lbl", lang)}</div>
            <div class="fs-3 fw-bold text-emerald">${f.dosages_kg_per_ha.dap} <span class="fs-6">${unitHa}</span></div>
            <div class="small text-muted fw-semibold">(${f.dosages_kg_per_acre.dap} ${unitAcre})</div>
          </div>
        </div>
        <div class="col-md-4">
          <div class="dosage-box">
            <div class="small fw-bold text-muted">${t("mop_lbl", lang)}</div>
            <div class="fs-3 fw-bold text-emerald">${f.dosages_kg_per_ha.mop} <span class="fs-6">${unitHa}</span></div>
            <div class="small text-muted fw-semibold">(${f.dosages_kg_per_acre.mop} ${unitAcre})</div>
          </div>
        </div>
      </div>

      <div class="row g-3">
        <div class="col-md-6">
          <div class="p-3 rounded-4 bg-light border h-100">
            <h6 class="fw-bold text-dark mb-2"><i class="fas fa-flask text-warning me-2"></i>${t("chem_plan_lbl", lang)}</h6>
            ${chem.map((x) => `<div class="small mb-2">&bull; ${x}</div>`).join("")}
            <h6 class="fw-bold text-dark mt-3 mb-2"><i class="fas fa-vial text-info me-2"></i>${t("amend_lbl", lang)}</h6>
            ${amend.map((x) => `<div class="small mb-1">&bull; ${x}</div>`).join("")}
          </div>
        </div>
        <div class="col-md-6">
          <div class="p-3 rounded-4 bg-light border h-100">
            <h6 class="fw-bold text-dark mb-2"><i class="fas fa-leaf text-emerald me-2"></i>${t("org_plan_lbl", lang)}</h6>
            ${org.map((x) => `<div class="small mb-2">&bull; ${x}</div>`).join("")}
            <h6 class="fw-bold text-dark mt-3 mb-2"><i class="fas fa-calendar-check text-emerald me-2"></i>${t("sched_lbl", lang)}</h6>
            ${sched.map((x) => `<div class="small mb-1">&bull; ${x}</div>`).join("")}
          </div>
        </div>
      </div>`;
  }
}

// ============================================================================
// 6. FARMER–VENDOR DIRECT CONNECT MARKETPLACE
// ============================================================================
function filterMarketplace(role, btn) {
  window.currentMarketFilter = role;
  document.querySelectorAll(".mkt-filter").forEach((b) => b.classList.remove("active"));
  if (btn) btn.classList.add("active");
  loadMarketplace();
}

function loadMarketplace() {
  const q = encodeURIComponent(document.getElementById("marketSearchInput")?.value || "");
  fetch(`/api/marketplace?role=${window.currentMarketFilter}&q=${q}`)
    .then((r) => r.json())
    .then((data) => {
      if (!data.success) return;
      const lang = window.currentLang;
      const grid = document.getElementById("marketplaceGrid");
      if (!data.listings.length) {
        grid.innerHTML = `<div class="col-12 text-center text-muted py-4">No listings found.</div>`;
        return;
      }
      grid.innerHTML = data.listings
        .map((item) => {
          const isFarmer = item.role === "farmer";
          const roleBadge = isFarmer
            ? `<span class="badge bg-success-subtle text-success border border-success-subtle">${t("role_farmer_badge", lang)}</span>`
            : `<span class="badge bg-primary-subtle text-primary border border-primary-subtle">${t("role_vendor_badge", lang)}</span>`;
          const matchBadge = item.has_match
            ? `<span class="badge bg-warning text-dark"><i class="fas fa-bolt me-1"></i>${t("match_badge", lang)}</span>`
            : "";
          return `
          <div class="col-lg-4 col-md-6">
            <div class="market-card">
              <div>
                <div class="d-flex justify-content-between align-items-center gap-1 flex-wrap mb-2">
                  ${roleBadge} ${matchBadge}
                </div>
                <h5 class="fw-bold text-dark mb-1">${item.crop_name}</h5>
                <div class="text-emerald fw-bold mb-2">${item.price} &bull; ${item.quantity}</div>
                <div class="small text-dark fw-semibold mb-1"><i class="fas fa-user me-1 text-muted"></i>${item.party_name}</div>
                <div class="small text-muted mb-1"><i class="fas fa-location-dot me-1"></i>${item.location}</div>
                ${item.quality_or_terms ? `<div class="small text-muted mb-1"><i class="fas fa-award me-1"></i>${item.quality_or_terms}</div>` : ""}
                <p class="small text-body mt-2 mb-3">${item.notes || ""}</p>
              </div>
              <div class="d-flex justify-content-between align-items-center pt-2 border-top">
                <a href="tel:${item.phone}" onclick="markMarketInterest(${item.id})" class="btn btn-sm btn-success rounded-pill px-3 fw-bold">
                  <i class="fas fa-phone me-1"></i> ${t("btn_connect", lang)}: ${item.phone}
                </a>
                <span class="small text-muted"><i class="fas fa-handshake me-1"></i><span id="int-${item.id}">${item.interest_count || 0}</span></span>
              </div>
            </div>
          </div>`;
        })
        .join("");
    });
}

function markMarketInterest(id) {
  fetch(`/api/marketplace/${id}/interest`, { method: "POST" })
    .then((r) => r.json())
    .then((d) => {
      const el = document.getElementById("int-" + id);
      if (el && d.success) el.textContent = d.interest_count;
    });
}

function submitMarketListing(e) {
  e.preventDefault();
  const payload = {
    role: document.getElementById("mktRole").value,
    party_name: document.getElementById("mktPartyName").value,
    crop_name: document.getElementById("mktCropName").value,
    quantity: document.getElementById("mktQty").value,
    price: document.getElementById("mktPrice").value,
    location: document.getElementById("mktLocation").value,
    phone: document.getElementById("mktPhone").value,
    quality_or_terms: document.getElementById("mktQuality").value,
    notes: document.getElementById("mktNotes").value,
  };
  fetch("/api/marketplace", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  })
    .then((r) => r.json())
    .then((d) => {
      if (d.success) {
        bootstrap.Modal.getInstance(document.getElementById("postMarketModal")).hide();
        e.target.reset();
        loadMarketplace();
      } else {
        alert(d.error || "Failed to publish listing");
      }
    });
}

// ============================================================================
// 7. GOVERNMENT SCHEMES TAB + EASY AI EXPLANATION
// ============================================================================
function filterSchemes(cat, btn) {
  window.currentSchemeCat = cat;
  document.querySelectorAll(".scheme-cat").forEach((b) => {
    b.classList.remove("active", "btn-success");
    b.classList.add("btn-outline-success");
  });
  if (btn) {
    btn.classList.add("active", "btn-success");
    btn.classList.remove("btn-outline-success");
  }
  loadSchemes();
}

function loadSchemes() {
  const q = encodeURIComponent(document.getElementById("schemeSearchInput")?.value || "");
  fetch(`/api/schemes?category=${window.currentSchemeCat}&q=${q}`)
    .then((r) => r.json())
    .then((data) => {
      if (!data.success) return;
      const lang = window.currentLang;
      const grid = document.getElementById("schemesGrid");
      grid.innerHTML = data.schemes
        .map((s) => {
          const name = lang === "hi" ? s.name_hi : s.name_en;
          const badge = lang === "hi" ? s.badge_hi : s.badge_en;
          const easy = lang === "hi" ? s.easy_hi : s.easy_en;
          const elig = lang === "hi" ? s.eligibility_hi : s.eligibility_en;
          const docs = (lang === "hi" ? s.documents_hi : s.documents_en).join(", ");
          const apply = lang === "hi" ? s.how_to_apply_hi : s.how_to_apply_en;
          return `
          <div class="col-lg-6">
            <div class="scheme-card">
              <div>
                <div class="d-flex justify-content-between align-items-start gap-2 mb-2">
                  <h5 class="fw-bold text-dark mb-0">${name}</h5>
                  <span class="badge bg-success rounded-pill px-3 py-2">${badge}</span>
                </div>
                <div class="easy-explain-box my-3">
                  <div class="fw-bold text-emerald small mb-1">${t("lbl_easy_words", lang)}</div>
                  <div>${easy}</div>
                </div>
                <div class="small mb-2"><strong>${t("lbl_eligibility", lang)}</strong> ${elig}</div>
                <div class="small mb-2"><strong>${t("lbl_docs", lang)}</strong> ${docs}</div>
                <div class="small mb-3"><strong>${t("lbl_apply", lang)}</strong> ${apply}</div>
              </div>
              <div class="d-flex justify-content-between align-items-center flex-wrap gap-2 pt-2 border-top">
                <button class="btn btn-sm btn-success rounded-pill px-3 fw-bold" onclick="askAiAboutScheme('${s.id}', '${name.replace(/'/g, "\\'")}')">
                  <i class="fas fa-volume-high me-1"></i> ${t("btn_ask_ai_scheme", lang)}
                </button>
                <a href="${s.url}" target="_blank" rel="noopener" class="btn btn-sm btn-outline-secondary rounded-pill px-3">
                  <i class="fas fa-arrow-up-right-from-square me-1"></i> ${t("btn_official_site", lang)}
                </a>
              </div>
            </div>
          </div>`;
        })
        .join("");
    });
}

function askAiAboutScheme(schemeId, schemeName) {
  openVoiceChatbot(false);
  const prompt =
    window.currentLang === "hi"
      ? `${schemeName} योजना को बिल्कुल आसान भाषा में समझाओ`
      : `Explain ${schemeName} in easy simple language`;
  sendChatMessage(prompt, true);
}

// ============================================================================
// 8. CHATBOT: SPEECH-TO-TEXT, TEXT-TO-SPEECH & SPEECH-TO-SPEECH (IMP)
// ============================================================================
function toggleChatDrawer() {
  const drawer = document.getElementById("voiceChatDrawer");
  drawer.classList.toggle("open");
}

function openVoiceChatbot(startSTS = false) {
  const drawer = document.getElementById("voiceChatDrawer");
  drawer.classList.add("open");
  if (startSTS && !isSpeechToSpeech) {
    startSpeechToSpeech();
  }
}

function initChatbotWelcome(reset = false) {
  const box = document.getElementById("chatMessagesBox");
  if (!box) return;
  if (!box.children.length || reset) {
    box.innerHTML = "";
    const welcome =
      window.currentLang === "hi"
        ? "नमस्ते! मैं आपका कृषि AI सहायक हूँ। आप माइक दबाकर बोल सकते हैं या 'Speech-to-Speech' से लगातार बातचीत कर सकते हैं!"
        : "Hello! I am your PlantGuard Krishi AI. Tap the mic to dictate or click 'Start Speech-to-Speech' for hands-free voice conversation!";
    appendChatBubble("bot", welcome, false);
  }

  const suggestions =
    window.currentLang === "hi"
      ? [
          "पीएम-किसान योजना आसान भाषा में समझाओ",
          "मेरी मिट्टी में कौन सी फसल अच्छी होगी?",
          "कितनी खाद डालनी चाहिए?",
          "आज का मौसम कैसा है?",
        ]
      : [
          "Explain PM-KISAN in simple words",
          "Which crops does my soil support?",
          "Recommend fertilizer for my soil",
          "Explain Crop Insurance (PMFBY)",
        ];
  renderSuggestions(suggestions);
}

function renderSuggestions(list) {
  const bar = document.getElementById("chatSuggestionsBar");
  if (!bar) return;
  bar.innerHTML = (list || [])
    .map((txt) => `<button class="chat-chip" onclick="sendChatMessage('${txt.replace(/'/g, "\\'")}')">${txt}</button>`)
    .join("");
}

function appendChatBubble(sender, text, allowListen = true) {
  const box = document.getElementById("chatMessagesBox");
  const div = document.createElement("div");
  div.className = `chat-bubble ${sender}`;
  div.textContent = text;

  if (sender === "bot" && allowListen) {
    const btn = document.createElement("button");
    btn.className = "btn btn-link btn-sm p-0 d-block mt-1 text-emerald fw-bold text-decoration-none";
    btn.innerHTML = `<i class="fas fa-volume-high me-1"></i>${t("btn_listen_msg")}`;
    btn.onclick = () => speakText(text, window.currentLang);
    div.appendChild(btn);
  }
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

function sendChatMessage(overrideText = null, forceSpeak = false) {
  const input = document.getElementById("chatTextInput");
  const text = (overrideText !== null ? overrideText : input.value).trim();
  if (!text) return;
  if (overrideText === null) input.value = "";

  appendChatBubble("user", text, false);
  if (isSpeechToSpeech) setStsStatus(t("sts_thinking"));

  const context = {
    soil: window.latestSoilPayload ? window.latestSoilPayload.raw : null,
    weather: window.latestWeather || null,
    disease: window.latestDiseaseResult || null,
  };

  fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message: text, lang: window.currentLang, context }),
  })
    .then((r) => r.json())
    .then((data) => {
      if (data.success) {
        lastBotMessage = data.reply;
        appendChatBubble("bot", data.reply, true);
        if (data.suggestions) renderSuggestions(data.suggestions);

        const autoSpeak = document.getElementById("autoSpeakToggle")?.checked;
        if (isSpeechToSpeech || forceSpeak || autoSpeak) {
          speakText(data.reply, data.lang || window.currentLang, () => {
            if (isSpeechToSpeech) {
              listenOnce(true);
            }
          });
        }
      }
    })
    .catch(() => {
      if (isSpeechToSpeech) stopSpeechToSpeech();
    });
}

// Speech-to-Text (Single Turn or STS Loop)
function getSpeechRecognitionClass() {
  return window.SpeechRecognition || window.webkitSpeechRecognition || null;
}

function toggleSingleVoiceInput() {
  if (isListeningSingle) {
    if (recognition) recognition.stop();
    isListeningSingle = false;
    document.getElementById("sttMicBtn").classList.remove("listening");
    return;
  }
  listenOnce(false);
}

function toggleSpeechToSpeech() {
  if (isSpeechToSpeech) stopSpeechToSpeech();
  else startSpeechToSpeech();
}

function startSpeechToSpeech() {
  if (!getSpeechRecognitionClass()) {
    alert(
      window.currentLang === "hi"
        ? "आपका ब्राउज़र वॉइस इनपुट (Web Speech API) सपोर्ट नहीं करता। कृपया Chrome या Edge का उपयोग करें।"
        : "Speech recognition is not supported in this browser. Please use Google Chrome or Microsoft Edge."
    );
    return;
  }
  isSpeechToSpeech = true;
  const btn = document.getElementById("stsToggleBtn");
  btn.classList.add("active");
  document.getElementById("stsBtnLabel").textContent = t("sts_stop");
  document.getElementById("stsWaveBanner").classList.add("show");
  listenOnce(true);
}

function stopSpeechToSpeech() {
  isSpeechToSpeech = false;
  isListeningSingle = false;
  stopSpeaking();
  if (recognition) {
    try { recognition.abort(); } catch (_) {}
  }
  const btn = document.getElementById("stsToggleBtn");
  if (btn) btn.classList.remove("active");
  const lbl = document.getElementById("stsBtnLabel");
  if (lbl) lbl.textContent = t("sts_start");
  const banner = document.getElementById("stsWaveBanner");
  if (banner) banner.classList.remove("show");
  const mic = document.getElementById("sttMicBtn");
  if (mic) mic.classList.remove("listening");
}

function setStsStatus(txt) {
  const el = document.getElementById("stsStateText");
  if (el) el.textContent = txt;
}

function listenOnce(stsLoop) {
  const SR = getSpeechRecognitionClass();
  if (!SR) {
    alert("Please use Chrome or Edge for Speech-to-Text.");
    return;
  }
  stopSpeaking();

  recognition = new SR();
  recognition.lang = window.currentLang === "hi" ? "hi-IN" : "en-IN";
  recognition.interimResults = true;
  recognition.continuous = false;

  const micBtn = document.getElementById("sttMicBtn");
  const input = document.getElementById("chatTextInput");
  isListeningSingle = !stsLoop;
  micBtn.classList.add("listening");
  if (stsLoop) setStsStatus(t("sts_listening"));

  let finalTranscript = "";
  recognition.onresult = (event) => {
    let interim = "";
    for (let i = event.resultIndex; i < event.results.length; i++) {
      const tr = event.results[i][0].transcript;
      if (event.results[i].isFinal) finalTranscript += tr;
      else interim += tr;
    }
    input.value = (finalTranscript || interim).trim();
  };

  recognition.onend = () => {
    micBtn.classList.remove("listening");
    isListeningSingle = false;
    const spoken = input.value.trim();
    if (spoken) {
      input.value = "";
      sendChatMessage(spoken, stsLoop);
    } else if (isSpeechToSpeech) {
      // Restart listening quietly if user paused
      setTimeout(() => {
        if (isSpeechToSpeech) listenOnce(true);
      }, 450);
    }
  };

  recognition.onerror = () => {
    micBtn.classList.remove("listening");
    isListeningSingle = false;
    if (isSpeechToSpeech) stopSpeechToSpeech();
  };

  try {
    recognition.start();
  } catch (_) {}
}

// Text-to-Speech (Browser SpeechSynthesis + Server gTTS MP3 Fallback)
function stopSpeaking() {
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
  if (activeAudio) {
    activeAudio.pause();
    activeAudio = null;
  }
}

function speakText(text, lang = "en", onDone = null) {
  stopSpeaking();
  if (isSpeechToSpeech) setStsStatus(t("sts_speaking"));

  const clean = text.replace(/[\u{1F300}-\u{1FAFF}•📌🌾🧪🌱🌤️🔬🤝🏛️✅📄📝📞]/gu, "");

  // Check if browser has an appropriate voice (especially for Hindi)
  const voices = "speechSynthesis" in window ? window.speechSynthesis.getVoices() : [];
  const targetPrefix = lang === "hi" ? "hi" : "en";
  const matchedVoice = voices.find((v) => v.lang && v.lang.toLowerCase().startsWith(targetPrefix));

  if ("speechSynthesis" in window && (matchedVoice || lang === "en")) {
    const utter = new SpeechSynthesisUtterance(clean.slice(0, 750));
    utter.lang = lang === "hi" ? "hi-IN" : "en-IN";
    if (matchedVoice) utter.voice = matchedVoice;
    utter.rate = 1.0;
    utter.onend = () => {
      if (onDone) onDone();
    };
    utter.onerror = () => {
      if (onDone) onDone();
    };
    window.speechSynthesis.speak(utter);
    return;
  }

  // Fallback to server-side gTTS MP3 audio
  fetch("/api/tts", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text: clean, lang }),
  })
    .then(async (res) => {
      const ct = res.headers.get("content-type") || "";
      if (ct.includes("audio")) {
        const blob = await res.blob();
        const url = URL.createObjectURL(blob);
        activeAudio = new Audio(url);
        activeAudio.onended = () => {
          URL.revokeObjectURL(url);
          if (onDone) onDone();
        };
        activeAudio.play().catch(() => {
          if (onDone) onDone();
        });
      } else {
        if (onDone) onDone();
      }
    })
    .catch(() => {
      if (onDone) onDone();
    });
}
