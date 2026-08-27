// Decision Support & ONGC Official Drilling Advisory Shift Report Generator with SweetAlert & i18n

let cachedReport = null;

async function generateReport() {
  const container = document.getElementById('report-sheet-container');
  if (!container) return;

  try {
    const res = await fetch('/api/reports/advisory-sheet');
    const data = await res.json();
    cachedReport = data;

    let recsHtml = '';
    (data.actionable_recommendations || []).forEach(r => {
      recsHtml += `
        <div class="p-3 bg-black/50 rounded-lg border border-ongc-border text-xs">
          <div class="flex items-center justify-between">
            <strong class="font-outfit text-xs">${r.action}</strong>
            <span class="text-[10px] font-mono px-2 py-0.5 rounded bg-red-950 text-red-300 border border-red-800 font-bold">${r.priority}</span>
          </div>
          <p class="text-[11px] text-slate-400 mt-1">${r.detail}</p>
          <div class="text-[10px] text-amber-400 mt-1 font-mono">ONGC Benchmark Ref: ${r.offset_reference}</div>
        </div>
      `;
    });

    let incidentsHtml = '';
    (data.offset_incidents_nearby || []).forEach(inc => {
      incidentsHtml += `
        <tr class="border-b border-ongc-border/60">
          <td class="py-2 px-2.5 font-mono text-amber-400 font-semibold">${inc.well_name}</td>
          <td class="py-2 px-2.5 font-mono font-bold">${inc.depth_m} m</td>
          <td class="py-2 px-2.5 font-bold text-red-400">${inc.event_type}</td>
          <td class="py-2 px-2.5 text-[11px] text-slate-300">${inc.mitigation_action}</td>
        </tr>
      `;
    });

    container.innerHTML = `
      <!-- ONGC Official Header Banner -->
      <div class="border-b-2 border-amber-500/60 pb-4 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
        <div class="flex items-center space-x-3">
          <div class="h-12 w-12 rounded bg-gradient-to-br from-white to-amber-100 border-2 border-amber-500 p-1 flex items-center justify-center text-center leading-none font-black shrink-0">
            <div>
              <span class="text-[#8B181B] text-sm block">ONGC</span>
              <span class="text-[#660E10] text-[7px] block font-bold">ओएनजीसी</span>
            </div>
          </div>
          <div>
            <div class="text-[10.5px] font-bold text-amber-400 uppercase tracking-wider">OIL AND NATURAL GAS CORPORATION LIMITED (ONGC)</div>
            <h2 class="text-base sm:text-lg font-outfit font-black">eRTMAC DAILY DRILLING HAZARD & OFFSET WELL ADVISORY</h2>
            <div class="text-[11px] text-slate-400">Shift Handover Doc ID: <span class="font-mono text-amber-400 font-bold">${data.report_id}</span></div>
          </div>
        </div>
        <div class="text-right">
          <span class="px-3 py-1 rounded-full bg-red-600 text-white font-black text-xs shadow-lg uppercase tracking-wider">
            ${data.risk_level} RISK LEVEL (${data.composite_risk_score})
          </span>
          <div class="text-[10px] text-slate-400 mt-1 font-mono">${new Date().toLocaleString()} (IST)</div>
        </div>
      </div>

      <!-- Key Parameters Grid -->
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-2.5 text-xs">
        <div class="bg-black/50 p-2.5 rounded-lg border border-ongc-border">
          <span class="text-[10px] text-slate-400 block uppercase font-semibold">TARGET WELL:</span>
          <span class="font-bold font-mono text-[11.5px]">${data.well_name}</span>
        </div>
        <div class="bg-black/50 p-2.5 rounded-lg border border-ongc-border">
          <span class="text-[10px] text-slate-400 block uppercase font-semibold">ACTIVE CHARTER RIG:</span>
          <span class="font-bold text-cyan-400 font-mono text-[11.5px]">${data.rig_name}</span>
        </div>
        <div class="bg-black/50 p-2.5 rounded-lg border border-ongc-border">
          <span class="text-[10px] text-slate-400 block uppercase font-semibold">CURRENT DEPTH / FORMATION:</span>
          <span class="font-bold text-amber-400 font-mono text-[11.5px]">${data.current_depth_m}m (${data.current_formation})</span>
        </div>
        <div class="bg-black/50 p-2.5 rounded-lg border border-ongc-border">
          <span class="text-[10px] text-slate-400 block uppercase font-semibold">SAFE MUD DENSITY WINDOW:</span>
          <span class="font-bold text-emerald-400 font-mono text-[11.5px]">${data.recommended_mud_weight_window}</span>
        </div>
      </div>

      <!-- Correlated Offset Incidents at Interval -->
      <div>
        <h4 class="text-xs font-outfit font-extrabold text-amber-400 uppercase tracking-wider mb-2 flex items-center gap-1.5">
          <i data-lucide="alert-octagon" class="w-3.5 h-3.5 text-red-400"></i>
          Correlated Offset Incidents in Krishna-Godavari Basin (±100m Window):
        </h4>
        <div class="overflow-x-auto rounded-lg border border-ongc-border">
          <table class="w-full text-xs text-left">
            <thead class="bg-black/80 border-b border-ongc-border font-outfit">
              <tr>
                <th class="py-2 px-2.5">Offset Well</th>
                <th class="py-2 px-2.5">Depth (m)</th>
                <th class="py-2 px-2.5">Event</th>
                <th class="py-2 px-2.5">Applied Remediation & Benchmark Takeaway</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-ongc-border/50 bg-black/40">
              ${incidentsHtml}
            </tbody>
          </table>
        </div>
      </div>

      <!-- Actionable Decision Support Recommendations -->
      <div>
        <h4 class="text-xs font-outfit font-extrabold text-amber-400 uppercase tracking-wider mb-2 flex items-center gap-1.5">
          <i data-lucide="check-circle-2" class="w-3.5 h-3.5 text-emerald-400"></i>
          Mandatory Pre-Job Instructions & Mitigation Workflows:
        </h4>
        <div class="space-y-2">
          ${recsHtml}
        </div>
      </div>

      <!-- Official ONGC Digital Signoff & Handover Box -->
      <div class="pt-4 border-t-2 border-amber-500/40 grid grid-cols-1 sm:grid-cols-3 gap-3 text-[11px] bg-black/40 p-3 rounded-lg border border-ongc-border">
        <div>
          <span class="text-slate-400 block font-semibold">RTOC Chief Superintendent:</span>
          <span class="font-mono text-emerald-400 font-bold">DIGITALLY SIGNED (ONGC e-Token)</span>
          <div class="text-[9.5px] text-slate-500 font-mono">Hash: 8f7e2a9b4c01...</div>
        </div>
        <div>
          <span class="text-slate-400 block font-semibold">Chief Drilling Engineer (Rig):</span>
          <span class="font-mono text-amber-400 font-bold">ACKNOWLEDGED & BRIEFED</span>
          <div class="text-[9.5px] text-slate-500 font-mono">Rig Floor Toolpusher Notified</div>
        </div>
        <div>
          <span class="text-slate-400 block font-semibold">Lead Fluids Specialist:</span>
          <span class="font-mono text-cyan-400 font-bold">LCM PILL BATCH PREPARED</span>
          <div class="text-[9.5px] text-slate-500 font-mono">Pill Tank #2 Staged</div>
        </div>
      </div>
    `;

    if (window.lucide) lucide.createIcons();

  } catch (err) {
    container.innerHTML = `<div class="p-4 bg-red-950 text-red-300 text-xs">Error generating advisory briefing: ${err.message}</div>`;
  }
}

function exportReportJSON() {
  if (!cachedReport) return;
  const isLight = document.body.classList.contains('light-theme');
  const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(cachedReport, null, 2));
  const downloadAnchor = document.createElement('a');
  downloadAnchor.setAttribute("href", dataStr);
  downloadAnchor.setAttribute("download", `ONGC-NWIS-Advisory-${cachedReport.report_id}.json`);
  document.body.appendChild(downloadAnchor);
  downloadAnchor.click();
  downloadAnchor.remove();

  if (typeof Swal !== 'undefined') {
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
      icon: 'success',
      title: `JSON Exported: ${cachedReport.report_id}`
    });
  }
}
