// ONGC eRTMAC-NWIS Main Application Controller

let activeTab = 'dashboard';
let currentDepth = 3182.0;
let ws = null;
let currentScenario = 'APPROACHING_LOSS_ZONE';
let audioAlertEnabled = false;
let currentTheme = localStorage.getItem('ongc_theme') || 'dark';

// --- Initialize App ---
document.addEventListener('DOMContentLoaded', () => {
  // 1. Initialize Theme Mode
  initTheme();

  // 2. Initialize Chart & Map
  if (window.initTelemetryChart) initTelemetryChart();
  
  // 3. Fetch Initial Wells & Offsets
  loadInitialWells();

  // 4. Connect Real-time Stream
  connectTelemetryStream();

  // 5. Scenario Selector Listener
  const scenarioSelect = document.getElementById('scenario-selector');
  if (scenarioSelect) {
    scenarioSelect.addEventListener('change', async (e) => {
      currentScenario = e.target.value;
      try {
        await fetch('/api/scenario', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ scenario: currentScenario })
        });

        if (typeof Swal !== 'undefined') {
          const Toast = Swal.mixin({
            toast: true,
            position: 'top-end',
            showConfirmButton: false,
            timer: 2500,
            timerProgressBar: true,
            background: currentTheme === 'light' ? '#ffffff' : '#0B1322',
            color: currentTheme === 'light' ? '#0f172a' : '#f8fafc'
          });
          Toast.fire({
            icon: 'info',
            title: `Scenario: ${scenarioSelect.options[scenarioSelect.selectedIndex].text}`
          });
        }
      } catch (err) {
        console.error('Failed to change scenario:', err);
      }
    });
  }

  // 6. Lucide Icons
  if (window.lucide) lucide.createIcons();
});

// --- Theme Mode Engine (Light / Dark) ---
function initTheme() {
  setTheme(currentTheme, false);
}

function setTheme(theme, showToast = true) {
  currentTheme = theme;
  localStorage.setItem('ongc_theme', theme);
  
  const body = document.body;
  const themeIcon = document.getElementById('theme-icon');
  const themeText = document.getElementById('theme-toggle-text');

  if (theme === 'light') {
    body.classList.add('light-theme');
    body.classList.remove('dark-theme');
    if (themeIcon) themeIcon.setAttribute('data-lucide', 'sun');
    if (themeText) themeText.innerText = (typeof t === 'function' ? t('theme_light') : 'Light');
  } else {
    body.classList.add('dark-theme');
    body.classList.remove('light-theme');
    if (themeIcon) themeIcon.setAttribute('data-lucide', 'moon');
    if (themeText) themeText.innerText = (typeof t === 'function' ? t('theme_dark') : 'Dark');
  }

  // Update Leaflet Map Tiles
  if (window.updateMapTheme) {
    window.updateMapTheme(theme);
  }

  // Update Chart.js Colors
  if (window.updateChartTheme) {
    window.updateChartTheme(theme);
  }

  if (window.lucide) lucide.createIcons();

  if (showToast && typeof Swal !== 'undefined') {
    const Toast = Swal.mixin({
      toast: true,
      position: 'top-end',
      showConfirmButton: false,
      timer: 1800,
      timerProgressBar: true,
      background: theme === 'light' ? '#ffffff' : '#0B1322',
      color: theme === 'light' ? '#0f172a' : '#f8fafc'
    });
    Toast.fire({
      icon: 'success',
      title: theme === 'light' ? 'Light Theme Activated ☀️' : 'Dark Theme Activated 🌙'
    });
  }
}

function toggleTheme() {
  const nextTheme = currentTheme === 'dark' ? 'light' : 'dark';
  setTheme(nextTheme, true);
}

// --- Tab Routing ---
function switchTab(tabName) {
  activeTab = tabName;
  const views = ['dashboard', 'mapview', 'correlation', 'timeline', 'rag', 'ingestion', 'reports'];
  
  views.forEach(v => {
    const el = document.getElementById(`view-${v}`);
    const btn = document.getElementById(`tab-btn-${v}`);
    if (el) {
      if (v === tabName) {
        el.classList.remove('hidden');
      } else {
        el.classList.add('hidden');
      }
    }
    if (btn) {
      if (v === tabName) {
        btn.className = 'ongc-tab-active px-3 py-1.5 rounded-lg text-xs font-bold flex items-center space-x-1.5 transition';
      } else {
        btn.className = 'ongc-tab-inactive px-3 py-1.5 rounded-lg text-xs font-bold flex items-center space-x-1.5 transition';
      }
    }
  });

  if (tabName === 'dashboard' || tabName === 'mapview') {
    setTimeout(() => {
      if (window.wellMap) window.wellMap.invalidateSize();
      if (window.telemetryChart) window.telemetryChart.resize();
    }, 100);
  } else if (tabName === 'correlation') {
    loadCorrelationView(currentDepth);
  } else if (tabName === 'timeline') {
    loadHistoricalEvents();
  } else if (tabName === 'reports') {
    generateReport();
  }

  if (window.lucide) lucide.createIcons();
}

