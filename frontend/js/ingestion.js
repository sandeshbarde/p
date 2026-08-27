// Document Ingestion & OCR/NLP Pipeline Studio Controller with SweetAlert

async function triggerSampleIngestion(filename = 'KG-D6-WELL-07-FINAL-WCR.pdf', docType = 'Well Completion Report') {
  const container = document.getElementById('ingestion-stages-container');
  const badge = document.getElementById('pipeline-status-badge');
  const isLight = document.body.classList.contains('light-theme');
  if (!container) return;

  badge.innerText = 'PROCESSING...';
  badge.className = 'text-[10px] font-mono px-2 py-0.5 rounded bg-cyan-950 text-cyan-400 border border-cyan-800 animate-pulse';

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
      icon: 'info',
      title: `OCR & Parsing: ${filename}`
    });
  }

  container.innerHTML = `
    <div class="p-3 rounded bg-black/50 border border-ongc-border text-xs flex items-center space-x-2 text-cyan-400">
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
    data.stages.forEach((stg) => {
      const card = document.createElement('div');
      card.className = 'p-3 rounded-lg bg-black/50 border border-ongc-border space-y-1.5 transition';
      card.innerHTML = `
        <div class="flex items-center justify-between text-xs">
          <div class="flex items-center space-x-2">
            <span class="w-5 h-5 rounded-full bg-emerald-950 text-emerald-400 border border-emerald-700 flex items-center justify-center font-bold text-[10px]">
              ✓
            </span>
            <span class="font-bold">Layer 2 Stage ${stg.stage_num}: ${stg.name}</span>
          </div>
          <span class="text-[10px] font-mono text-cyan-400">${stg.duration_ms} ms</span>
        </div>
        <p class="text-[11px] text-slate-400 pl-7">${stg.details}</p>
      `;
      container.appendChild(card);
    });

    // Add Extracted Entities summary box
    const entities = data.extracted_entities;
    const entityCard = document.createElement('div');
    entityCard.className = 'mt-3 p-3 rounded-lg bg-black/50 border border-cyan-500/50 space-y-2';
    entityCard.innerHTML = `
      <div class="flex items-center justify-between border-b border-ongc-border pb-1.5">
        <span class="text-xs font-bold text-cyan-400 uppercase">NLP Extracted Entities & Indexed Knowledge Node</span>
        <span class="text-[10px] bg-emerald-950 text-emerald-400 px-2 py-0.5 rounded border border-emerald-800">Indexed to Vector & Graph Store</span>
      </div>
      <div class="grid grid-cols-2 gap-2 text-[11px]">
        <div><strong class="text-slate-400">Target Well:</strong> <span>${entities.well_name}</span></div>
        <div><strong class="text-slate-400">Depth Interval:</strong> <span class="text-amber-400 font-mono">${entities.depth_interval}</span></div>
        <div><strong class="text-slate-400">Formation:</strong> <span>${entities.formation}</span></div>
        <div><strong class="text-slate-400">Lithology:</strong> <span>${entities.lithology}</span></div>
      </div>
      <div class="text-[11px] bg-black/40 p-2 rounded border border-ongc-border">
        <strong class="text-red-400 block">Identified Operational Events:</strong>
        <ul class="list-disc pl-4 space-y-0.5 mt-0.5">
          ${entities.key_events.map(k => `<li>${k}</li>`).join('')}
        </ul>
      </div>
    `;
    container.appendChild(entityCard);

    badge.innerText = 'INDEXED & READY';
    badge.className = 'text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800';

    if (window.lucide) lucide.createIcons();

    if (typeof Swal !== 'undefined') {
      const Toast = Swal.mixin({
        toast: true,
        position: 'top-end',
        showConfirmButton: false,
        timer: 3000,
        timerProgressBar: true,
        background: isLight ? '#ffffff' : '#0B1322',
        color: isLight ? '#0f172a' : '#f8fafc'
      });
      Toast.fire({
        icon: 'success',
        title: `Ingestion Complete: ${filename} (Extracted 4 Entities, 1 Graph Node)`
      });
    }

  } catch (err) {
    container.innerHTML = `<div class="p-3 bg-red-950 text-red-300 rounded text-xs">Error in pipeline execution: ${err.message}</div>`;
  }
}
