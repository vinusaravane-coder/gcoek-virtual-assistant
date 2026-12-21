(function () {
  "use strict";

  const $ = (id) => document.getElementById(id);

  const state = {
    sessionId: null,
    sessionMessages: 0,
    info: null,
    site: null,
  };

  const welcomeHTML = `
        <div id="welcomeDashboard" class="welcome-dashboard">
          <div class="welcome-header">
            <h2>GCOEK AI Counselor</h2>
            <p>Smart Admission & Campus Guidance Virtual Assistant</p>
          </div>

          <!-- Admission Quick Facts Banner -->
          <div class="info-banner">
            <span class="info-banner-icon">📝</span>
            <div class="info-banner-text">
              <h4>GCOEK Centralized Admissions (DTE Code: 6036)</h4>
              <p>Admissions are conducted through CAP Rounds by the State Common Entrance Test Cell, Maharashtra. Our programmes are affiliated with Dr. Babasaheb Ambedkar Technological University (DBATU), Lonere.</p>
            </div>
          </div>

          <!-- Suggested Quick Questions Section -->
          <div>
            <div class="dashboard-section-title">💡 Suggested Quick Questions</div>
            <div class="suggestion-pills">
              <button type="button" class="suggestion-pill" onclick="sendQuickMessage('What is the fee structure for first year B.Tech?')">🏦 B.Tech Fee Structures</button>
              <button type="button" class="suggestion-pill" onclick="sendQuickMessage('What documents are required for admission?')">📂 Required Documents</button>
              <button type="button" class="suggestion-pill" onclick="sendQuickMessage('How can I apply for MahaDBT scholarships?')">🎓 Scholarships & MahaDBT</button>
              <button type="button" class="suggestion-pill" onclick="sendQuickMessage('Tell me about the central library and canteen facilities')">🏫 Campus Facilities</button>
            </div>
          </div>

          <!-- Dynamic Department Explorer Section -->
          <div>
            <div class="dashboard-section-title">🎓 B.Tech Department Explorer</div>
            <div class="dashboard-grid">
              <div class="explorer-card" onclick="sendQuickMessage('Tell me about the Computer Science and Engineering department HOD, intake, and labs')">
                <div>
                  <h3>Computer Science & Engineering</h3>
                  <p>Intake: 60 seats. Focuses on data structures, software engineering, databases, and advanced coding networks.</p>
                </div>
                <div class="card-action">Explore Branch ➔</div>
              </div>
              <div class="explorer-card" onclick="sendQuickMessage('Tell me about the Artificial Intelligence and Data Science department HOD, intake, and labs')">
                <div>
                  <h3>AI & Data Science</h3>
                  <p>Intake: 60 seats. Specializes in neural learning, deep prediction modeling, ML, and Python analytics.</p>
                </div>
                <div class="card-action">Explore Branch ➔</div>
              </div>
              <div class="explorer-card" onclick="sendQuickMessage('Tell me about the Electrical Engineering and ENTC branches at GCOEK')">
                <div>
                  <h3>EE & Electronics (ENTC)</h3>
                  <p>Intake: 60 seats each. Power systems, renewable smart grid energy, wireless networks, and IoT hardware.</p>
                </div>
                <div class="card-action">Explore Branches ➔</div>
              </div>
            </div>
          </div>

          <!-- Dynamic Campus Information Cards -->
          <div>
            <div class="dashboard-section-title">🚀 Campus Highlights & Accomplishments</div>
            <div class="dashboard-grid">
              <div class="explorer-card" onclick="sendQuickMessage('Tell me about GCOEK E-Cell IIT Bombay win and TPO placements')">
                <div>
                  <h3>TPO & IIT E-Cell Triumph</h3>
                  <p>Our GCOEK Entrepreneurship Cell secured <strong>Runner-Up at IIT Bombay NEC 2025</strong>! Direct TPO internship pipelines.</p>
                </div>
                <div class="card-action">View Placements ➔</div>
              </div>
              <div class="explorer-card" onclick="sendQuickMessage('Tell me about the hostel facility and admissions at GCOEK')">
                <div>
                  <h3>Hostels & Campus Community</h3>
                  <p>Subsidized on-campus living, highly active NSS drives, and Gymkhana athletic tournaments.</p>
                </div>
                <div class="card-action">Check Hostels ➔</div>
              </div>
            </div>
          </div>
        </div>
  `;


  async function api(path, opts) {
    opts = opts || {};
    const ctrl = new AbortController();
    const limit = path.indexOf("/api/chat") !== -1 ? 90000 : 25000;
    const timer = setTimeout(() => ctrl.abort(), limit);
    try {
      const r = await fetch(path, {
        ...opts,
        signal: ctrl.signal,
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
          ...(opts.headers || {}),
        },
      });
      const data = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(data.error || r.statusText);
      return data;
    } catch (e) {
      if (e.name === "AbortError") {
        throw new Error("Request timed out — is the server running? Try restarting python web_app.py");
      }
      throw e;
    } finally {
      clearTimeout(timer);
    }
  }

  function toast(msg, isError) {
    const el = $("toast");
    if (!el) {
      console.error("[GCOEK chat]", msg);
      return;
    }
    el.textContent = msg;
    el.hidden = false;
    el.classList.toggle("error", !!isError);
    clearTimeout(toast._t);
    toast._t = setTimeout(() => {
      el.hidden = true;
    }, 4200);
  }

  function loadTheme() {
    const dark = localStorage.getItem("gcoek_theme") === "dark";
    document.body.classList.toggle("theme-dark", dark);
  }

  function loadContrast() {
    const on = localStorage.getItem("gcoek_contrast") === "1";
    document.body.classList.toggle("high-contrast", on);
  }

  function toggleTheme() {
    const next = !document.body.classList.contains("theme-dark");
    document.body.classList.toggle("theme-dark", next);
    localStorage.setItem("gcoek_theme", next ? "dark" : "light");
  }

  function toggleContrast() {
    const next = !document.body.classList.contains("high-contrast");
    document.body.classList.toggle("high-contrast", next);
    localStorage.setItem("gcoek_contrast", next ? "1" : "0");
    toast(next ? "High contrast on" : "High contrast off");
  }

  async function ensureSession() {
    if (state.sessionId) return state.sessionId;
    const saved = sessionStorage.getItem("gcoek_session_id");
    if (saved) {
      state.sessionId = saved;
      return state.sessionId;
    }
    const j = await api("/api/session", { method: "POST", body: "{}" });
    state.sessionId = j.session_id;
    sessionStorage.setItem("gcoek_session_id", state.sessionId);
    return state.sessionId;
  }

  function setThinking(on) {
    const wrap = $("messages");
    if (!wrap) return;
    let row = $("thinkingRow");
    if (on) {
      if (!row) {
        row = document.createElement("div");
        row.id = "thinkingRow";
        row.className = "bubble assistant thinking";
        const contentWrap = document.createElement("div");
        contentWrap.className = "bubble-content";
        contentWrap.textContent = "Thinking…";
        row.appendChild(contentWrap);
        row.dataset.searchText = "thinking";
        wrap.appendChild(row);
      }
      wrap.scrollTop = wrap.scrollHeight;
    } else if (row) {
      row.remove();
    }
  }

  function fillLinkifiedLine(container, line) {
    const re = /(https?:\/\/[^\s<>"']+)/gi;
    let last = 0;
    let m;
    while ((m = re.exec(line)) !== null) {
      if (m.index > last) {
        container.appendChild(document.createTextNode(line.slice(last, m.index)));
      }
      const url = m[1];
      try {
        const u = new URL(url);
        if (u.protocol === "http:" || u.protocol === "https:") {
          const a = document.createElement("a");
          a.href = url;
          a.textContent = url;
          a.rel = "noopener noreferrer";
          a.target = "_blank";
          a.className = "inline-link";
          container.appendChild(a);
        } else {
          container.appendChild(document.createTextNode(url));
        }
      } catch {
        container.appendChild(document.createTextNode(url));
      }
      last = m.index + m[0].length;
    }
    if (last < line.length) {
      container.appendChild(document.createTextNode(line.slice(last)));
    }
  }

  function fillAssistantBody(container, text) {
    if (typeof marked !== 'undefined') {
      container.innerHTML = marked.parse(String(text));
    } else {
      container.innerHTML = "";
      const lines = String(text).split("\n");
      lines.forEach((line, i) => {
        if (i > 0) container.appendChild(document.createElement("br"));
        const span = document.createElement("span");
        fillLinkifiedLine(span, line);
        container.appendChild(span);
      });
    }
  }

  async function sendRating(helpful, source, preview) {
    try {
      await ensureSession();
      await api("/api/rating", {
        method: "POST",
        body: JSON.stringify({
          session_id: state.sessionId,
          helpful: helpful,
          source: source || null,
          reply_preview: (preview || "").slice(0, 200),
        }),
      });
      await refreshMetrics();
    } catch (e) {
      toast(e.message || "Could not save rating", true);
    }
  }

  function appendBubble(role, text, extraMeta, opts) {
    opts = opts || {};
    const wrap = $("messages");
    if (!wrap) return;
    
    // Auto-remove welcoming dashboard when the first user/assistant conversation bubble is created
    const welcome = $("welcomeDashboard");
    if (welcome) welcome.remove();

    const div = document.createElement("div");

    div.className = "bubble " + role;
    const body = text == null ? "" : String(text);
    div.dataset.searchText = body;

    const contentWrap = document.createElement("div");
    contentWrap.className = "bubble-content";
    div.appendChild(contentWrap);

    if (role === "assistant") {
      const textWrap = document.createElement("div");
      textWrap.className = "bubble-text";
      if (opts.linkify === false) textWrap.textContent = body;
      else fillAssistantBody(textWrap, body);
      contentWrap.appendChild(textWrap);

      if (extraMeta) {
        const m = document.createElement("span");
        m.className = "meta";
        m.textContent = extraMeta;
        contentWrap.appendChild(m);
      }

      const act = document.createElement("div");
      act.className = "actions";
      const copy = document.createElement("button");
      copy.type = "button";
      copy.className = "btn ghost";
      copy.textContent = "Copy";
      copy.addEventListener("click", () => navigator.clipboard.writeText(body).then(() => toast("Copied.")));
      act.appendChild(copy);

      if ("speechSynthesis" in window) {
        const speak = document.createElement("button");
        speak.type = "button";
        speak.className = "btn ghost";
        speak.textContent = "Read aloud";
        speak.addEventListener("click", () => {
          window.speechSynthesis.cancel();
          const u = new SpeechSynthesisUtterance(body);
          window.speechSynthesis.speak(u);
        });
        act.appendChild(speak);
      }
      contentWrap.appendChild(act);

      if (opts.showRating) {
        const rate = document.createElement("div");
        rate.className = "rating-row";
        const y = document.createElement("button");
        y.type = "button";
        y.className = "btn ghost rating-btn";
        y.textContent = "Yes";
        const n = document.createElement("button");
        n.type = "button";
        n.className = "btn ghost rating-btn";
        n.textContent = "No";
        y.addEventListener("click", () => { y.disabled=true; n.disabled=true; toast("Thanks."); sendRating(true, opts.source, body); });
        n.addEventListener("click", () => { y.disabled=true; n.disabled=true; toast("Thanks."); sendRating(false, opts.source, body); });
        rate.appendChild(document.createTextNode("Was this helpful? "));
        rate.appendChild(y); rate.appendChild(n);
        contentWrap.appendChild(rate);
      }
    } else {
      contentWrap.textContent = body;
    }
    wrap.appendChild(div);
    wrap.scrollTop = wrap.scrollHeight;
  }

  async function sendMessage(text) {
    const sid = await ensureSession();
    const comp = $("composer");
    if (comp) comp.classList.add("loading");
    setThinking(true);
    try {
      const j = await api("/api/chat", {
        method: "POST",
        body: JSON.stringify({ session_id: sid, message: text }),
      });
      if (j.session_id && j.session_id !== state.sessionId) {
        state.sessionId = j.session_id;
        sessionStorage.setItem("gcoek_session_id", state.sessionId);
      }
      const replyText = j.reply || "Empty reply.";
      appendBubble("assistant", replyText, j.source, { showRating: true, source: j.source });
    } catch (e) {
      toast(e.message || "Request failed", true);
    } finally {
      setThinking(false);
      if (comp) comp.classList.remove("loading");
    }
  }

  async function refreshHealth() {
    const el = $("healthStatus");
    if (!el) return;
    try {
      const h = await api("/api/health");
      el.classList.toggle("ok", h.ok);
      el.classList.toggle("bad", !h.ok);
    } catch {
      el.classList.add("bad");
    }
  }

  async function refreshMetrics() {
    try {
      const m = await api("/api/metrics");
      $("mActive").textContent = String(m.active_sessions ?? "—");
      $("mTotal").textContent = String(m.total_messages ?? "—");
    } catch {}
  }

  async function refreshTopics() {
    try {
      const q = await api("/api/topics");
      const chips = $("topicChips");
      if(chips && q.topics) {
        chips.innerHTML = "";
        q.topics.forEach(t => {
          const b = document.createElement("button");
          b.className = "chip";
          b.textContent = t;
          b.onclick = () => {
             const ta = $("userMessage");
             ta.value = t;
             $("composer").dispatchEvent(new Event("submit", {cancelable: true, bubbles: true}));
          };
          chips.appendChild(b);
        });
      }
    } catch (e) {
      console.warn("Failed to load topics:", e);
    }
  }

  async function refreshFaqs() {
    try {
      const j = await api("/api/faqs");
      const mount = $("faqMount");
      if(mount && j.faqs) {
        mount.innerHTML = "";
        for (const [category, qs] of Object.entries(j.faqs)) {
          const catTitle = document.createElement("div");
          catTitle.style.fontSize = "0.8rem";
          catTitle.style.fontWeight = "bold";
          catTitle.style.color = "var(--text-muted)";
          catTitle.style.marginTop = "0.5rem";
          catTitle.textContent = category;
          mount.appendChild(catTitle);
          
          qs.forEach(item => {
            const b = document.createElement("button");
            b.className = "btn ghost";
            b.style.textAlign = "left";
            b.style.fontSize = "0.85rem";
            b.style.padding = "0.4rem";
            b.style.whiteSpace = "normal";
            b.textContent = item.q;
            b.onclick = () => {
               const ta = $("userMessage");
               ta.value = item.q;
               $("composer").dispatchEvent(new Event("submit", {cancelable: true, bubbles: true}));
            };
            mount.appendChild(b);
          });
        }
      }
    } catch (e) {
      console.warn("Failed to load FAQs:", e);
    }
  }

  function bind(id, ev, fn) {
    const el = $(id);
    if (el) el.addEventListener(ev, fn);
  }

  bind("userMessage", "keydown", (ev) => {
    if (ev.key === "Enter" && !ev.shiftKey) {
      ev.preventDefault();
      const comp = $("composer");
      if (comp) comp.dispatchEvent(new Event("submit", {cancelable: true, bubbles: true}));
    }
  });

  bind("composer", "submit", async (ev) => {
    ev.preventDefault();
    const ta = $("userMessage");
    if (!ta) return;
    const text = ta.value.trim();
    if (!text) return;
    ta.value = "";
    appendBubble("user", text);
    await sendMessage(text);
  });

  bind("btnTheme", "click", toggleTheme);
  bind("btnContrast", "click", toggleContrast);
  bind("btnPrint", "click", () => window.print());

  bind("btnNewSession", "click", async () => {
    const j = await api("/api/session", { method: "POST", body: "{}" });
    state.sessionId = j.session_id;
    sessionStorage.setItem("gcoek_session_id", state.sessionId);
    $("messages").innerHTML = welcomeHTML;
  });

  bind("btnClear", "click", () => {
    $("messages").innerHTML = welcomeHTML;
  });


  bind("btnExport", "click", () => {
    const msgs = Array.from(document.querySelectorAll("#messages .bubble")).map(b => {
      const role = b.classList.contains("user") ? "User" : "Assistant";
      return `${role}: ${b.dataset.searchText}`;
    }).join("\n\n");
    const blob = new Blob([msgs], { type: "text/plain" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "gcoek_transcript.txt";
    a.click();
  });

  bind("btnExportJson", "click", () => {
    const msgs = Array.from(document.querySelectorAll("#messages .bubble")).map(b => ({
      role: b.classList.contains("user") ? "user" : "assistant",
      text: b.dataset.searchText
    }));
    const blob = new Blob([JSON.stringify(msgs, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "gcoek_transcript.json";
    a.click();
  });

  // --- Voice Assistant Feature ---
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  const synth = window.speechSynthesis;
  let recognition = null;
  let isVoiceModeActive = false;
  let currentVoiceLang = 'en-IN'; // Default to English

  if (SpeechRecognition) {
    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.lang = currentVoiceLang; 

    // Handle Language Toggle
    const langBtns = document.querySelectorAll('.lang-btn');
    langBtns.forEach(btn => {
      btn.addEventListener('click', (e) => {
         langBtns.forEach(b => b.classList.remove('active'));
         e.target.classList.add('active');
         currentVoiceLang = e.target.dataset.lang;
         recognition.lang = currentVoiceLang;
         
         // Restart recognition with new language if listening
         if (isVoiceModeActive && !synth.speaking) {
            try { recognition.stop(); } catch(err){}
            setTimeout(() => { try { recognition.start(); } catch(err){} }, 200);
         }
      });
    });

    recognition.onstart = () => {
      if (!isVoiceModeActive) return;
      $('voiceOrb').className = 'voice-orb listening';
      $('voiceStatus').textContent = 'Listening...';
    };

    recognition.onresult = (event) => {
      if (!isVoiceModeActive) return;
      let transcript = '';
      for (let i = event.resultIndex; i < event.results.length; ++i) {
        transcript += event.results[i][0].transcript;
      }
      $('voiceTranscript').textContent = transcript;

      if (event.results[0].isFinal) {
        recognition.stop();
        $('voiceOrb').className = 'voice-orb processing';
        $('voiceStatus').textContent = 'Processing...';
        
        // Populate chat and send
        const ta = $("userMessage");
        if (ta) ta.value = transcript;
        
        // Manually trigger the composer submit but flag it for voice
        appendBubble("user", transcript);
        sendVoiceMessage(transcript);
      }
    };

    recognition.onerror = (event) => {
      if (event.error === 'no-speech') {
        $('voiceStatus').textContent = 'No speech detected...';
        setTimeout(() => {
           if (isVoiceModeActive && !synth.speaking) recognition.start();
        }, 1000);
      } else {
        $('voiceStatus').textContent = 'Error: ' + event.error;
      }
    };

    recognition.onend = () => {
      if (isVoiceModeActive && !synth.speaking && $('voiceStatus').textContent === 'Listening...') {
         // Auto restart if stopped randomly
         try { recognition.start(); } catch(e){}
      }
    };
  }

  async function sendVoiceMessage(text) {
    const sid = await ensureSession();
    try {
      const j = await api("/api/chat", {
        method: "POST",
        body: JSON.stringify({ session_id: sid, message: text }),
      });
      if (j.session_id && j.session_id !== state.sessionId) {
        state.sessionId = j.session_id;
        sessionStorage.setItem("gcoek_session_id", state.sessionId);
      }
      const replyText = j.reply || "Empty reply.";
      appendBubble("assistant", replyText, j.source, { showRating: true, source: j.source });
      
      // Speak the response
      speakResponse(replyText);
    } catch (e) {
      toast(e.message || "Request failed", true);
      $('voiceOrb').className = 'voice-orb';
      $('voiceStatus').textContent = 'Error occurred';
      setTimeout(() => {
        if(isVoiceModeActive) try{recognition.start();}catch(e){}
      }, 2000);
    }
  }

  function stripMarkdown(text) {
    // Basic markdown strip for speech
    return text.replace(/(\*\*|__)(.*?)\1/g, '$2')
               .replace(/(\*|_)(.*?)\1/g, '$2')
               .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
               .replace(/#/g, '')
               .replace(/`/g, '');
  }

  function detectResponseLanguage(text) {
    // If text contains Devanagari characters, default to the currently selected Indian language
    // Otherwise fallback to English
    const devanagariRegex = /[\u0900-\u097F]/;
    if (devanagariRegex.test(text)) {
        return currentVoiceLang === 'en-IN' ? 'hi-IN' : currentVoiceLang; 
    }
    return 'en-IN';
  }

  function speakResponse(text) {
    if (!isVoiceModeActive) return;
    
    synth.cancel(); // Stop any ongoing speech
    $('voiceOrb').className = 'voice-orb speaking';
    $('voiceStatus').textContent = 'Speaking...';
    $('voiceTranscript').textContent = '';

    const cleanText = stripMarkdown(text);
    const utterance = new SpeechSynthesisUtterance(cleanText);
    
    // Auto-detect response language for accurate TTS mapping
    utterance.lang = detectResponseLanguage(cleanText);
    utterance.rate = 1.0;

    utterance.onend = () => {
      if (isVoiceModeActive) {
        $('voiceOrb').className = 'voice-orb';
        $('voiceStatus').textContent = 'Listening...';
        try { recognition.start(); } catch(e){}
      }
    };

    utterance.onerror = () => {
      if (isVoiceModeActive) {
        $('voiceOrb').className = 'voice-orb';
        $('voiceStatus').textContent = 'Listening...';
        try { recognition.start(); } catch(e){}
      }
    };

    synth.speak(utterance);
  }

  bind("btnVoiceMode", "click", () => {
    if (!SpeechRecognition) {
      alert("Your browser does not support Voice Recognition. Please use Chrome or Edge.");
      return;
    }
    isVoiceModeActive = true;
    $('voiceOverlay').classList.remove('hidden');
    $('voiceOrb').className = 'voice-orb';
    $('voiceStatus').textContent = 'Starting...';
    $('voiceTranscript').textContent = '';
    synth.cancel();
    try { recognition.start(); } catch(e){}
  });

  bind("btnCloseVoice", "click", () => {
    isVoiceModeActive = false;
    $('voiceOverlay').classList.add('hidden');
    if (recognition) recognition.stop();
    synth.cancel();
  });

  bind("voiceOrb", "click", () => {
    if (!isVoiceModeActive) return;
    // Manual trigger/interrupt
    synth.cancel();
    try { recognition.stop(); } catch(e){}
    setTimeout(() => {
       try { recognition.start(); } catch(e){}
    }, 200);
  });

  async function bootstrap() {
    loadTheme();
    loadContrast();
    await refreshHealth();
    await refreshMetrics();
    await refreshTopics();
    await refreshFaqs();
  }

  window.sendQuickMessage = function (text) {
    const ta = $("userMessage");
    if (!ta) return;
    ta.value = text;
    const comp = $("composer");
    if (comp) {
      comp.dispatchEvent(new Event("submit", { cancelable: true, bubbles: true }));
    }
  };

  bootstrap();
})();

