// AI Semantic Search & RAG Knowledge Engine Controller

function setQuery(text) {
  const input = document.getElementById('rag-query-input');
  if (input) {
    input.value = text;
    executeRAGSearch();
  }
}

async function executeRAGSearch() {
  const input = document.getElementById('rag-query-input');
  const container = document.getElementById('rag-response-container');
  if (!input || !container) return;

  const query = input.value.trim();
  if (!query) return;

  // Show loading spinner
  container.innerHTML = `
    <div class="bg-dark-900 border border-purple-500/40 rounded-lg p-6 text-center space-y-3 animate-pulse">
      <div class="inline-block p-3 bg-purple-950/80 rounded-full border border-purple-800 text-purple-400">
        <i data-lucide="sparkles" class="w-6 h-6 animate-spin"></i>
      </div>
      <h3 class="text-sm font-bold text-white">Synthesizing Technical Drilling Knowledge...</h3>
      <p class="text-xs text-slate-400">Searching Vector Database across WCRs, DDRs, and Mud Logs with Cosine Similarity</p>
    </div>
  `;
  if (window.lucide) lucide.createIcons();

  try {
    const res = await fetch('/api/semantic-search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, top_k: 3 })
    });
    const data = await res.json();

    // Render Synthesis Box
    let sourcesHtml = '';
    (data.sources || []).forEach(src => {
      sourcesHtml += `
        <div class="p-3 bg-dark-800 rounded-lg border border-dark-700 space-y-1">
          <div class="flex items-center justify-between">
            <span class="text-xs font-bold text-purple-300">${src.title}</span>
            <span class="text-[10px] font-mono px-2 py-0.5 rounded bg-purple-950 text-purple-400 border border-purple-800">
              Match Score: ${(src.score * 100).toFixed(0)}%
            </span>
          </div>
          <div class="text-[10px] text-slate-400">Source: ${src.source} (${src.doc_type})</div>
          <p class="text-[11px] text-slate-300 mt-1 italic bg-dark-900/80 p-2 rounded border border-dark-700/60">"${src.content_snippet}"</p>
        </div>
      `;
    });

    container.innerHTML = `
      <!-- AI Answer Card -->
      <div class="bg-gradient-to-br from-dark-850 via-dark-800 to-purple-950/30 border border-purple-500/60 rounded-lg p-4 shadow-xl space-y-3">
        <div class="flex items-center space-x-2 border-b border-dark-700 pb-2">
          <i data-lucide="sparkles" class="w-5 h-5 text-purple-400"></i>
          <h3 class="text-sm font-bold text-white">AI Technical Drilling Advisory</h3>
          <span class="text-[10px] bg-purple-950 text-purple-300 px-2 py-0.5 rounded-full border border-purple-800 font-mono">Grounded RAG Output</span>
        </div>
        
        <div class="text-xs text-slate-200 leading-relaxed whitespace-pre-line prose prose-invert max-w-none">
          ${data.ai_synthesis}
        </div>
      </div>

      <!-- Source Citations -->
      <div class="space-y-2">
        <div class="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
          <i data-lucide="book-open" class="w-3.5 h-3.5 text-cyan-400"></i> Grounded Source Documents & Offset Incident Citations:
        </div>
        ${sourcesHtml}
      </div>
    `;

    if (window.lucide) lucide.createIcons();

  } catch (err) {
    container.innerHTML = `<div class="p-4 bg-red-950 text-red-300 rounded text-xs">Error executing search: ${err.message}</div>`;
  }
}
