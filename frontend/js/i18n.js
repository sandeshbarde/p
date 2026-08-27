// ONGC eRTMAC-NWIS Internationalization (i18n) Engine (English & Hindi)

const translations = {
  en: {
    // Top Ribbon
    govt_title: "भारत सरकार | Govt. of India",
    ongc_title: "ONGC Maharatna Enterprise",
    sih_badge: "🏆 SIH 2026 Solution Brief",
    rtoc_version: "v2.4 Smart RTOC",
    tagline: "Oil and Natural Gas Corporation Ltd. | KG Deepwater Offshore Asset",
    nearby_wells_ai: "Nearby Wells AI",
    live_stream: "LIVE 10Hz",
    my_location: "📍 My Live Location",
    advisory_btn: "Advisory",
    lang_btn: "Language",
    theme_light: "Light",
    theme_dark: "Dark",
    
    // Scenarios
    sc_mud_loss: "⚠️ Approaching Mud Loss (3,180m)",
    sc_normal: "🟢 Normal Operations",
    sc_gas_kick: "🚨 Gas Kick @ 3,310m",
    sc_stuck_pipe: "🛑 Stuck Pipe @ 3,240m",

    // Navigation Tabs
    tab_cockpit: "1. Live Cockpit",
    tab_map: "2. Live Map & GPS",
    tab_gemini: "3. Gemini AI Chat",
    tab_offset: "4. Offset Geology Logs",
    tab_incidents: "5. Past Incidents",
    tab_ingest: "6. Upload WCR/DDR",
    tab_reports: "7. Shift Handover",

    // Executive Cards
    card1_title: "1. Current Drill Bit Position",
    card1_status: "DRILLING ACTIVE",
    card1_rig: "Rig:",
    card1_rop: "ROP:",
    card2_title: "2. Hazard Predicted Ahead",
    card2_badge: "HIGH RISK (0.82)",
    card2_alert_title: "Severe Mud Loss Horizon (3,180m - 3,250m)",
    card2_alert_desc: "Offset Well ONGC-KG-07-ALOK lost 65 bbl/hr at this exact depth!",
    card2_ecd: "ECD (11.58 ppg) > Frac Limit",
    card2_prob: "Loss Prob: 82%",
    card3_title: "3. Immediate Action Required",
    card3_priority: "PRIORITY 1",
    card3_action: "Reduce Pump Flow to 620 gpm & Spot 40 bbl LCM Pill",
    card3_action_desc: "Keeps ECD below 11.1 ppg to avoid formation breakdown.",
    btn_dispatch: "🚀 Dispatch Mitigation to Rig Floor",

    // Cockpit Map & Telemetry
    map_title: "Interactive Well GIS Map & Live GPS",
    btn_find_gps: "📍 Find My GPS Location",
    btn_center_rig: "Center on Rig",
    legend_active_rig: "Active Rig (Target-09)",
    legend_loss_offset: "Severe Loss Offset",
    legend_you: "📍 You",
    radius_label: "Radius:",
    telemetry_title: "Live Rig Telemetry (10Hz)",
    gauge_rop: "ROP",
    gauge_spp: "Pump Press (SPP)",
    gauge_flow: "Flow Out/In",
    proactive_steps: "Proactive Mitigation Steps",
    auto_generated: "Auto-Generated",

    // Map View Tab
    map_view_heading: "Live GPS Geolocation & Nearby Offset Wells Radar",
    map_view_sub: "Real-time GPS positioning linking your current device coordinates with ONGC KG-DWN-98/2 and Mumbai High offshore rigs.",
    btn_locate_now: "📍 Locate My Live Location Now",
    stat_target_rig: "CURRENT TARGET RIG:",
    stat_rig_coords: "RIG COORDINATES:",
    stat_closest_well: "CLOSEST OFFSET WELL:",
    stat_hazard_level: "OFFSET HAZARD LEVEL:",
    th_well_name: "Well Name",
    th_status: "Status",
    th_total_depth: "Total Depth",
    th_distance: "Distance",
    th_historical_hazard: "Historical Hazard",

    // AI Chat Tab
    ai_title: "Gemini AI Cognitive Drilling Assistant",
    ai_desc: "Ask any technical drilling question in plain English or Hindi. Powered by Google Gemini AI grounded in ONGC Well Completion Reports.",
    ai_badge: "✨ Gemini 2.5 Flash",
    ai_placeholder: "Ask AI: e.g. 'What LCM pill cured the mud loss in Well-07 at 3180m?'...",
    btn_ask: "Ask AI",
    quick_questions: "Quick Questions:",
    qq1: "Mud Loss in Well-07 @ 3180m",
    qq2: "Stuck pipe prevention (Well-11)",
    qq3: "ONGC Mud Window Guidelines",
    qq1_text: "What caused the severe mud loss at 3180m in Well-07 and what mitigation succeeded?",
    qq2_text: "How to prevent differential stuck pipe when drilling Krishna Sand-B horizon?",
    qq3_text: "What is the recommended mud weight and ECD window for Krishna Sand-B?",

    // Stratigraphic Correlation Tab
    corr_title: "Stratigraphic Depth Cross-Correlation",
    corr_desc: "Multi-well stratigraphic cross-section aligning active bit depth with offset formations (Krishna Sand-B, Shales) and historical loss horizons.",

    // Past Incidents Tab
    incidents_title: "Historical Offset Incidents & Lessons Learned",
    incidents_desc: "Traceable historical operational events (Mud Loss, Stuck Pipe, Gas Influx, NPT) from surrounding ONGC blocks.",
    filter_all: "All",
    filter_mud_loss: "Mud Loss",
    filter_stuck_pipe: "Stuck Pipe",
    filter_gas_kick: "Gas Kick",

    // Ingestion Studio Tab
    ingest_title: "Smart WCR/DDR Ingestion Studio",
    ingest_desc: "Upload scanned ONGC WCRs, Daily Drilling Reports (DDRs), and Mud Logs for live OCR extraction, Named Entity Recognition (NER), and knowledge graph ingestion.",
    upload_box_title: "Click to Upload or Run Sample Ingestion",
    upload_box_sub: "Accepts PDF, Scanned Images, DOCX, WITSML, XLS, LAS",
    test_docs: "ONGC Test Documents:",
    btn_ingest_ocr: "Ingest & OCR →",
    pipeline_stepper: "Pipeline Execution Stepper:",

    // Shift Handover Tab
    handover_title: "ONGC Daily Drilling Hazard & Offset Well Shift Advisory Briefing",
    handover_desc: "Official ONGC RTOC Shift Handover Package with offset risk mitigation protocols and signoffs.",
    btn_print: "Print PDF",
    btn_export_json: "Export JSON",

    // Notifications & SweetAlerts
    alert_audio_enabled: "Audio siren alert enabled.",
    alert_audio_muted: "Audio siren alert muted.",
    alert_mitigation_title: "🚀 Mitigation Dispatched!",
    alert_mitigation_text: "Proactive mitigation instructions successfully broadcast to Rig Floor Driller & Toolpusher:",
    alert_mitigation_steps: "1. Mud pump flow throttled to 620 gpm.\n2. 40 bbl cross-linked LCM pill staged in slug pit.\n3. ECD window locked below 11.20 ppg.",
    alert_copied_title: "Copied to Clipboard",
    alert_copied_text: "AI Drilling Advisory copied successfully!",
    alert_geo_denied: "Unable to retrieve location. Please allow browser location access.",
    alert_speech_unsupported: "Speech Synthesis not supported by your browser.",
    alert_theme_switched: "Theme switched successfully!",
    alert_lang_switched: "Language changed to English."
  },

  hi: {
    // Top Ribbon
    govt_title: "भारत सरकार | Govt. of India",
    ongc_title: "ओएनजीसी महारत्न उपक्रम",
    sih_badge: "🏆 एसआईएच 2026 समाधान सारांश",
    rtoc_version: "v2.4 स्मार्ट आरटीओसी",
    tagline: "ऑयल एंड नेचुरल गैस कॉर्पोरेशन लिमिटेड | केजी डीपवाटर अपतटीय क्षेत्र",
    nearby_wells_ai: "समीपस्थ कुआं एआई",
    live_stream: "लाइव 10 हर्ट्ज",
    my_location: "📍 मेरा लाइव स्थान",
    advisory_btn: "सलाहकार",
    lang_btn: "भाषा",
    theme_light: "लाइट",
    theme_dark: "डार्क",

    // Scenarios
    sc_mud_loss: "⚠️ मड लॉस जोन निकट (3,180 मी)",
    sc_normal: "🟢 सामान्य ड्रिलिंग परिचालन",
    sc_gas_kick: "🚨 गैस किक @ 3,310 मी",
    sc_stuck_pipe: "🛑 पाइप अटकने की चेतावनी @ 3,240 मी",

    // Navigation Tabs
    tab_cockpit: "1. लाइव कॉकपिट",
    tab_map: "2. लाइव मैप व जीपीएस",
    tab_gemini: "3. जेमिनी एआई चैट",
    tab_offset: "4. भूगर्भीय लॉग्स",
    tab_incidents: "5. पिछली घटनाएं",
    tab_ingest: "6. डब्ल्यूसीआर/डीडीआर अपलोड",
    tab_reports: "7. शिफ्ट हैंडओवर",

    // Executive Cards
    card1_title: "1. वर्तमान ड्रिल बिट स्थिति",
    card1_status: "ड्रिलिंग सक्रिय",
    card1_rig: "रिग:",
    card1_rop: "आरओपी:",
    card2_title: "2. आगे संभावित खतरा",
    card2_badge: "उच्च जोखिम (0.82)",
    card2_alert_title: "गंभीर मड लॉस स्तर (3,180 मी - 3,250 मी)",
    card2_alert_desc: "समीपस्थ कुआं ONGC-KG-07-ALOK में इसी गहराई पर 65 बैरल/घंटा मड हानि हुई थी!",
    card2_ecd: "ईसीडी (11.58 ppg) > फ्रैक्चर सीमा",
    card2_prob: "हानि संभावना: 82%",
    card3_title: "3. तत्काल आवश्यक कार्रवाई",
    card3_priority: "प्राथमिकता 1",
    card3_action: "पंप प्रवाह 620 gpm तक घटाएं व 40 bbl LCM पिल तैयार रखें",
    card3_action_desc: "फॉर्मेशन टूटने से बचाने के लिए ईसीडी को 11.1 ppg से कम रखता है।",
    btn_dispatch: "🚀 रिग फ्लोर पर शमन प्रोटोकॉल भेजें",

    // Cockpit Map & Telemetry
    map_title: "इंटरएक्टिव जीआईएस मैप व लाइव जीपीएस",
    btn_find_gps: "📍 मेरा जीपीएस स्थान खोजें",
    btn_center_rig: "रिग पर केंद्रित करें",
    legend_active_rig: "सक्रिय रिग (टारगेट-09)",
    legend_loss_offset: "मड लॉस वाला कुआं",
    legend_you: "📍 आपका स्थान",
    radius_label: "दायरा:",
    telemetry_title: "लाइव रिग टेलीमेट्री (10Hz)",
    gauge_rop: "आरओपी (ROP)",
    gauge_spp: "पंप दबाव (SPP)",
    gauge_flow: "फ्लो आउट/इन",
    proactive_steps: "सक्रिय जोखिम निवारण कदम",
    auto_generated: "स्वचालित जनरेटेड",

    // Map View Tab
    map_view_heading: "लाइव जीपीएस स्थिति व समीपस्थ कुओं का रडार",
    map_view_sub: "ओएनजीसी केजी-डीडब्ल्यूएन-98/2 और मुंबई हाई रिग के साथ आपके वर्तमान उपकरण के निर्देशांकों का वास्तविक समय मानचित्रण।",
    btn_locate_now: "📍 मेरा वर्तमान स्थान ट्रैक करें",
    stat_target_rig: "वर्तमान लक्षित रिग:",
    stat_rig_coords: "रिग निर्देशांक:",
    stat_closest_well: "निकटतम समीपस्थ कुआं:",
    stat_hazard_level: "जोखिम स्तर:",
    th_well_name: "कुएं का नाम",
    th_status: "स्थिति",
    th_total_depth: "कुल गहराई",
    th_distance: "दूरी",
    th_historical_hazard: "ऐतिहासिक जोखिम",

    // AI Chat Tab
    ai_title: "जेमिनी एआई संज्ञानात्मक ड्रिलिंग सहायक",
    ai_desc: "ओएनजीसी के वेल कंप्लीशन रिपोर्ट्स पर आधारित गूगल जेमिनी एआई से कोई भी तकनीकी ड्रिलिंग प्रश्न पूछें।",
    ai_badge: "✨ जेमिनी 2.5 फ्लैश",
    ai_placeholder: "एआई से पूछें: उदा. 'कुआं-07 में 3180 मी पर मड लॉस कैसे रोका गया था?'...",
    btn_ask: "पूछें",
    quick_questions: "त्वरित प्रश्न:",
    qq1: "कुआं-07 में मड लॉस @ 3180 मी",
    qq2: "पाइप चिपकने से बचाव (कुआं-11)",
    qq3: "ओएनजीसी मड विंडो दिशानिर्देश",
    qq1_text: "कुआं-07 में 3180 मी पर गंभीर मड लॉस का क्या कारण था और कौन सा उपाय सफल रहा?",
    qq2_text: "कृष्णा सैंड-बी क्षितिज में ड्रिलिंग के दौरान डिफरेंशियल स्टक पाइप को कैसे रोकें?",
    qq3_text: "कृष्णा सैंड-बी के लिए अनुशंसित मड वेट और ईसीडी विंडो क्या है?",

    // Stratigraphic Correlation Tab
    corr_title: "स्ट्रैटिग्राफिक गहराई सहसंबंध (क्रॉस-सेक्शन)",
    corr_desc: "सक्रिय ड्रिल बिट की गहराई को समीपस्थ संरचनाओं (कृष्णा सैंड-बी, शेल्स) और ऐतिहासिक मड लॉस स्तरों के साथ संरेखित करता है।",

    // Past Incidents Tab
    incidents_title: "ऐतिहासिक घटनाएं और सीखे गए सबक",
    incidents_desc: "आस-पास के ओएनजीसी ब्लॉकों से ऐतिहासिक परिचालन घटनाओं (मड लॉस, स्टक पाइप, गैस किक, एनपीटी) का पूरा रिकॉर्ड।",
    filter_all: "सभी",
    filter_mud_loss: "मड लॉस",
    filter_stuck_pipe: "पाइप जाम",
    filter_gas_kick: "गैस किक",

    // Ingestion Studio Tab
    ingest_title: "स्मार्ट डब्ल्यूसीआर/डीडीआर दस्तावेज़ विश्लेषण स्टूडियो",
    ingest_desc: "ओसीआर निष्कर्षण, नेम्ड एंटिटी पहचान (NER) और ज्ञान ग्राफ अनुक्रमण के लिए स्कैन की गई ओएनजीसी रिपोर्ट अपलोड करें।",
    upload_box_title: "अपलोड करने या नमूना चलाने के लिए यहां क्लिक करें",
    upload_box_sub: "पीडीएफ, स्कैन इमेज, डॉक्स, विट्सएमएल, एक्सेल, लास फाइल समर्थित",
    test_docs: "ओएनजीसी परीक्षण दस्तावेज़:",
    btn_ingest_ocr: "विश्लेषण व ओसीआर →",
    pipeline_stepper: "पाइपलाइन निष्पादन चरण:",

    // Shift Handover Tab
    handover_title: "ओएनजीसी दैनिक ड्रिलिंग जोखिम व समीपस्थ कुआं शिफ्ट रिपोर्ट",
    handover_desc: "जोखिम न्यूनीकरण प्रोटोकॉल और डिजिटल हस्ताक्षरों के साथ आधिकारिक ओएनजीसी आरटीओसी शिफ्ट हैंडओवर पैकेज।",
    btn_print: "प्रिंट पीडीएफ",
    btn_export_json: "एक्सपोर्ट जेसन",

    // Notifications & SweetAlerts
    alert_audio_enabled: "ऑडियो सायरन अलर्ट सक्षम किया गया।",
    alert_audio_muted: "ऑडियो सायरन अलर्ट म्यूट किया गया।",
    alert_mitigation_title: "🚀 शमन प्रोटोकॉल भेजा गया!",
    alert_mitigation_text: "सक्रिय जोखिम निवारण निर्देश रिग फ्लोर ड्रिलर और टूलपुशर को सफलतापूर्वक प्रसारित किए गए:",
    alert_mitigation_steps: "1. मड पंप फ्लो घटाकर 620 gpm किया गया।\n2. 40 bbl क्रॉस-लिंक्ड LCM पिल स्लॉग पिट में तैयार।\n3. ईसीडी विंडो 11.20 ppg से नीचे लॉक की गई।",
    alert_copied_title: "क्लिपबोर्ड पर कॉपी किया गया",
    alert_copied_text: "एआई ड्रिलिंग सलाह सफलतापूर्वक कॉपी कर ली गई है!",
    alert_geo_denied: "स्थान प्राप्त करने में असमर्थ। कृपया ब्राउज़र स्थान एक्सेस की अनुमति दें।",
    alert_speech_unsupported: "आपके ब्राउज़र में स्पीच सिंथेसिस समर्थित नहीं है।",
    alert_theme_switched: "थीम सफलतापूर्वक बदली गई!",
    alert_lang_switched: "भाषा हिन्दी में बदल दी गई है।"
  }
};