// --- Initial Wells & Summary Table ---
async function loadInitialWells() {
  try {
    const res = await fetch('/api/wells');
    const data = await res.json();
    
    // Initialize Map
    if (window.initWellMap) initWellMap(data);

    // Render Well Summary Table
    const tableBody = document.getElementById('well-summary-table-body');
    if (tableBody) {
      tableBody.innerHTML = '';
      (data.all_wells || []).forEach(w => {
        const isActive = w.is_active_target;
        const tr = document.createElement('tr');
        tr.className = `hover:bg-slate-800/30 transition ${isActive ? 'bg-cyan-950/20 font-semibold' : ''}`;
        tr.innerHTML = `
          <td class="py-2 px-3 flex items-center gap-1.5">
            <span class="w-2 h-2 rounded-full ${isActive ? 'bg-cyan-400 animate-ping' : (w.id === 'WELL-07' ? 'bg-red-400' : 'bg-amber-400')}"></span>
            <span class="${isActive ? 'text-cyan-400 font-bold' : ''}">${w.name}</span>
          </td>
          <td class="py-2 px-3 text-slate-400">${w.status}</td>
          <td class="py-2 px-3 font-mono text-amber-400 font-bold">${w.current_depth_m}m</td>
          <td class="py-2 px-3 text-slate-400 font-mono">${isActive ? '0.0 km (Target)' : `${w.distance_km} km`}</td>
          <td class="py-2 px-3 text-[10.5px] ${w.key_hazard ? 'text-red-400 font-bold' : 'text-emerald-400'}">${w.key_hazard || 'Nominal Drilling'}</td>
        `;
        tableBody.appendChild(tr);
      });
    }

  } catch (err) {
    console.error('Error fetching wells:', err);
  }
}

// --- WebSocket Real-time Stream & Fallback Poller ---
function connectTelemetryStream() {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  const wsUrl = `${protocol}//${window.location.host}/ws/telemetry`;

  try {
    ws = new WebSocket(wsUrl);
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      handleLiveFrame(data);
    };
    ws.onclose = () => {
      startRestPollingFallback();
    };
    ws.onerror = () => {
      startRestPollingFallback();
    };
  } catch (e) {
    startRestPollingFallback();
  }
}

let pollingInterval = null;
function startRestPollingFallback() {
  if (pollingInterval) return;
  pollingInterval = setInterval(async () => {
    try {
      const res = await fetch('/api/risk-prediction');
      const data = await res.json();
      handleLiveFrame(data);
    } catch (err) {
      console.warn('Polling error:', err);
    }
  }, 1000);
}

// --- Real-time Frame Handler (with safe null-checks) ---
function handleLiveFrame(data) {
  const tData = data.telemetry;
  const r = data.prediction || data.risk;
  if (!tData || !r) return;

  currentDepth = tData.depth_m;

  // 1. Update Header
  const headerDepth = document.getElementById('header-depth');
  if (headerDepth) headerDepth.innerText = `${tData.depth_m.toFixed(1)} m`;

  const rtTime = document.getElementById('rt-timestamp');
  if (rtTime) rtTime.innerText = tData.time_str;

  // 2. Safe HUD Gauges Update
  const gRop = document.getElementById('gauge-rop');
  if (gRop) gRop.innerText = tData.rop_mhr.toFixed(1);

  const gWob = document.getElementById('gauge-wob');
  if (gWob) gWob.innerText = tData.wob_klbf ? tData.wob_klbf.toFixed(1) : "24.5";

  const gSpp = document.getElementById('gauge-spp');
  if (gSpp) gSpp.innerText = tData.spp_psi.toFixed(0);

  const gFlow = document.getElementById('gauge-flow');
  if (gFlow) gFlow.innerText = `${tData.flow_out_gpm.toFixed(0)} / ${tData.flow_in_gpm.toFixed(0)}`;

  // 3. Update Multi-Track Chart
  if (window.updateTelemetryChart) {
    updateTelemetryChart(tData);
  }

  // 4. Update Risk Panel
  updateRiskPanel(r);

  // 5. Update Alert Banner
  updateAlertBanner(r);
}

