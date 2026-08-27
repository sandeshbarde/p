// eRTMAC-NWIS Master Application Controller

let activeTab = 'dashboard';
let ws = null;
let currentDepth = 3182.0;

document.addEventListener('DOMContentLoaded', async () => {
  console.log('eRTMAC-NWIS Initializing...');
  
  // 1. Fetch initial Wells and Stratigraphy
  await loadInitialWells();
  
  // 2. Initialize Telemetry Chart & Map
  initTelemetryChart();
  
  // 3. Load Timeline Events
  await loadHistoricalEvents();

  // 4. Connect WebSocket / Live Stream
  connectTelemetryStream();

  // 5. Setup Scenario Selector Listener
  const scenarioSelector = document.getElementById('scenario-selector');
  if (scenarioSelector) {
    scenarioSelector.addEventListener('change', async (e) => {
      await fetch('/api/scenario', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ scenario: e.target.value })
      });
    });
  }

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
    initWellMap(data);

    // Render Well Summary Table
    const tableBody = document.getElementById('well-summary-table-body');
    if (tableBody) {
      tableBody.innerHTML = '';
      data.all_wells.forEach(w => {
        const isActive = w.is_active_target;
        const tr = document.createElement('tr');
        tr.className = `hover:bg-dark-800 transition ${isActive ? 'bg-cyan-950/30 font-semibold' : ''}`;
        tr.innerHTML = `
          <td class="py-1 px-2 flex items-center gap-1.5">
            <span class="w-2 h-2 rounded-full ${isActive ? 'bg-cyan-400 animate-ping' : (w.id === 'WELL-07' ? 'bg-red-400' : 'bg-amber-400')}"></span>
            <span class="${isActive ? 'text-cyan-300 font-bold' : 'text-slate-200'}">${w.name}</span>
          </td>
          <td class="py-1 px-2 text-slate-400">${w.status}</td>
          <td class="py-1 px-2 font-mono text-amber-400">${w.current_depth_m}</td>
          <td class="py-1 px-2 text-slate-400 font-mono">${isActive ? '0.0 km (Target)' : `${w.distance_km} km`}</td>
          <td class="py-1 px-2 text-[10px] ${w.key_hazard ? 'text-red-400 font-medium' : 'text-emerald-400'}">${w.key_hazard || 'Nominal Drilling'}</td>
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
      console.warn('WebSocket closed, switching to REST polling fallback...');
      startRestPollingFallback();
    };
  } catch (e) {
    startRestPollingFallback();
  }
}

function startRestPollingFallback() {
  setInterval(async () => {
    try {
      const res = await fetch('/api/risk-prediction');
      const data = await res.json();
      handleLiveFrame(data);
    } catch (err) {
      console.error('Polling error:', err);
    }
  }, 1000);
}

// --- Real-time Frame Handler ---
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

  // 2. Update HUD Gauges
  document.getElementById('gauge-rop').innerText = t.rop_mhr.toFixed(1);
  document.getElementById('gauge-wob').innerText = t.wob_klbf.toFixed(1);
  document.getElementById('gauge-rpm').innerText = t.rpm.toFixed(0);
  document.getElementById('gauge-spp').innerText = t.spp_psi.toFixed(0);
  document.getElementById('gauge-flow').innerText = `${t.flow_out_gpm.toFixed(0)} / ${t.flow_in_gpm.toFixed(0)}`;
  document.getElementById('gauge-gas').innerText = t.gas_units.toFixed(1);
  document.getElementById('panel-mud-ecd').innerText = `${t.mud_weight_ppg.toFixed(2)} ppg / ${t.ecd_ppg.toFixed(2)} ppg`;

  // 3. Update Multi-Track Chart
  updateTelemetryChart(t);

  // 4. Update Risk Panel & Gauge Meter
  updateRiskPanel(r);

  // 5. Update Proactive Alert Banner
  updateAlertBanner(r);
}

// --- Risk Gauge & Drivers UI ---
function updateRiskPanel(r) {
  const score = r.composite_risk_score;
  const level = r.risk_level;

  const scoreText = document.getElementById('gauge-score-text');
  const labelText = document.getElementById('gauge-label-text');
  const riskBadge = document.getElementById('risk-badge');
  const needle = document.getElementById('gauge-needle');

  if (scoreText) scoreText.innerText = score.toFixed(2);
  if (labelText) {
    labelText.innerText = `${level} RISK`;
    labelText.className = `text-[10px] font-bold uppercase tracking-widest ${
      level === 'CRITICAL' || level === 'HIGH' ? 'text-red-400' : (level === 'MEDIUM' ? 'text-amber-400' : 'text-emerald-400')
    }`;
  }

  if (riskBadge) {
    riskBadge.innerText = `${level} RISK (${score.toFixed(2)})`;
    riskBadge.className = `px-2 py-0.5 rounded text-[11px] font-extrabold border ${
      level === 'CRITICAL' || level === 'HIGH' ? 'bg-red-950 text-red-400 border-red-800' : 'bg-emerald-950 text-emerald-400 border-emerald-800'
    }`;
  }

  // Calculate needle angle (-90 deg to +90 deg based on score 0 to 1)
  if (needle) {
    const angleRad = Math.PI * (1 - score); // from PI (left) to 0 (right)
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

    document.getElementById('prob-loss').innerText = `${lossPct}%`;
    document.getElementById('bar-loss').style.width = `${lossPct}%`;

    document.getElementById('prob-stuck').innerText = `${stuckPct}%`;
    document.getElementById('bar-stuck').style.width = `${stuckPct}%`;

    document.getElementById('prob-kick').innerText = `${kickPct}%`;
    document.getElementById('bar-kick').style.width = `${kickPct}%`;
  }

  // Key Drivers List
  const driversContainer = document.getElementById('key-drivers-list');
  if (driversContainer && r.key_drivers) {
    driversContainer.innerHTML = '';
    r.key_drivers.forEach(d => {
      const li = document.createElement('li');
      li.className = 'flex items-center justify-between text-slate-300';
      li.innerHTML = `
        <span class="truncate pr-2">&bull; ${d.factor}</span>
        <span class="font-mono text-[10px] font-bold ${d.severity === 'CRITICAL' ? 'text-red-400' : 'text-amber-400'}">${d.weight_pct}%</span>
      `;
      driversContainer.appendChild(li);
    });
  }

  // Recommendations Checklist
  const recContainer = document.getElementById('recommendation-list');
  if (recContainer && r.recommendations) {
    recContainer.innerHTML = '';
    r.recommendations.forEach(rec => {
      const card = document.createElement('div');
      card.className = 'p-2 rounded bg-dark-800 border border-dark-700 hover:border-dark-600 transition space-y-1 text-xs';
      card.innerHTML = `
        <div class="flex items-center justify-between">
          <span class="font-bold text-slate-200">${rec.action}</span>
          <span class="text-[9px] font-mono px-1 py-0.5 rounded bg-red-950 text-red-300 border border-red-800">${rec.priority}</span>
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
  const banner = document.getElementById('proactive-alert-banner');
  if (!banner) return;

  if (r.proactive_alert && r.proactive_alert.active) {
    banner.classList.remove('hidden');
    document.getElementById('alert-title').innerText = r.proactive_alert.title;
    document.getElementById('alert-message').innerText = r.proactive_alert.message;
  }
}

function dismissAlert() {
  const banner = document.getElementById('proactive-alert-banner');
  if (banner) banner.classList.add('hidden');
}

function executeMitigationProtocol() {
  alert('Mitigation Protocol Activated:\n1. Flow rate throttled to 620 gpm.\n2. Mud conditioning started in active pit.\n3. 40 bbl LCM pill staged.');
}
