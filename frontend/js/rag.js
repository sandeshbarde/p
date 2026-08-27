// AI Semantic Search & RAG Knowledge Engine Controller with Voice Speech Readout & SweetAlert

let currentAIText = "";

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

  const isLight = document.body.classList.contains('light-theme');

  // Show loading spinner
  container.innerHTML = `
    <div class="glass-panel border border-amber-500/40 rounded-xl p-6 text-center space-y-2.5 animate-pulse">
      <div class="inline-block p-3 bg-amber-950/80 rounded-full border border-amber-700 text-amber-400">
        <i data-lucide="sparkles" class="w-6 h-6 animate-spin"></i>
      </div>
      <h3 class="text-sm font-bold font-outfit">Consulting ONGC Knowledge Graph & Gemini AI...</h3>
      <p class="text-xs text-slate-400 font-mono">Embedding query & calculating cosine vector similarity across WCRs, DDRs, and IDT standards</p>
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
    currentAIText = data.ai_synthesis;

    let sourcesHtml = '';
    (data.sources || []).forEach(src => {
      sourcesHtml += `
        <div class="p-3 bg-black/50 rounded-lg border border-ongc-border space-y-1 text-xs">
          <div class="flex items-center justify-between">
            <span class="font-bold text-amber-400 font-outfit">${src.title}</span>
            <span class="text-[10px] font-mono px-2 py-0.5 rounded bg-amber-950 text-amber-400 border border-amber-800 font-bold">
              Similarity: ${(src.score * 100).toFixed(0)}%
            </span>
          </div>
          <div class="text-[10.5px] text-slate-400">Source: ${src.source} (${src.doc_type})</div>
          <p class="text-[11px] mt-1 bg-black/40 p-2 rounded border border-ongc-border/60">"${src.content_snippet}"</p>
        </div>
      `;
    });

    container.innerHTML = `
      <!-- AI Answer Card -->
      <div class="glass-panel border-l-4 border-amber-400 rounded-xl p-4 shadow-xl space-y-3 glass-panel-glow-gold">
        <div class="flex items-center justify-between border-b border-ongc-border pb-2">
          <div class="flex items-center space-x-2">
            <i data-lucide="sparkles" class="w-5 h-5 text-amber-400"></i>
            <h3 class="text-sm font-bold font-outfit">ONGC Cognitive AI Drilling Advisory</h3>
            <span class="text-[9.5px] bg-amber-950 text-amber-300 px-2 py-0.5 rounded-full border border-amber-800 font-mono font-bold">Grounded RAG Output</span>
          </div>
          <div class="flex items-center space-x-1.5">
            <button onclick="speakAIText()" title="Listen to AI Voice Readout" class="p-1.5 rounded-lg bg-black/60 hover:bg-black/90 text-amber-400 border border-amber-500/40 text-xs flex items-center gap-1 shadow">
              <i data-lucide="volume-2" class="w-3.5 h-3.5"></i>
              <span class="hidden sm:inline text-[10px] font-bold">Voice Readout</span>
            </button>
            <button onclick="copyAIText()" title="Copy Answer" class="p-1.5 rounded-lg bg-black/60 hover:bg-black/90 text-slate-300 border border-ongc-border text-xs">
              <i data-lucide="copy" class="w-3.5 h-3.5"></i>
            </button>
          </div>
        </div>
        
        <div class="text-xs leading-relaxed whitespace-pre-line prose max-w-none">
          ${data.ai_synthesis}
        </div>
      </div>

      <!-- Source Citations -->
      <div class="space-y-2">
        <div class="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center gap-1.5 font-outfit">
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

// Browser SpeechSynthesis Voice Readout
function speakAIText() {
  const isLight = document.body.classList.contains('light-theme');
  if (!('speechSynthesis' in window)) {
    if (typeof Swal !== 'undefined') {
      Swal.fire({
        icon: 'warning',
        title: 'Voice Readout Unsupported',
        text: typeof t === 'function' ? t('alert_speech_unsupported') : 'Speech Synthesis not supported by your browser.',
        customClass: { popup: isLight ? 'light-swal' : 'dark-swal' }
      });
    }
    return;
  }

  window.speechSynthesis.cancel();
  const cleanText = currentAIText.replace(/[*#_`>]/g, '');
  const utterance = new SpeechSynthesisUtterance(cleanText);
  
  // Set speech language based on app language
  if (typeof currentLang !== 'undefined' && currentLang === 'hi') {
    utterance.lang = 'hi-IN';
  } else {
    utterance.lang = 'en-IN';
  }

  utterance.rate = 1.0;
  utterance.pitch = 1.0;
  window.speechSynthesis.speak(utterance);

  if (typeof Swal !== 'undefined') {
    const Toast = Swal.mixin({
      toast: true,
      position: 'top-end',
      showConfirmButton: false,
      timer: 2500,
      timerProgressBar: true,
      background: isLight ? '#ffffff' : '#0B1322',
      color: isLight ? '#0f172a' : '#f8fafc'
    });
    Toast.fire({
      icon: 'info',
      title: '🔊 Voice Readout Active'
    });
  }
}

function copyAIText() {
  const isLight = document.body.classList.contains('light-theme');
  if (currentAIText) {
    navigator.clipboard.writeText(currentAIText);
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
        title: typeof t === 'function' ? t('alert_copied_text') : 'AI Advisory copied to clipboard!'
      });
    }
  }
}