// --- Risk Gauge & Drivers UI ---
function updateRiskPanel(r) {
  const score = r.composite_risk_score;
  const level = r.risk_level;

  const riskBadge = document.getElementById('risk-badge');
  if (riskBadge) {
    riskBadge.innerText = `${level} RISK (${score.toFixed(2)})`;
    riskBadge.className = `px-2 py-0.5 rounded text-[10px] font-black font-mono border ${
      level === 'CRITICAL' || level === 'HIGH' ? 'bg-red-950 text-red-300 border-red-800' : 'bg-emerald-950 text-emerald-400 border-emerald-800'
    }`;
  }

  // Recommendations Checklist
  const recContainer = document.getElementById('recommendation-list');
  if (recContainer && r.recommendations) {
    recContainer.innerHTML = '';
    r.recommendations.forEach(rec => {
      const card = document.createElement('div');
      card.className = 'p-2 rounded bg-black/40 border border-ongc-border hover:border-amber-500/40 transition space-y-1 text-xs';
      card.innerHTML = `
        <div class="flex items-center justify-between">
          <span class="font-bold">${rec.action}</span>
          <span class="text-[9px] font-mono px-1 py-0.5 rounded bg-red-950 text-red-300 border border-red-800 font-bold">${rec.priority}</span>
        </div>
        <p class="text-[10.5px] text-slate-400">${rec.detail}</p>
        <div class="text-[9.5px] text-cyan-400 font-mono">Ref: ${rec.offset_reference}</div>
      `;
      recContainer.appendChild(card);
    });
  }
}

// --- Proactive Alert Banner ---
function updateAlertBanner(r) {
  const alertTitle = document.getElementById('alert-title');
  const alertMsg = document.getElementById('alert-message');

  if (r.proactive_alert && r.proactive_alert.active) {
    if (alertTitle) alertTitle.innerText = r.proactive_alert.title;
    if (alertMsg) alertMsg.innerText = r.proactive_alert.message;
  }
}

// --- Audio Alert Siren Toggle with SweetAlert ---
function toggleAudioAlert() {
  audioAlertEnabled = !audioAlertEnabled;
  const icon = document.getElementById('audio-icon');
  if (icon) {
    icon.className = audioAlertEnabled ? 'w-3.5 h-3.5 text-emerald-400' : 'w-3.5 h-3.5 text-amber-300';
  }

  if (typeof Swal !== 'undefined') {
    const isLight = document.body.classList.contains('light-theme');
    const Toast = Swal.mixin({
      toast: true,
      position: 'top-end',
      showConfirmButton: false,
      timer: 2000,
      timerProgressBar: true,
      background: isLight ? '#ffffff' : '#0B1322',
      color: isLight ? '#0f172a' : '#f8fafc'
    });
    Toast.fire({
      icon: audioAlertEnabled ? 'success' : 'info',
      title: audioAlertEnabled ? (typeof t === 'function' ? t('alert_audio_enabled') : 'Audio siren alert enabled.') : (typeof t === 'function' ? t('alert_audio_muted') : 'Audio siren alert muted.')
    });
  }
}

// --- Mitigation Protocol Dispatch with SweetAlert Modal ---
function executeMitigationProtocol() {
  const isLight = document.body.classList.contains('light-theme');
  const title = typeof t === 'function' ? t('alert_mitigation_title') : '🚀 Mitigation Dispatched!';
  const desc = typeof t === 'function' ? t('alert_mitigation_text') : 'Proactive mitigation instructions successfully broadcast to Rig Floor:';
  
  if (typeof Swal !== 'undefined') {
    Swal.fire({
      title: title,
      html: `
        <div style="text-align: left; font-size: 13px; line-height: 1.6; margin-top: 8px;">
          <p style="margin-bottom: 12px; font-weight: 500;">${desc}</p>
          <div style="background: ${isLight ? '#F1F5F9' : '#050914'}; padding: 12px; border-radius: 8px; border: 1px solid ${isLight ? '#CBD5E1' : '#1A2B47'}; font-family: monospace; font-size: 12px;">
            <div style="color: #10B981; font-weight: bold; margin-bottom: 4px;">✔ 1. Mud pump flow throttled to 620 gpm</div>
            <div style="color: #F59E0B; font-weight: bold; margin-bottom: 4px;">✔ 2. 40 bbl cross-linked LCM pill staged in slug pit</div>
            <div style="color: #06B6D4; font-weight: bold;">✔ 3. ECD window locked below 11.20 ppg</div>
          </div>
          <div style="margin-top: 12px; font-size: 11px; color: ${isLight ? '#64748B' : '#94A3B8'};">
            📡 Dispatch Timestamp: <strong>${new Date().toLocaleTimeString()} (IST)</strong> &bull; Receiver: <strong>Deepwater Valiant RTOC</strong>
          </div>
        </div>
      `,
      icon: 'success',
      confirmButtonText: 'Acknowledge Protocol',
      customClass: {
        popup: isLight ? 'light-swal' : 'dark-swal'
      }
    });
  }
}
