// ONGC eRTMAC-NWIS Main Application Controller

let activeTab = 'dashboard';
let currentDepth = 3182.0;
let ws = null;
let currentScenario = 'APPROACHING_LOSS_ZONE';
let audioAlertEnabled = false;
let audioSiren = null;

// --- Initialize App ---
document.addEventListener('DOMContentLoaded', () => {
  // 1. Initialize Chart & Map
  if (window.initTelemetryChart) initTelemetryChart();
  
  // 2. Fetch Initial Wells & Offsets
  loadInitialWells();

  // 3. Connect Real-time Stream
  connectTelemetryStream();

  // 4. Scenario Selector Listener
  const scenarioSelect = document.getElementById('scenario-selector');
  if (scenarioSelect) {
    scenarioSelect.addEventListener('change', async (e) => {
      currentScenario = e.target.value;
      try {
        await fetch('/api/set-scenario', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ scenario: currentScenario })
        });
      } catch (err) {
        console.error('Failed to change scenario:', err);
      }
    });
  }

  // 5. Lucide Icons
  if (window.lucide) lucide.createIcons();
});

// --- Tab Routing ---
function switchTab(tabName) {
  activeTab = tabName;
  const views = ['dashboard', 'mapview', 'correlation', 'timeline', 'rag', 'ingestion', 'reports', 'wellbore3d'];
  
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
        tr.className = `hover:bg-dark-800 transition ${isActive ? 'bg-cyan-950/30 font-semibold' : ''}`;
        tr.innerHTML = `
          <td class="py-1.5 px-3 flex items-center gap-1.5">
            <span class="w-2 h-2 rounded-full ${isActive ? 'bg-cyan-400 animate-ping' : (w.id === 'WELL-07' ? 'bg-red-400' : 'bg-amber-400')}"></span>
            <span class="${isActive ? 'text-cyan-300 font-bold' : 'text-slate-200'}">${w.name}</span>
          </td>
          <td class="py-1.5 px-3 text-slate-400">${w.status}</td>
          <td class="py-1.5 px-3 font-mono text-amber-400">${w.current_depth_m}m</td>
          <td class="py-1.5 px-3 text-slate-400 font-mono">${isActive ? '0.0 km (Target)' : `${w.distance_km} km`}</td>
          <td class="py-1.5 px-3 text-[10.5px] ${w.key_hazard ? 'text-red-400 font-bold' : 'text-emerald-400'}">${w.key_hazard || 'Nominal Drilling'}</td>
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
  const t = data.telemetry;
  const r = data.prediction;
  if (!t || !r) return;

  currentDepth = t.depth_m;

  // 1. Update Header
  const headerDepth = document.getElementById('header-depth');
  if (headerDepth) headerDepth.innerText = `${t.depth_m.toFixed(1)} m`;

  const rtTime = document.getElementById('rt-timestamp');
  if (rtTime) rtTime.innerText = t.time_str;

  // 2. Safe HUD Gauges Update
  const gRop = document.getElementById('gauge-rop');
  if (gRop) gRop.innerText = t.rop_mhr.toFixed(1);

  const gWob = document.getElementById('gauge-wob');
  if (gWob) gWob.innerText = t.wob_klbf.toFixed(1);

  const gRpm = document.getElementById('gauge-rpm');
  if (gRpm) gRpm.innerText = t.rpm.toFixed(0);

  const gSpp = document.getElementById('gauge-spp');
  if (gSpp) gSpp.innerText = t.spp_psi.toFixed(0);

  const gFlow = document.getElementById('gauge-flow');
  if (gFlow) gFlow.innerText = `${t.flow_out_gpm.toFixed(0)} / ${t.flow_in_gpm.toFixed(0)}`;

  const gGas = document.getElementById('gauge-gas');
  if (gGas) gGas.innerText = t.gas_units.toFixed(1);

  const pMudEcd = document.getElementById('panel-mud-ecd');
  if (pMudEcd) pMudEcd.innerText = `${t.mud_weight_ppg.toFixed(2)} ppg / ${t.ecd_ppg.toFixed(2)} ppg`;

  // 3. Update Multi-Track Chart (always called safely)
  if (window.updateTelemetryChart) {
    updateTelemetryChart(t);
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

  const scoreText = document.getElementById('gauge-score-text');
  if (scoreText) scoreText.innerText = score.toFixed(2);

  const labelText = document.getElementById('gauge-label-text');
  if (labelText) {
    labelText.innerText = `${level} RISK`;
    labelText.className = `text-[10px] font-bold uppercase tracking-widest ${
      level === 'CRITICAL' || level === 'HIGH' ? 'text-red-400' : (level === 'MEDIUM' ? 'text-amber-400' : 'text-emerald-400')
    }`;
  }

  const riskBadge = document.getElementById('risk-badge');
  if (riskBadge) {
    riskBadge.innerText = `${level} RISK (${score.toFixed(2)})`;
    riskBadge.className = `px-2 py-0.5 rounded text-[10px] font-black font-mono border ${
      level === 'CRITICAL' || level === 'HIGH' ? 'bg-red-950 text-red-300 border-red-800' : 'bg-emerald-950 text-emerald-400 border-emerald-800'
    }`;
  }

  const needle = document.getElementById('gauge-needle');
  if (needle) {
    const angleRad = Math.PI * (1 - score);
    const cx = 100, cy = 100, length = 68;
    const nx = cx - length * Math.cos(angleRad);
    const ny = cy - length * Math.sin(angleRad);
    needle.setAttribute('x2', nx.toFixed(1));
    needle.setAttribute('y2', ny.toFixed(1));
  }

  // Probability bars
  const b = r.breakdown;
  if (b) {
    const lossPct = Math.round(b.mud_loss_probability * 100);
    const stuckPct = Math.round(b.stuck_pipe_probability * 100);
    const kickPct = Math.round(b.gas_kick_probability * 100);

    const pLoss = document.getElementById('prob-loss');
    if (pLoss) pLoss.innerText = `${lossPct}%`;
    const bLoss = document.getElementById('bar-loss');
    if (bLoss) bLoss.style.width = `${lossPct}%`;

    const pStuck = document.getElementById('prob-stuck');
    if (pStuck) pStuck.innerText = `${stuckPct}%`;
    const bStuck = document.getElementById('bar-stuck');
    if (bStuck) bStuck.style.width = `${stuckPct}%`;

    const pKick = document.getElementById('prob-kick');
    if (pKick) pKick.innerText = `${kickPct}%`;
    const bKick = document.getElementById('bar-kick');
    if (bKick) bKick.style.width = `${kickPct}%`;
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
          <span class="font-bold text-slate-200">${rec.action}</span>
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

function toggleAudioAlert() {
  audioAlertEnabled = !audioAlertEnabled;
  const icon = document.getElementById('audio-icon');
  if (icon) {
    icon.className = audioAlertEnabled ? 'w-3.5 h-3.5 text-emerald-400' : 'w-3.5 h-3.5 text-amber-300';
  }
  alert(audioAlertEnabled ? "Audio siren alert enabled." : "Audio siren alert muted.");
}

function executeMitigationProtocol() {
  alert('🚀 Proactive Mitigation Dispatched to Rig Floor:\n\n1. Mud pump flow throttled to 620 gpm.\n2. 40 bbl cross-linked LCM pill staged in slug pit.\n3. ECD window locked below 11.20 ppg.');
}
