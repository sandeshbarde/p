// Document Ingestion & OCR/NLP Pipeline Studio Controller

async function triggerSampleIngestion(filename = 'KG-D6-WELL-07-FINAL-WCR.pdf', docType = 'Well Completion Report') {
  const container = document.getElementById('ingestion-stages-container');
  const badge = document.getElementById('pipeline-status-badge');
  if (!container) return;

  badge.innerText = 'PROCESSING...';
  badge.className = 'text-[10px] font-mono px-2 py-0.5 rounded bg-cyan-950 text-cyan-400 border border-cyan-800 animate-pulse';

  container.innerHTML = `
    <div class="p-3 rounded bg-dark-800 border border-dark-700 text-xs flex items-center space-x-2 text-cyan-300">
      <i data-lucide="loader-2" class="w-4 h-4 animate-spin"></i>
      <span>Executing Ingestion & OCR workflow for <strong>${filename}</strong>...</span>
    </div>
  `;
  if (window.lucide) lucide.createIcons();

  try {
    const res = await fetch('/api/ingest-document', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        filename: filename,
        doc_type: docType,
        raw_text: "Drilling operations penetrated Krishna Sand-B at 3180m. Severe mud loss encountered and sealed using 40bbl LCM pill."
      })
    });
    const data = await res.json();

    // Render step-by-step pipeline execution
    container.innerHTML = '';
    data.stages.forEach((stg, idx) => {
      const card = document.createElement('div');
      card.className = 'p-3 rounded-lg bg-dark-800 border border-dark-700 space-y-1.5 transition';
      card.innerHTML = `
        <div class="flex items-center justify-between text-xs">
          <div class="flex items-center space-x-2">
            <span class="w-5 h-5 rounded-full bg-emerald-950 text-emerald-400 border border-emerald-700 flex items-center justify-center font-bold text-[10px]">
              ✓
            </span>
            <span class="font-bold text-slate-200">Layer 2 Stage ${stg.stage_num}: ${stg.name}</span>
          </div>
          <span class="text-[10px] font-mono text-cyan-400">${stg.duration_ms} ms</span>
        </div>
        <p class="text-[11px] text-slate-300 pl-7">${stg.details}</p>
      `;
      container.appendChild(card);
    });

    // Add Extracted Entities summary box
    const entities = data.extracted_entities;
    const entityCard = document.createElement('div');
    entityCard.className = 'mt-3 p-3 rounded-lg bg-dark-850 border border-cyan-500/50 space-y-2';
    entityCard.innerHTML = `
      <div class="flex items-center justify-between border-b border-dark-700 pb-1.5">
        <span class="text-xs font-bold text-cyan-300 uppercase">NLP Extracted Entities & Indexed Knowledge Node</span>
        <span class="text-[10px] bg-emerald-950 text-emerald-400 px-2 py-0.5 rounded border border-emerald-800">Indexed to Vector & Graph Store</span>
      </div>
      <div class="grid grid-cols-2 gap-2 text-[11px]">
        <div><strong class="text-slate-400">Target Well:</strong> <span class="text-slate-200">${entities.well_name}</span></div>
        <div><strong class="text-slate-400">Depth Interval:</strong> <span class="text-amber-300 font-mono">${entities.depth_interval}</span></div>
        <div><strong class="text-slate-400">Formation:</strong> <span class="text-slate-200">${entities.formation}</span></div>
        <div><strong class="text-slate-400">Lithology:</strong> <span class="text-slate-200">${entities.lithology}</span></div>
      </div>
      <div class="text-[11px] text-slate-300 bg-dark-900 p-2 rounded border border-dark-700">
        <strong class="text-red-300 block">Identified Operational Events:</strong>
        <ul class="list-disc pl-4 space-y-0.5 mt-0.5">
          ${entities.key_events.map(k => `<li>${k}</li>`).join('')}
        </ul>
      </div>
    `;
    container.appendChild(entityCard);

    badge.innerText = 'INDEXED & READY';
    badge.className = 'text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800';

    if (window.lucide) lucide.createIcons();

  } catch (err) {
    container.innerHTML = `<div class="p-3 bg-red-950 text-red-300 rounded text-xs">Error in pipeline execution: ${err.message}</div>`;
  }
}
