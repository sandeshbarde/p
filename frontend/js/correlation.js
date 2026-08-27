// Depth & Formation Correlation Engine Cross-Section Visualizer

async function loadCorrelationView(activeDepth = 3182.0) {
  try {
    const res = await fetch(`/api/formation-correlation?depth_m=${activeDepth}`);
    const data = await res.json();

    document.getElementById('corr-active-depth').innerText = `${data.active_depth_m.toFixed(1)} m MD`;

    // Render correlation tracks
    const tracksContainer = document.getElementById('correlation-tracks-container');
    if (tracksContainer) {
      tracksContainer.innerHTML = '';

      data.alignment_tracks.forEach(track => {
        const isActive = track.is_active;
        const trackCard = document.createElement('div');
        trackCard.className = `p-3 rounded-lg border flex flex-col justify-between ${
          isActive 
            ? 'bg-dark-800 border-cyan-500/80 shadow-lg shadow-cyan-950/40 ring-1 ring-cyan-500' 
            : 'bg-dark-900 border-dark-700'
        }`;

        // Build formation stratigraphic bar
        let formationBarsHtml = '';
        data.formations.forEach(f => {
          const heightPct = ((f.base_depth_m - f.top_depth_m) / 4000.0) * 100;
          const isCurrentFmt = (f.name === data.active_formation.name && isActive);
          formationBarsHtml += `
            <div style="height: ${Math.max(28, heightPct * 2.2)}px; background: ${f.color}25; border-left: 4px solid ${f.color};" 
                 class="p-1 text-[10px] flex flex-col justify-between relative overflow-hidden my-0.5 rounded-r">
              <div class="flex justify-between font-semibold text-slate-200">
                <span class="truncate">${f.name}</span>
                <span class="font-mono text-slate-400 text-[9px]">${f.top_depth_m}m</span>
              </div>
              <div class="text-[9px] text-slate-400 truncate">${f.lithology}</div>
              ${isCurrentFmt ? '<div class="absolute right-1 top-2 px-1.5 py-0.5 bg-cyan-500 text-black font-extrabold text-[8px] rounded animate-pulse">ACTIVE BIT HERE</div>' : ''}
            </div>
          `;
        });

        // Incidents tags
        let incidentsHtml = '';
        if (track.incidents && track.incidents.length > 0) {
          track.incidents.forEach(inc => {
            incidentsHtml += `
              <div class="p-1.5 rounded bg-red-950/70 border border-red-800 text-[10.5px] mt-1 text-red-200">
                <div class="font-bold flex items-center justify-between">
                  <span>⚠️ ${inc.event_type}</span>
                  <span class="font-mono text-red-400">@ ${inc.depth_m}m</span>
                </div>
                <div class="text-[9.5px] text-slate-300 mt-0.5">${inc.root_cause}</div>
              </div>
            `;
          });
        } else if (isActive) {
          incidentsHtml = `
            <div class="p-2 rounded bg-amber-950/80 border border-amber-700 text-[11px] mt-1 text-amber-200">
              <div class="font-bold">🚨 Projected Loss Hazard Window:</div>
              <div>Depth 3,180 - 3,250m correlates with Well-07 & Well-04 loss zone!</div>
            </div>
          `;
        }

        trackCard.innerHTML = `
          <div>
            <div class="flex items-center justify-between border-b border-dark-700 pb-1.5 mb-2">
              <div>
                <h4 class="font-bold text-xs ${isActive ? 'text-cyan-300' : 'text-white'}">${track.name}</h4>
                <div class="text-[10px] text-slate-400">${isActive ? 'Active Rig-04' : `Offset (${track.distance_km} km)`}</div>
              </div>
              <span class="text-[10px] font-mono px-1.5 py-0.5 rounded ${isActive ? 'bg-cyan-950 text-cyan-400 border border-cyan-800' : 'bg-dark-700 text-slate-300'}">
                TD: ${track.total_depth_m}m
              </span>
            </div>

            <!-- Formation stratigraphic bar visualizer -->
            <div class="space-y-0.5 mb-2">
              ${formationBarsHtml}
            </div>
          </div>

          <!-- Incidents section -->
          <div class="pt-2 border-t border-dark-700/80">
            <span class="text-[10px] text-slate-400 font-bold uppercase tracking-wider block">Historical Events at Depth:</span>
            ${incidentsHtml}
          </div>
        `;

        tracksContainer.appendChild(trackCard);
      });
    }

    // Render formations legend
    const legendContainer = document.getElementById('formations-legend-container');
    if (legendContainer) {
      legendContainer.innerHTML = '';
      data.formations.forEach(f => {
        const item = document.createElement('div');
        item.className = 'p-2 rounded bg-dark-800 border border-dark-700 flex flex-col justify-between';
        item.innerHTML = `
          <div class="flex items-center space-x-1.5 mb-1">
            <span class="w-3 h-3 rounded" style="background: ${f.color}"></span>
            <span class="font-bold text-slate-200 text-[11px] truncate">${f.name}</span>
          </div>
          <div class="text-[10px] text-slate-400 font-mono">${f.top_depth_m}m - ${f.base_depth_m}m</div>
          <div class="text-[9.5px] text-amber-400 mt-1 font-medium">${f.primary_hazard}</div>
        `;
        legendContainer.appendChild(item);
      });
    }

  } catch (err) {
    console.error('Error loading correlation data:', err);
  }
}
