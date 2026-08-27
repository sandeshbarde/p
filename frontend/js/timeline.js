// Historical Events & Lessons Learned Database Renderer

let allEventsData = [];

async function loadHistoricalEvents() {
  try {
    const res = await fetch('/api/historical-events');
    const data = await res.json();
    allEventsData = data.events || [];
    renderEventsGrid(allEventsData);
    renderDashboardTimeline(allEventsData);
  } catch (err) {
    console.error('Error loading events:', err);
  }
}

function renderDashboardTimeline(events) {
  const container = document.getElementById('timeline-events-container');
  if (!container) return;

  container.innerHTML = '';
  events.forEach(evt => {
    let badgeColor = 'bg-red-950 text-red-400 border-red-800';
    let icon = 'alert-octagon';
    if (evt.severity === 'HIGH') {
      badgeColor = 'bg-amber-950 text-amber-400 border-amber-800';
      icon = 'alert-triangle';
    } else if (evt.severity === 'MEDIUM') {
      badgeColor = 'bg-blue-950 text-blue-400 border-blue-800';
      icon = 'info';
    }

    const div = document.createElement('div');
    div.className = 'p-2 rounded bg-dark-800 border border-dark-700 hover:border-dark-600 transition flex items-start space-x-2.5 text-xs';
    div.innerHTML = `
      <div class="mt-0.5 p-1 rounded ${badgeColor} border shrink-0">
        <i data-lucide="${icon}" class="w-3.5 h-3.5"></i>
      </div>
      <div class="flex-1 min-w-0">
        <div class="flex items-center justify-between">
          <span class="font-bold text-slate-200">${evt.event_type}</span>
          <span class="font-mono text-amber-400 font-bold text-[11px]">@ ${evt.depth_m}m</span>
        </div>
        <div class="text-[10px] text-slate-400 mt-0.5">
          <span>${evt.well_name}</span> &bull; <span>${evt.formation}</span> &bull; <span class="text-red-400 font-bold">${evt.npt_hours} hrs NPT</span>
        </div>
        <div class="text-[10.5px] text-slate-300 mt-1 bg-dark-900/70 p-1.5 rounded border border-dark-700/60">
          <strong class="text-cyan-300">Takeaway:</strong> ${evt.lessons_learned}
        </div>
      </div>
    `;
    container.appendChild(div);
  });

  if (window.lucide) lucide.createIcons();
}

function renderEventsGrid(events) {
  const container = document.getElementById('events-grid-container');
  if (!container) return;

  container.innerHTML = '';
  events.forEach(evt => {
    let badgeClass = 'bg-red-950 text-red-400 border-red-800';
    if (evt.severity === 'HIGH') badgeClass = 'bg-amber-950 text-amber-400 border-amber-800';
    if (evt.severity === 'MEDIUM') badgeClass = 'bg-blue-950 text-blue-400 border-blue-800';

    const card = document.createElement('div');
    card.className = 'bg-dark-900 border border-dark-700 rounded-lg p-3.5 shadow-md flex flex-col justify-between space-y-3';
    card.innerHTML = `
      <div>
        <div class="flex items-center justify-between border-b border-dark-700/80 pb-2 mb-2">
          <div>
            <span class="text-[10px] font-bold font-mono px-1.5 py-0.5 rounded ${badgeClass} border">${evt.severity}</span>
            <h3 class="font-bold text-sm text-white mt-1">${evt.event_type}</h3>
          </div>
          <div class="text-right">
            <span class="text-sm font-mono font-black text-amber-400">@ ${evt.depth_m}m</span>
            <div class="text-[10px] text-slate-400">${evt.date}</div>
          </div>
        </div>

        <div class="space-y-1.5 text-xs text-slate-300">
          <div><strong class="text-slate-400">Well:</strong> ${evt.well_name}</div>
          <div><strong class="text-slate-400">Formation:</strong> ${evt.formation}</div>
          <div><strong class="text-slate-400">NPT Incurred:</strong> <span class="text-red-400 font-bold">${evt.npt_hours} hours</span></div>
          <div class="mt-2 bg-dark-800 p-2 rounded border border-dark-700">
            <div class="text-[10px] text-red-300 font-bold uppercase">Root Cause Analysis:</div>
            <p class="text-[11px] text-slate-300 mt-0.5">${evt.root_cause}</p>
          </div>
        </div>
      </div>

      <div class="pt-2 border-t border-dark-700">
        <div class="text-[10px] text-cyan-400 font-bold uppercase">Applied Mitigation & Lessons Learned:</div>
        <p class="text-[11px] text-slate-200 mt-0.5">${evt.mitigation_action}</p>
        <div class="mt-1 text-[10.5px] text-emerald-400 font-medium">💡 ${evt.lessons_learned}</div>
      </div>
    `;
    container.appendChild(card);
  });
}

function filterEvents(category) {
  if (category === 'ALL') {
    renderEventsGrid(allEventsData);
  } else {
    const filtered = allEventsData.filter(e => e.event_type.toLowerCase().includes(category.toLowerCase()));
    renderEventsGrid(filtered);
  }
}