let currentLang = localStorage.getItem('ongc_lang') || 'en';

function t(key) {
  if (translations[currentLang] && translations[currentLang][key]) {
    return translations[currentLang][key];
  }
  if (translations['en'] && translations['en'][key]) {
    return translations['en'][key];
  }
  return key;
}

function setLanguage(lang) {
  currentLang = lang;
  localStorage.setItem('ongc_lang', lang);
  document.documentElement.lang = lang;
  
  // Update all DOM elements with data-i18n
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (key && translations[lang] && translations[lang][key]) {
      if (el.tagName === 'INPUT' && el.getAttribute('type') === 'text') {
        el.setAttribute('placeholder', translations[lang][key]);
      } else {
        el.innerText = translations[lang][key];
      }
    }
  });

  // Update dynamic scenario selector labels
  const scSelector = document.getElementById('scenario-selector');
  if (scSelector) {
    const opt0 = scSelector.querySelector('option[value="APPROACHING_LOSS_ZONE"]');
    const opt1 = scSelector.querySelector('option[value="NORMAL_DRILLING"]');
    const opt2 = scSelector.querySelector('option[value="GAS_KICK_INFLUX"]');
    const opt3 = scSelector.querySelector('option[value="STUCK_PIPE_WARNING"]');
    if (opt0) opt0.innerText = t('sc_mud_loss');
    if (opt1) opt1.innerText = t('sc_normal');
    if (opt2) opt2.innerText = t('sc_gas_kick');
    if (opt3) opt3.innerText = t('sc_stuck_pipe');
  }

  // Update language toggle UI label
  const langText = document.getElementById('lang-toggle-text');
  if (langText) {
    langText.innerText = lang === 'hi' ? '🇮🇳 हिन्दी' : '🇬🇧 EN';
  }

  if (window.lucide) lucide.createIcons();
}

function toggleLanguage() {
  const nextLang = currentLang === 'en' ? 'hi' : 'en';
  setLanguage(nextLang);
  if (typeof Swal !== 'undefined') {
    const Toast = Swal.mixin({
      toast: true,
      position: 'top-end',
      showConfirmButton: false,
      timer: 2000,
      timerProgressBar: true,
      background: document.body.classList.contains('light-theme') ? '#ffffff' : '#0B1322',
      color: document.body.classList.contains('light-theme') ? '#0f172a' : '#f8fafc'
    });
    Toast.fire({
      icon: 'success',
      title: nextLang === 'hi' ? 'भाषा: हिन्दी' : 'Language: English'
    });
  }
}

// Auto-initialize language on page load
document.addEventListener('DOMContentLoaded', () => {
  setLanguage(currentLang);
});
