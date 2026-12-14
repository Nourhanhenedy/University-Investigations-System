/* Wadi El-Nile University - Student Investigations System Frontend SPA */
(() => {
  const LOGO = 'data:image/png;base64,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';

  const DEMO_ACCOUNTS = [
    { email: 'sa@nvu.edu.eg', pass: 'Nvu@2026', role: 'sa', name_ar: 'أ. سامي فؤاد', name_en: 'Sami Fouad' },
    { email: 'vd@nvu.edu.eg', pass: 'Nvu@2026', role: 'vd', name_ar: 'د. هاني كمال', name_en: 'Dr. Hani Kamal' },
    { email: 'cm@nvu.edu.eg', pass: 'Nvu@2026', role: 'cm', name_ar: 'د. ياسر عادل', name_en: 'Dr. Yasser Adel' },
    { email: 'dn@nvu.edu.eg', pass: 'Nvu@2026', role: 'dn', name_ar: 'أ.د. طارق المنصوري', name_en: 'Prof. Tarek El-Mansoury' },
    { email: 'admin@nvu.edu.eg', pass: 'Admin@2026', role: 'ad', name_ar: 'م. كريم نبيل', name_en: 'Eng. Karim Nabil' }
  ];

  const state = {
    lang: localStorage.getItem('nvu_lang') || 'ar',
    theme: localStorage.getItem('nvu_theme') || 'auto',
    user: null,
    faculties: [],
    regulations: [],
    currentFaculty: localStorage.getItem('nvu_fac') || 'all',
    view: 'dash',
    selectedCaseId: null,
    selectedStudentId: null,
    caseDetail: null,
    studentProfile: null,
    dashboardData: null,
    casesList: [],
    studentsList: [],
    appealsList: [],
    reportsData: null,
    usersList: [],
    filters: { q: '', classification: '', priority: '' },
    studentQ: '',
    regEditId: null,
    trackResult: null,
    auditVerify: null,
    ephemeralVercel: false,
    pendingEvidenceFiles: [],
    editingCaseId: null,
    returnOpen: false,
    showLoginTracker: false,
    detailTab: 'stages',
    recentActivityRoles: ['ad'],
    caseEditRoles: ['sa', 'vd', 'ad'],
    portalIntegration: { enabled: false, webhook_url: '', api_key: '' },
    bylawsList: [],
    bylawSources: [],
    selectedBylawSource: 'uni_bylaw',
    aiPrediction: null,
    editingUserId: null,
    dictation: { active: false, rec: null },
    recorder: { active: false, mode: '', target: '', stageIdx: null, seconds: 0, timer: null, mr: null, stream: null, chunks: [] },
    backendOffline: false,
    apiError: ''
  };

  const $ = (s) => document.querySelector(s);
  const T = () => window.NVU_I18N[state.lang];
  const esc = (x) => String(x ?? '').replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));

  function applyLocaleAndTheme() {
    const html = document.documentElement;
    html.lang = state.lang;
    html.dir = state.lang === 'ar' ? 'rtl' : 'ltr';
    if (state.theme === 'auto') html.removeAttribute('data-theme');
    else html.setAttribute('data-theme', state.theme);
    document.title = `${T().uniName} | ${T().sysTitle}`;
  }

  function showToast(msg) {
    const el = $('#toast');
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(showToast._tm);
    showToast._tm = setTimeout(() => el.classList.remove('show'), 3200);
  }

  const IS_LIVE_SERVER = ['5500', '5501'].includes(location.port) || location.protocol === 'file:';
  const API_BASE = IS_LIVE_SERVER ? 'http://127.0.0.1:8000' : '';

  function apiUrl(url) {
    return `${API_BASE}${url}`;
  }

  function authedUrl(url) {
    const token = sessionStorage.getItem('nvu_token');
    if (!token) return apiUrl(url);
    const sep = url.includes('?') ? '&' : '?';
    return apiUrl(`${url}${sep}token=${encodeURIComponent(token)}`);
  }

  function fileUrl(fid, download = false) {
    return authedUrl(`/api/files/${fid}${download ? '?download=1' : ''}`);
  }

  async function api(url, opts = {}) {
    const token = sessionStorage.getItem('nvu_token');
    const authHeader = token ? { Authorization: `Bearer ${token}` } : {};
    let res;
    try {
      res = await fetch(apiUrl(url), {
        credentials: IS_LIVE_SERVER ? 'include' : 'same-origin',
        headers: opts.raw
          ? { ...authHeader, ...(opts.headers || {}) }
          : { 'Content-Type': 'application/json', ...authHeader, ...(opts.headers || {}) },
        ...opts
      });
    } catch (_) {
      state.backendOffline = true;
      throw new Error(
        state.lang === 'ar'
          ? 'خادم النظام (Backend) غير متصل على المنفذ 8000 — شغّل START_SERVER.bat أو py run.py'
          : 'Backend server is not running on port 8000 — start START_SERVER.bat or run "py run.py"'
      );
    }
    state.backendOffline = false;
    state.apiError = '';
    if (res.status === 401 && !url.includes('/api/auth/login') && !url.includes('/api/auth/me')) {
      sessionStorage.removeItem('nvu_token');
      state.user = null;
      render();
      const err = new Error('Unauthorized');
      err.status = 401;
      throw err;
    }
    if (!res.ok) {
      let msg = `Error ${res.status}`;
      try {
        const rawText = await res.text();
        try {
          const j = JSON.parse(rawText);
          if (j.detail) msg = j.detail;
        } catch (_) {
          const clean = rawText.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
          if (clean) msg = `Error ${res.status}: ${clean.slice(0, 140)}`;
        }
      } catch (_) {}
      const err = new Error(msg);
      err.status = res.status;
      throw err;
    }
    const ct = res.headers.get('content-type') || '';
    if (ct.includes('application/json')) return res.json();
    return res;
  }

  function formatDate(d) {
    if (!d) return '—';
    try {
      const clean = d.slice(0, 10);
      return new Date(clean + 'T00:00:00').toLocaleDateString(state.lang === 'ar' ? 'ar-EG' : 'en-GB', {
        year: 'numeric', month: 'short', day: 'numeric'
      });
    } catch (_) {
      return d;
    }
  }

  function formatSize(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  }

  function classBadge(cls) {
    const map = {
      confirmed: 'ok',
      pending: 'warn',
      dismissed: 'bad'
    };
    return `<span class="tag ${map[cls] || ''}">${esc(T().classifications[cls] || cls)}</span>`;
  }

  function priorityBadge(p) {
    const map = { urgent: 'bad', high: 'warn', medium: 'acc', low: '' };
    return `<span class="tag ${map[p] || ''}">${esc(T().priorities[p] || p)}</span>`;
  }

  function confBadge(c) {
    const map = { top_secret: 'bad', confidential: 'warn', restricted: 'acc', normal: '' };
    return `<span class="tag ${map[c] || ''}">${esc(T().confidentialities[c] || c)}</span>`;
  }

  function stageStatusBadge(st) {
    const map = { completed: 'ok', in_progress: 'acc', returned: 'warn', rejected: 'bad', pending: '' };
    return `<span class="tag ${map[st] || ''}">${esc(T().stageStatuses[st] || st)}</span>`;
  }

  function vType(c) {
    return state.lang === 'ar' ? c.violation_type_ar : (c.violation_type_en || c.violation_type_ar);
  }

  function uName(u) {
    if (!u) return '';
    return state.lang === 'ar' ? u.full_name_ar : (u.full_name_en || u.full_name_ar);
  }

  function fName(id) {
    const f = state.faculties.find((x) => x.id === id);
    if (!f) return id;
    return state.lang === 'ar' ? f.name_ar : f.name_en;
  }

  async function uploadSingleFile(caseId, file, { stageIndex = null, appealId = null, category = 'evidence' } = {}) {
    if (file.size > 4 * 1024 * 1024) {
      throw new Error(`${file.name}: max 4 MB`);
    }
    const headers = {
      'Content-Type': file.type || 'application/octet-stream',
      'X-Filename': encodeURIComponent(file.name),
      'X-Category': category
    };
    if (stageIndex !== null && stageIndex !== undefined && stageIndex !== '') {
      headers['X-Stage-Index'] = String(stageIndex);
    }
    if (appealId !== null && appealId !== undefined) {
      headers['X-Appeal-Id'] = String(appealId);
    }
    return api(`/api/cases/${caseId}/files`, {
      method: 'POST',
      raw: true,
      headers,
      body: file
    });
  }

  async function startMediaRecording(mode, target, stageIdx = null) {
    if (state.recorder.active) {
      stopMediaRecording();
      return;
    }
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia || typeof MediaRecorder === 'undefined') {
      showToast(state.lang === 'ar' ? 'المتصفح لا يدعم التسجيل المباشر، يمكنك رفع ملف صوت أو فيديو' : 'Recording not supported in this browser');
      return;
    }
    try {
      const constraints = mode === 'video' ? { video: { width: 640, height: 360 }, audio: true } : { audio: true };
      const stream = await navigator.mediaDevices.getUserMedia(constraints);
      const mimeType = mode === 'video'
        ? (MediaRecorder.isTypeSupported('video/webm;codecs=vp8,opus') ? 'video/webm;codecs=vp8,opus' : 'video/webm')
        : (MediaRecorder.isTypeSupported('audio/webm') ? 'audio/webm' : '');
      const opts = mimeType ? { mimeType, bitsPerSecond: mode === 'video' ? 420000 : 64000 } : {};
      const mr = new MediaRecorder(stream, opts);
      const chunks = [];
      mr.ondataavailable = (ev) => {
        if (ev.data && ev.data.size > 0) chunks.push(ev.data);
      };
      mr.onstop = async () => {
        clearInterval(state.recorder.timer);
        stream.getTracks().forEach((tr) => tr.stop());
        const blobType = mr.mimeType || (mode === 'video' ? 'video/webm' : 'audio/webm');
        const ext = blobType.includes('mp4') ? 'mp4' : 'webm';
        const stamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
        const fname = `${mode === 'video' ? 'investigation_video' : 'investigation_audio'}_${stamp}.${ext}`;
        const file = new File([new Blob(chunks, { type: blobType })], fname, { type: blobType });
        const recTarget = state.recorder.target;
        const recStage = state.recorder.stageIdx;
        state.recorder = { active: false, mode: '', target: '', stageIdx: null, seconds: 0, timer: null, mr: null, stream: null, chunks: [] };
        if (recTarget === 'modal') {
          state.pendingEvidenceFiles.push(file);
          renderPendingEvidenceList();
          const bar = $('#modalRecorderBar');
          if (bar) bar.innerHTML = '';
        } else if (state.selectedCaseId) {
          try {
            await uploadSingleFile(state.selectedCaseId, file, {
              stageIndex: recStage,
              category: recStage !== null ? 'stage_doc' : 'evidence'
            });
            await loadViewData();
            showToast(state.lang === 'ar' ? 'تم حفظ التسجيل في المرفقات' : 'Recording saved');
          } catch (err) {
            showToast(err.message);
          }
        }
      };
      state.recorder = { active: true, mode, target, stageIdx, seconds: 0, timer: null, mr, stream, chunks };
      mr.start(500);
      if (target === 'modal') {
        updateModalRecorderBar(stream, mode);
      } else {
        render();
        const vidEl = $('#liveVideoPreview');
        if (vidEl && mode === 'video') {
          vidEl.srcObject = stream;
          vidEl.play().catch(() => {});
        }
      }
      state.recorder.timer = setInterval(() => {
        state.recorder.seconds++;
        const el = $('#recTimerLabel');
        if (el) el.textContent = formatRecTime(state.recorder.seconds);
      }, 1000);
    } catch (err) {
      showToast(err.message || (state.lang === 'ar' ? 'تعذر الوصول للميكروفون أو الكاميرا' : 'Mic/Camera access denied'));
    }
  }

  function formatRecTime(sec) {
    const m = String(Math.floor(sec / 60)).padStart(2, '0');
    const s = String(sec % 60).padStart(2, '0');
    return `${m}:${s}`;
  }

  function stopMediaRecording() {
    if (state.recorder.mr && state.recorder.mr.state !== 'inactive') {
      state.recorder.mr.stop();
    }
  }

  function updateModalRecorderBar(stream, mode) {
    const bar = $('#modalRecorderBar');
    if (!bar) return;
    bar.innerHTML = `
      <div class="file-item" style="margin-top:8px;border-color:var(--bad)">
        <span style="color:var(--bad);font-weight:600">● ${state.lang === 'ar' ? 'جاري التسجيل' : 'Recording'} (${mode}) <b id="recTimerLabel">00:00</b></span>
        <button type="button" class="btn bad sm" id="stopRecBtn">${ico('stop')} ${state.lang === 'ar' ? 'إيقاف وحفظ' : 'Stop & Save'}</button>
      </div>
      ${mode === 'video' ? '<video id="modalLiveVideo" muted playsinline style="width:100%;max-height:180px;border-radius:8px;margin-top:6px;background:#000"></video>' : ''}
    `;
    if (mode === 'video') {
      const v = $('#modalLiveVideo');
      if (v) { v.srcObject = stream; v.play().catch(() => {}); }
    }
  }

  function toggleDescDictation() {
    const btn = $('#dictateDescBtn');
    const ta = $('#fDesc');
    if (!ta) return;
    if (state.dictation.active && state.dictation.rec) {
      state.dictation.rec.stop();
      return;
    }
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
      showToast(state.lang === 'ar' ? 'التعرف الصوتي متاح في Chrome و Edge' : 'Speech recognition requires Chrome or Edge');
      return;
    }
    const rec = new SR();
    rec.lang = state.lang === 'ar' ? 'ar-EG' : 'en-US';
    rec.continuous = true;
    rec.interimResults = true;
    const baseText = ta.value.trim();
    let finalChunk = '';
    rec.onstart = () => {
      state.dictation = { active: true, rec };
      if (btn) {
        btn.classList.add('bad');
        btn.innerHTML = `${ico('stop')} ${state.lang === 'ar' ? 'إيقاف الإملاء' : 'Stop Dictation'}`;
      }
    };
    rec.onresult = (ev) => {
      let interim = '';
      finalChunk = '';
      for (let i = 0; i < ev.results.length; i++) {
        const txt = ev.results[i][0].transcript;
        if (ev.results[i].isFinal) finalChunk += txt + ' ';
        else interim += txt;
      }
      const combined = (finalChunk + interim).trim();
      ta.value = baseText ? `${baseText}\n${combined}` : combined;
    };
    rec.onerror = (ev) => {
      showToast(ev.error || 'Speech error');
    };
    rec.onend = () => {
      state.dictation = { active: false, rec: null };
      if (btn) {
        btn.classList.remove('bad');
        btn.innerHTML = `${ico('mic')} ${state.lang === 'ar' ? 'إملاء صوتي للوصف' : 'Voice Dictation'}`;
      }
    };
    rec.start();
  }

  const ICONS = {
    globe: '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>',
    theme: '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>',
    bell: '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>',
    mic: '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2M12 19v4M8 23h8"/></svg>',
    video: '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="23 7 16 12 23 17 23 7"/><rect x="1" y="5" width="15" height="14" rx="2" ry="2"/></svg>',
    file: '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>',
    clip: '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"/></svg>',
    scale: '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 16l3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1zM2 16l3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1zM7 21h10M12 3v18M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/></svg>',
    stop: '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="6" width="12" height="12" rx="2"/></svg>'
  };
  const ico = (name) => ICONS[name] || '';

  function renderHeader() {
    const t = T();
    const themeLabel = state.theme === 'auto' ? t.themeAuto : (state.theme === 'light' ? t.themeLight : t.themeDark);
    const facSelect = state.user ? `
      <select id="facSelect" aria-label="${esc(t.cases.faculty)}">
        <option value="all" ${state.currentFaculty === 'all' ? 'selected' : ''}>${esc(t.allFaculties)}</option>
        ${state.faculties.map((f) => `<option value="${esc(f.id)}" ${f.id === state.currentFaculty ? 'selected' : ''}>${esc(state.lang === 'ar' ? f.name_ar : f.name_en)}</option>`).join('')}
      </select>
      <button class="hd-btn" id="addFacBtn" type="button">${esc(t.addFaculty)}</button>
    ` : '';

    const userPill = state.user ? `
      <span class="user-pill">
        <strong>${esc(uName(state.user))}</strong>
        <span>(${esc(t.roles[state.user.role] || state.user.role)})</span>
      </span>
      <button class="hd-btn" id="logoutBtn" type="button">${esc(t.logout)}</button>
    ` : '';

    $('#appHeader').innerHTML = `
      <div class="brand">
        <img class="lg" src="${LOGO}" alt="${esc(t.uniName)}">
        <div>
          <h1>${esc(t.uniName)}</h1>
          <small>${esc(t.sysTitle)}</small>
        </div>
      </div>
      <div class="hd-controls">
        ${facSelect}
        <button class="hd-btn" id="langBtn" type="button">${ico('globe')} ${esc(t.langBtn)}</button>
        <button class="hd-btn" id="themeBtn" type="button">${ico('theme')} ${esc(themeLabel)}</button>
        ${userPill}
      </div>
    `;
  }

  function renderNav() {
    if (!state.user) {
      $('#appNav').innerHTML = '';
      return;
    }
    const t = T();
    const tabs = [
      ['dash', t.nav.dash],
      ['cases', t.nav.cases],
      ['students', t.nav.students],
      ['appeals', t.nav.appeals],
      ['regs', t.nav.regs],
      ['trk', t.nav.trk]
    ];
    if (['vd', 'dn', 'ad'].includes(state.user.role)) tabs.splice(5, 0, ['rep', t.nav.rep]);
    if (state.user.role === 'ad') tabs.push(['admin', t.nav.admin]);

    $('#appNav').innerHTML = tabs.map(([k, label]) => {
      const active = state.view === k || (state.view === 'detail' && k === 'cases') || (state.view === 'student_profile' && k === 'students');
      return `<button type="button" class="${active ? 'on' : ''}" data-nav="${k}">${esc(label)}</button>`;
    }).join('');
  }

  function renderLogin() {
    const t = T();
    $('#appMain').innerHTML = `
      <div class="auth-center">
        <div class="auth-card">
          <div class="auth-brand">
            <img src="${LOGO}" alt="${esc(t.uniName)}">
            <h2>${esc(t.login.title)}</h2>
          </div>
          ${state.backendOffline ? `
            <div class="banner" style="background:rgba(217,45,32,.09);border-color:rgba(217,45,32,.35);color:var(--bad);margin-bottom:12px;font-size:13px">
              ${state.lang === 'ar'
                ? 'تنبيه: تم فتح الواجهة عبر Live Server لكن خادم الخلفية (FastAPI) غير يعمل على <code>127.0.0.1:8000</code>. شغّل <b>START_SERVER.bat</b> أو نفّذ <code>py run.py</code> في مجلد المشروع ثم أعد المحاولة.'
                : 'Notice: Live Server opened the UI, but the FastAPI backend is not running on <code>127.0.0.1:8000</code>. Double-click <b>START_SERVER.bat</b> or run <code>py run.py</code> in the project folder, then retry.'}
            </div>
          ` : (state.apiError ? `
            <div class="banner" style="background:rgba(217,45,32,.09);border-color:rgba(217,45,32,.35);color:var(--bad);margin-bottom:12px;font-size:13px">
              ${esc(state.apiError)}
            </div>
          ` : '')}
          <form id="loginForm" class="f">
            <label>${esc(t.login.email)}
              <input id="loginEmail" type="email" required autocomplete="username" placeholder="name@nvu.edu.eg">
            </label>
            <label>${esc(t.login.password)}
              <input id="loginPass" type="password" required autocomplete="current-password" placeholder="••••••••">
            </label>
            <div id="loginErr" class="mut" style="color:var(--bad)"></div>
            <button class="btn" type="submit" style="width:100%">${esc(t.login.submit)}</button>
          </form>
        </div>

        <div class="auth-footer-link">
          <a class="back" id="toggleLoginTrackerBtn">${esc(t.login.trackLink)}</a>
        </div>

        <details class="quick-details">
          <summary>${esc(t.login.quickAccess)}</summary>
          <div class="quick-roles-grid">
            ${DEMO_ACCOUNTS.map((d) => `
              <button type="button" class="role-chip" data-demo-email="${esc(d.email)}" data-demo-pass="${esc(d.pass)}">
                ${esc(t.roles[d.role])}
              </button>
            `).join('')}
          </div>
        </details>

        ${state.showLoginTracker ? `
          <div class="card" style="margin-top:14px">
            <div class="card-head"><h3>${esc(t.trk.title)}</h3></div>
            ${renderTrackBoxHtml()}
          </div>
        ` : ''}
      </div>
    `;
  }

  function renderCaseRow(c) {
    const t = T();
    const stTitle = c.current_stage < 6 && !c.is_dismissed ? t.stages[c.current_stage]?.t : t.classifications[c.classification];
    return `
      <div class="row" data-open-case="${c.id}">
        <div class="g">
          <b>${esc(c.student_name)}</b> <small class="mut">${esc(c.student_id)}</small>
          <span class="tag">${esc(t.subjectTypes?.[c.subject_type || 'student'] || (c.subject_type || 'student'))}</span>
          ${c.repeat_count >= 2 && !c.is_dismissed ? `<span class="tag bad">${c.repeat_count}×</span>` : ''}
          <br>
          <small class="mut">${esc(c.complaint_number)} · ${esc(vType(c))} · ${formatDate(c.incident_date)}</small>
        </div>
        <div class="tags">
          ${c.priority === 'urgent' || c.priority === 'high' ? priorityBadge(c.priority) : ''}
          ${c.overdue ? `<span class="tag bad">${esc(t.cases.overdueTag)}</span>` : ''}
          <span class="tag">${esc(stTitle)}</span>
          ${classBadge(c.classification)}
        </div>
      </div>
    `;
  }

  function renderDashboard() {
    const t = T();
    const d = state.dashboardData;
    if (!d) return `<div class="empty">...</div>`;
    const s = d.stats;
    const maxDist = Math.max(1, ...d.distribution.map((x) => x.count));

    return `
      ${state.ephemeralVercel ? `<div class="banner-warn">${esc(t.dash.ephemeralWarn)}</div>` : ''}
      <div class="stats">
        <div class="stat"><b>${s.total}</b><span>${esc(t.dash.total)}</span></div>
        <div class="stat"><b>${s.today_cases}</b><span>${esc(t.dash.todayCases)}</span></div>
        <div class="stat ${s.my_pending > 0 ? 'urgent' : ''}"><b>${s.my_pending}</b><span>${esc(t.dash.pendingActions)}</span></div>
        <div class="stat"><b>${s.upcoming_sessions}</b><span>${esc(t.dash.upcomingSessions)}</span></div>
        <div class="stat ${s.overdue > 0 ? 'urgent' : ''}"><b>${s.overdue}</b><span>${esc(t.dash.overdue)}</span></div>
      </div>

      ${d.repeat_alerts.length ? `
        <div class="card">
          <div class="card-head"><h3>${esc(t.dash.repeatAlerts)}</h3></div>
          <div class="tags">
            ${d.repeat_alerts.map((r) => `
              <button type="button" class="btn alt sm" data-open-student="${esc(r.student_id)}">
                ${esc(r.student_name)} (${r.count})
              </button>
            `).join('')}
          </div>
        </div>
      ` : ''}

      <div class="dash-grid">
        <div class="card">
          <div class="card-head"><h3>${esc(t.dash.pendingActions)}</h3></div>
          ${d.pending_actions.map((c) => `
            <div class="row" data-open-case="${c.id}">
              <div class="g">
                <b>${esc(c.complaint_number)}</b> · ${esc(c.student_name)}
                <br><small class="mut">${esc(t.stages[c.current_stage]?.t || '')}</small>
              </div>
              <div class="tags">
                ${c.can_act ? `<span class="tag acc">${esc(t.dash.actionRequiredBadge)}</span>` : `<span class="tag">${esc(t.roles[c.required_role] || '')}</span>`}
              </div>
            </div>
          `).join('') || `<div class="empty">${esc(t.dash.noData)}</div>`}
        </div>

        <div class="card">
          <div class="card-head"><h3>${esc(t.dash.todayCases)}</h3></div>
          ${d.today_cases.map(renderCaseRow).join('') || `<div class="empty">${esc(t.dash.noData)}</div>`}
        </div>

        <div class="card">
          <div class="card-head"><h3>${esc(t.dash.upcomingSessions)}</h3></div>
          ${d.upcoming_sessions.map((ss) => `
            <div class="row" data-open-case="${ss.case_id}">
              <div class="g">
                <b>${formatDate(ss.session_date)} ${ss.session_time ? `· ${esc(ss.session_time)}` : ''}</b>
                <br><small class="mut">${esc(ss.complaint_number)} · ${esc(ss.student_name)} — ${esc(ss.topic)}</small>
              </div>
            </div>
          `).join('') || `<div class="empty">${esc(t.dash.noData)}</div>`}
        </div>

        <div class="card">
          <div class="card-head"><h3>${esc(t.dash.caseDistribution)}</h3></div>
          <div class="bars">
            ${d.distribution.map((item) => `
              <div>
                <span>${esc(state.lang === 'ar' ? item.type_ar : item.type_en)}</span>
                <div class="bar-track"><i style="width:${Math.round((item.count / maxDist) * 100)}%"></i></div>
                <b>${item.count}</b>
              </div>
            `).join('') || `<div class="empty">${esc(t.dash.noData)}</div>`}
          </div>
        </div>
      </div>

      ${d.can_view_recent_activities ? `
        <div class="card">
          <div class="card-head"><h3>${esc(t.dash.recentActivities)}</h3></div>
          <div class="log">
            ${d.recent_activities.map((a) => `
              <div class="log-item" ${a.case_id ? `style="cursor:pointer" data-open-case="${a.case_id}"` : ''}>
                <div><b>${esc(a.actor_name)}</b> — ${esc(a.details)}</div>
                <small class="mut">${formatDate(a.created_at)}</small>
              </div>
            `).join('') || `<div class="empty">${esc(t.dash.noData)}</div>`}
          </div>
        </div>
      ` : ''}
    `;
  }

  function renderCasesView() {
    const t = T();
    const canCreate = ['sa', 'vd', 'dn', 'ad'].includes(state.user.role);
    return `
      <div class="bar">
        <input id="caseSearchInput" placeholder="${esc(t.cases.searchPlaceholder)}" value="${esc(state.filters.q)}">
        <select id="caseClassFilter">
          <option value="">${esc(t.cases.allClassifications)}</option>
          ${['pending', 'confirmed', 'dismissed'].map((k) => `<option value="${k}" ${state.filters.classification === k ? 'selected' : ''}>${esc(t.classifications[k])}</option>`).join('')}
        </select>
        <select id="casePrioFilter">
          <option value="">${esc(t.cases.allPriorities)}</option>
          ${['urgent', 'high', 'medium', 'low'].map((k) => `<option value="${k}" ${state.filters.priority === k ? 'selected' : ''}>${esc(t.priorities[k])}</option>`).join('')}
        </select>
        ${canCreate ? `<button class="btn" id="newCaseBtn" type="button">${esc(t.cases.newBtn)}</button>` : ''}
      </div>
      ${state.casesList.map(renderCaseRow).join('') || `<div class="empty">${esc(t.dash.noData)}</div>`}
    `;
  }

  function renderCaseDetail() {
    const d = state.caseDetail;
    if (!d) return `<div class="empty">...</div>`;
    const t = T();
    const c = d.case;
    const locked = Boolean(c.is_closed || c.is_dismissed);
    const canEditCore = ['sa', 'vd', 'ad'].includes(state.user.role) && !locked;
    const canDismiss = ['vd', 'cm', 'dn', 'ad'].includes(state.user.role) && !locked;
    const sugPen = state.lang === 'ar' ? d.suggestion.penalty_ar : d.suggestion.penalty_en;
    const sugArt = state.lang === 'ar' ? d.suggestion.article_ar : d.suggestion.article_en;
    const totalPriors = d.prior.confirmed.length + d.prior.pending.length;

    const tabs = [
      ['stages', t.cases.timelineTitle],
      ['sessions', `${t.cases.sessionsTitle} (${d.sessions.length})`],
      ['files', `${t.cases.evidenceVault} (${d.files.length})`]
    ];
    if (c.is_closed && !c.is_dismissed) tabs.push(['appeal', t.appeals.title]);
    tabs.push(['audit', t.cases.auditTitle]);

    const activeTab = tabs.some(([k]) => k === state.detailTab) ? state.detailTab : 'stages';

    let tabBody = '';
    if (activeTab === 'stages') {
      tabBody = `
        <div class="card">
          <div class="card-head"><h3>${esc(t.cases.legalCard)}</h3></div>
          <div class="grid">
            <label>${esc(t.cases.legalArticle)}
              <input id="artInput" value="${esc(c.legal_article)}" ${locked ? 'disabled' : ''}>
            </label>
            <label>${esc(t.cases.penalty)}
              <input id="penInput" value="${esc(c.penalty)}" ${locked ? 'disabled' : ''}>
            </label>
          </div>
          <p class="mut" style="margin:10px 0 0">
            ${esc(t.cases.suggestedLabel)} <b>${esc(sugPen || '—')}</b> ${sugArt ? `(${esc(sugArt)})` : ''}
            ${!locked && sugPen ? ` · <a class="back noprint" id="applySuggestionBtn">${esc(t.cases.applySuggestion)}</a>` : ''}
            ${!locked ? ` · <button type="button" class="btn alt sm noprint" id="saveLegalBtn">${esc(t.cases.saveEdit)}</button>` : ''}
            ${!locked ? ` · <button type="button" class="btn sm noprint" id="aiPredictBtn">${ico('scale')} ${state.lang === 'ar' ? 'اقتراح العقوبة حسب اللائحة' : 'Suggest Penalty from Bylaws'}</button>` : ''}
          </p>
          ${state.aiPrediction ? `
            <div style="margin-top:12px;padding:12px 14px;border:1px solid var(--acc);border-radius:8px;background:var(--surf-2)">
              <div class="card-head" style="margin-bottom:8px">
                <b>${ico('scale')} ${state.lang === 'ar' ? 'التوصية القانونية المقترحة' : 'Legal Recommendation'}</b>
                <div class="tags">
                  ${state.aiPrediction.decision_ar ? `<span class="tag ok">${esc(state.aiPrediction.decision_ar)}</span>` : ''}
                  <span class="tag acc">${Math.round((state.aiPrediction.confidence || 0.7) * 100)}%</span>
                </div>
              </div>
              ${state.aiPrediction.applicable_law_ar ? `<div style="margin-bottom:4px"><b>${state.lang === 'ar' ? 'المصدر المنطبق:' : 'Applicable Source:'}</b> ${esc(state.aiPrediction.applicable_law_ar)}</div>` : ''}
              <div><b>${esc(t.cases.legalArticle)}:</b> ${esc((state.lang === 'ar' ? state.aiPrediction.article_ar : state.aiPrediction.article_en) || '—')}</div>
              <div style="margin-top:4px"><b>${esc(t.cases.penalty)}:</b> ${esc((state.lang === 'ar' ? state.aiPrediction.penalty_ar : state.aiPrediction.penalty_en) || '—')}</div>
              ${state.aiPrediction.missing_info_ar ? `<div style="margin-top:4px;color:var(--warn)"><b>${state.lang === 'ar' ? 'بيانات مطلوبة:' : 'Missing Info:'}</b> ${esc(state.aiPrediction.missing_info_ar)}</div>` : ''}
              <small class="mut" style="display:block;margin-top:6px">${esc(state.lang === 'ar' ? state.aiPrediction.rationale_ar : state.aiPrediction.rationale_en)}</small>
              ${(state.aiPrediction.citations || []).length ? `
                <div style="margin-top:8px">
                  <small class="mut">${state.lang === 'ar' ? 'المواد المسترجعة:' : 'Retrieved Provisions:'}</small>
                  ${state.aiPrediction.citations.slice(0, 3).map((ct) => `
                    <div style="font-size:12.5px;margin-top:4px;padding:7px 9px;border:1px solid var(--line);border-radius:6px;background:var(--surf)">
                      <b>${esc(ct.law_name_ar || ct.doc_title)}</b> · <span class="tag">${esc(ct.article_ref || ct.doc_title)}</span>
                      <div style="margin-top:3px">${esc(ct.content.slice(0, 190))}${ct.content.length > 190 ? '...' : ''}</div>
                    </div>
                  `).join('')}
                </div>
              ` : ''}
              ${!locked ? `<div style="margin-top:10px"><button type="button" class="btn ok sm" id="applyAiBtn">${state.lang === 'ar' ? 'اعتماد التوصية' : 'Apply Recommendation'}</button></div>` : ''}
            </div>
          ` : ''}
        </div>

        <div class="card">
          <div class="card-head">
            <h3>${esc(t.cases.timelineTitle)}</h3>
            ${canDismiss ? `<button type="button" class="btn bad sm noprint" id="dismissCaseBtn">${esc(t.cases.dismissBtn)}</button>` : ''}
          </div>
          <ul class="timeline">
            ${d.stages.map((st) => {
              const idx = st.stage_index;
              const stMeta = t.stages[idx];
              const isCur = st.status === 'in_progress' && !locked;
              const canAct = isCur && (state.user.role === st.assigned_role || state.user.role === 'ad');
              const stageFiles = d.files.filter((f) => f.stage_index === idx && !f.appeal_id);
              const dotIcon = st.status === 'completed' ? '✓' : st.status === 'rejected' ? '✕' : st.status === 'returned' ? '↩' : (idx + 1);
              return `
                <li class="tl-item ${esc(st.status)}">
                  <div class="tl-rail">
                    <span class="tl-dot">${dotIcon}</span>
                    <span class="tl-line"></span>
                  </div>
                  <div class="tl-body">
                    <div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;align-items:center">
                      <b>${idx + 1}. ${esc(stMeta.t)}</b>
                      ${stageStatusBadge(st.status)}
                    </div>
                    <div class="tl-meta">
                      <span>${esc(t.cases.stageOwner)}: <b>${esc(st.responsible_user_name || stMeta.r)}</b></span>
                      ${st.started_at ? `<span>${esc(t.cases.stageStart)}: ${formatDate(st.started_at)}</span>` : ''}
                      ${st.completed_at ? `<span>${esc(t.cases.stageEnd)}: ${formatDate(st.completed_at)}</span>` : ''}
                      ${isCur ? `<span>${esc(t.cases.stageDue)}: ${formatDate(c.due_date)} ${c.overdue ? `<b style="color:var(--bad)">${esc(t.cases.overdueTag)}</b>` : ''}</span>` : ''}
                    </div>
                    ${st.notes ? `<div style="margin-top:6px;font-size:13.5px">${esc(st.notes)}</div>` : ''}
                    ${st.signature_code ? `
                      <div class="sig-badge">
                        ✓ ${esc(st.responsible_user_name)} · ${formatDate(st.signed_at)}
                      </div>
                    ` : ''}
                    ${stageFiles.length ? `
                      <div style="margin-top:8px">
                        ${stageFiles.map((f) => `
                          <div class="file-item" style="margin-top:4px">
                            <span>${ico('clip')} ${esc(f.filename)} <small class="mut">(${formatSize(f.file_size)})</small></span>
                            <div class="tags noprint">
                              <button type="button" class="btn alt sm" data-preview-file="${f.id}" data-mime="${esc(f.mime_type)}" data-name="${esc(f.filename)}">${esc(t.cases.previewBtn)}</button>
                              <a class="btn alt sm" href="${fileUrl(f.id, true)}">${esc(t.cases.downloadBtn)}</a>
                            </div>
                          </div>
                        `).join('')}
                      </div>
                    ` : ''}
                    ${isCur ? `
                      <div class="stage-actions noprint">
                        <div class="action-row">
                          <label class="btn alt sm" style="cursor:pointer">
                            ${esc(t.cases.uploadStageDoc)}
                            <input type="file" hidden class="stage-file-input" data-stage-idx="${idx}" multiple>
                          </label>
                          <button type="button" class="btn alt sm" data-rec-mode="audio" data-rec-target="stage" data-rec-stage="${idx}">${ico('mic')} ${state.lang === 'ar' ? 'تسجيل صوت' : 'Record Audio'}</button>
                          <button type="button" class="btn alt sm" data-rec-mode="video" data-rec-target="stage" data-rec-stage="${idx}">${ico('video')} ${state.lang === 'ar' ? 'تسجيل فيديو' : 'Record Video'}</button>
                        </div>
                        ${state.recorder.active && state.recorder.target === 'stage' && state.recorder.stageIdx === idx ? `
                          <div class="file-item" style="border-color:var(--bad)">
                            <span style="color:var(--bad);font-weight:600">● ${state.lang === 'ar' ? 'جاري التسجيل' : 'Recording'} <b id="recTimerLabel">${formatRecTime(state.recorder.seconds)}</b></span>
                            <button type="button" class="btn bad sm" id="stopRecBtn">${ico('stop')} ${state.lang === 'ar' ? 'إيقاف وحفظ' : 'Stop & Save'}</button>
                          </div>
                          ${state.recorder.mode === 'video' ? '<video id="liveVideoPreview" muted playsinline style="width:100%;max-height:200px;border-radius:8px;background:#000"></video>' : ''}
                        ` : ''}
                        ${canAct ? `
                          <textarea id="stageNotesInput" rows="2" placeholder="${esc(t.cases.notesPlaceholder)}"></textarea>
                          <div class="action-row">
                            <button type="button" class="btn ok" id="advanceStageBtn">${esc(t.cases.signAndAdvance)}</button>
                            ${idx > 0 ? `<button type="button" class="btn warn" id="toggleReturnBtn">↩ ${esc(t.cases.returnBtn)}</button>` : ''}
                          </div>
                          ${idx > 0 && state.returnOpen ? `
                            <div class="card" style="margin:6px 0 0;padding:10px;background:var(--surf-2)">
                              <div class="f">
                                <label>${esc(t.cases.returnTarget)}
                                  <select id="returnTargetSelect">
                                    ${Array.from({ length: idx }, (_, pi) => `<option value="${pi}">${pi + 1}. ${esc(t.stages[pi].t)}</option>`).join('')}
                                  </select>
                                </label>
                                <input id="returnReasonInput" placeholder="${esc(t.cases.returnReason)}">
                                <button type="button" class="btn warn sm" id="confirmReturnBtn">${esc(t.cases.confirmReturn)}</button>
                              </div>
                            </div>
                          ` : ''}
                        ` : `<div class="mut">${esc(t.cases.roleHint)} <b>${esc(stMeta.r)}</b></div>`}
                      </div>
                    ` : ''}
                  </div>
                </li>
              `;
            }).join('')}
          </ul>
        </div>
      `;
    } else if (activeTab === 'sessions') {
      tabBody = `
        <div class="card">
          <div class="card-head"><h3>${esc(t.cases.sessionsTitle)}</h3></div>
          <p class="mut">${esc(t.cases.committeeLabel)}: <b>${esc(c.committee_members || '—')}</b></p>
          ${d.sessions.map((ss) => `
            <div class="file-item">
              <div>
                <b>${formatDate(ss.session_date)} ${ss.session_time ? `· ${esc(ss.session_time)}` : ''}</b>
                — ${esc(ss.topic)}
                ${ss.location ? `<small class="mut"> · ${esc(ss.location)}</small>` : ''}
                <span class="tag ${ss.status === 'completed' ? 'ok' : ss.status === 'postponed' ? 'warn' : ''}">${esc(ss.status)}</span>
              </div>
              ${!locked && ss.status === 'scheduled' ? `
                <div class="tags noprint">
                  <button type="button" class="btn alt sm" data-sess-status="${ss.id}:completed">${esc(t.cases.markCompleted)}</button>
                  <button type="button" class="btn alt sm" data-sess-status="${ss.id}:postponed">${esc(t.cases.markPostponed)}</button>
                </div>
              ` : ''}
            </div>
          `).join('') || `<div class="mut">${esc(t.dash.noData)}</div>`}
          ${!locked ? `
            <div class="grid noprint" style="margin-top:14px">
              <label>${esc(t.cases.committeeLabel)}<input id="sessCommittee" value="${esc(c.committee_members || '')}"></label>
              <label>${esc(t.cases.sessionDate)}<input type="date" id="sessDate"></label>
              <label>${esc(t.cases.sessionTime)}<input type="time" id="sessTime"></label>
              <label>${esc(t.cases.sessionLoc)}<input id="sessLoc"></label>
              <label>${esc(t.cases.sessionTopic)}<input id="sessTopic"></label>
              <div style="display:flex;align-items:flex-end"><button type="button" class="btn" id="addSessionBtn">${esc(t.cases.addSessionBtn)}</button></div>
            </div>
          ` : ''}
        </div>
      `;
    } else if (activeTab === 'files') {
      tabBody = `
        <div class="card">
          <div class="card-head"><h3>${esc(t.cases.evidenceVault)}</h3></div>
          ${d.files.map((f) => `
            <div class="file-item">
              <div>
                ${ico('clip')} <b>${esc(f.filename)}</b>
                <small class="mut"> · ${formatSize(f.file_size)} · ${esc(f.uploaded_by_name)} · ${formatDate(f.uploaded_at)}</small>
                ${f.stage_index !== null && f.stage_index !== undefined ? `<span class="tag">#${f.stage_index + 1}</span>` : ''}
              </div>
              <div class="tags noprint">
                <button type="button" class="btn alt sm" data-preview-file="${f.id}" data-mime="${esc(f.mime_type)}" data-name="${esc(f.filename)}">${esc(t.cases.previewBtn)}</button>
                <a class="btn alt sm" href="${fileUrl(f.id, true)}">${esc(t.cases.downloadBtn)}</a>
                ${!locked ? `<button type="button" class="btn bad sm" data-del-file="${f.id}">${esc(t.cases.deleteBtn)}</button>` : ''}
              </div>
            </div>
          `).join('') || `<div class="mut">${esc(t.dash.noData)}</div>`}
          ${!locked ? `
            <div class="dropzone noprint" id="caseVaultDrop" style="margin-top:12px">
              <input type="file" id="caseVaultInput" multiple hidden>
              <p style="margin:0">${esc(t.cases.dropHint)}</p>
            </div>
            <div class="action-row noprint" style="margin-top:10px">
              <button type="button" class="btn alt sm" data-rec-mode="audio" data-rec-target="vault">${ico('mic')} ${state.lang === 'ar' ? 'تسجيل صوت التحقيق' : 'Record Audio'}</button>
              <button type="button" class="btn alt sm" data-rec-mode="video" data-rec-target="vault">${ico('video')} ${state.lang === 'ar' ? 'تسجيل فيديو التحقيق' : 'Record Video'}</button>
            </div>
            ${state.recorder.active && state.recorder.target === 'vault' ? `
              <div class="file-item noprint" style="margin-top:8px;border-color:var(--bad)">
                <span style="color:var(--bad);font-weight:600">● ${state.lang === 'ar' ? 'جاري التسجيل' : 'Recording'} <b id="recTimerLabel">${formatRecTime(state.recorder.seconds)}</b></span>
                <button type="button" class="btn bad sm" id="stopRecBtn">${ico('stop')} ${state.lang === 'ar' ? 'إيقاف وحفظ' : 'Stop & Save'}</button>
              </div>
              ${state.recorder.mode === 'video' ? '<video id="liveVideoPreview" muted playsinline style="width:100%;max-height:220px;border-radius:8px;margin-top:6px;background:#000"></video>' : ''}
            ` : ''}
          ` : ''}
        </div>
      `;
    } else if (activeTab === 'appeal') {
      tabBody = renderAppealsSection(c, d.appeals);
    } else if (activeTab === 'audit') {
      tabBody = `
        <div class="card">
          <div class="card-head">
            <h3>${esc(t.cases.auditTitle)}</h3>
            <button type="button" class="btn alt sm noprint" id="verifyAuditBtn">${esc(t.cases.verifyAuditBtn)}</button>
          </div>
          ${state.auditVerify ? `
            <div class="banner-warn" style="border-color:${state.auditVerify.valid ? 'var(--ok)' : 'var(--bad)'}">
              ${state.auditVerify.valid
                ? `✓ ${esc(t.cases.auditValid.replace('{n}', String(state.auditVerify.total_entries)))}`
                : `! ${esc(t.cases.auditBroken.replace('{id}', String(state.auditVerify.broken_at_id)))}`}
            </div>
          ` : ''}
          <div class="log">
            ${d.audit_logs.map((l) => `
              <div class="log-item">
                <div><b>${esc(l.actor_name)}</b> <small class="mut">(${esc(t.roles[l.actor_role] || l.actor_role)})</small> — ${esc(l.details)}</div>
                <small class="mut">${formatDate(l.created_at)}</small>
              </div>
            `).join('')}
          </div>
        </div>
      `;
    }

    return `
      <p class="noprint"><a class="back" data-nav="cases">${esc(t.cases.backToList)}</a></p>

      <div class="card">
        <div class="card-head">
          <h3>${esc(c.complaint_number)} — ${esc(c.student_name)}</h3>
          <div class="tags">
            ${c.priority === 'urgent' || c.priority === 'high' ? priorityBadge(c.priority) : ''}
            ${c.confidentiality !== 'normal' ? confBadge(c.confidentiality) : ''}
            ${classBadge(c.classification)}
            <button class="btn alt sm noprint" id="notifyStudentBtn" type="button">${ico('bell')} ${state.lang === 'ar' ? 'إرسال إشعار للمعني' : 'Notify Subject'}</button>
            ${d.can_edit ? `<button class="btn alt sm noprint" id="editCaseBtn" type="button">${esc(t.cases.editBtn)}</button>` : ''}
            ${state.user.role === 'ad' ? `<button class="btn bad sm noprint" id="deleteCaseBtn" type="button">${esc(t.regs.del)}</button>` : ''}
          </div>
        </div>
        <div class="grid">
          <div><label>${esc(t.cases.studentId)}</label><div class="kv-val"><a class="back" data-open-student="${esc(c.student_id)}">${esc(c.student_id)}</a></div></div>
          <div><label>${state.lang === 'ar' ? 'الصفة / الفئة' : 'Subject Type'}</label><div class="kv-val">${esc(t.subjectTypes?.[c.subject_type || 'student'] || (c.subject_type || 'student'))}</div></div>
          <div><label>${esc(t.cases.level)}</label><div class="kv-val">${esc(t.levels[c.academic_level] || c.academic_level)}</div></div>
          <div><label>${esc(t.cases.faculty)}</label><div class="kv-val">${esc(fName(c.faculty_id))}</div></div>
          <div><label>${esc(t.cases.violationType)}</label><div class="kv-val">${esc(vType(c))}</div></div>
          <div><label>${esc(t.cases.incidentDate)}</label><div class="kv-val">${formatDate(c.incident_date)} ${c.incident_time ? `· ${esc(c.incident_time)}` : ''}</div></div>
          <div><label>${esc(t.cases.location)}</label><div class="kv-val">${esc(c.location || '—')}</div></div>
          <div><label>${esc(t.cases.source)}</label><div class="kv-val">${esc(t.sources[c.complaint_source] || c.complaint_source)}</div></div>
          <div><label>${esc(t.cases.complainant)}</label><div class="kv-val">${esc(c.complainant_name || '—')}</div></div>
          <div><label>${esc(t.cases.witnesses)}</label><div class="kv-val">${esc(c.witnesses || '—')}</div></div>
        </div>
        <div style="margin-top:12px">
          <label class="mut">${esc(t.cases.description)}</label>
          <p style="margin:4px 0 0">${esc(c.description)}</p>
        </div>
        ${totalPriors + 1 >= 2 && !c.is_dismissed ? `<p class="tag bad" style="margin-top:10px">${esc(t.cases.repeatWarn.replace('{n}', String(totalPriors + 1)))}</p>` : ''}
        ${(d.prior.confirmed.length || d.prior.pending.length || d.prior.dismissed.length) ? `
          <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap;align-items:center">
            <span class="tag ok">${esc(t.cases.confirmedPriors)}: ${d.prior.confirmed.length}</span>
            <span class="tag warn">${esc(t.cases.pendingPriors)}: ${d.prior.pending.length}</span>
            <span class="tag">${esc(t.cases.dismissedPriors)}: ${d.prior.dismissed.length}</span>
            <button type="button" class="btn alt sm noprint" data-open-student="${esc(c.student_id)}">${esc(t.students.openProfile)}</button>
          </div>
        ` : ''}
      </div>

      <div class="subtabs noprint">
        ${tabs.map(([k, label]) => `<button type="button" class="subtab ${activeTab === k ? 'on' : ''}" data-detail-tab="${k}">${esc(label)}</button>`).join('')}
      </div>

      ${tabBody}

      <div class="card noprint">
        <div class="action-row">
          <b style="margin-inline-end:6px">${esc(t.cases.printFormsTitle)}:</b>
          <button class="btn alt sm" data-print-doc="summon" type="button">${esc(t.cases.docSummon)}</button>
          <button class="btn alt sm" data-print-doc="minutes" type="button">${esc(t.cases.docMinutes)}</button>
          <button class="btn alt sm" data-print-doc="decision" type="button">${esc(t.cases.docDecision)}</button>
          ${d.appeals.length ? `<button class="btn alt sm" data-print-doc="appeal" type="button">${esc(t.cases.docAppeal)}</button>` : ''}
          <button class="btn sm" onclick="window.print()" type="button">${esc(t.cases.printFull)}</button>
        </div>
      </div>
    `;
  }

  function renderAppealsSection(c, appeals) {
    const t = T();
    const closedBase = (c.closed_at || new Date().toISOString().slice(0, 10)).slice(0, 10);
    const dl = new Date(closedBase + 'T00:00:00');
    dl.setDate(dl.getDate() + 15);
    const deadline = dl.toISOString().slice(0, 10);
    const today = new Date().toISOString().slice(0, 10);
    const canSubmit = today <= deadline || state.user.role === 'ad';

    return `
      <div class="card">
        <div class="card-head"><h3>${esc(t.appeals.title)}</h3></div>
        ${appeals.map((ap) => `
          <div style="border:1px solid var(--line);border-radius:8px;padding:12px;margin-bottom:12px">
            <div class="card-head">
              <b>${esc(ap.appeal_number)}</b>
              <span class="tag ${ap.current_step >= 6 ? 'ok' : 'acc'}">${esc(t.appealSteps[ap.current_step - 1] || ap.status)}</span>
            </div>
            <div class="appeal-stepper">
              ${t.appealSteps.map((label, i) => {
                const stepNo = i + 1;
                const cls = stepNo < ap.current_step || ap.current_step >= 6 ? 'done' : stepNo === ap.current_step ? 'active' : '';
                return `<div class="ap-step ${cls}">${stepNo}. ${esc(label)}</div>`;
              }).join('')}
            </div>
            <div class="grid">
              <div><label>${esc(t.appeals.submittedAt)}</label><div class="kv-val">${formatDate(ap.submitted_at)}</div></div>
              <div><label>${esc(t.appeals.hearingDate)}</label><div class="kv-val">${formatDate(ap.hearing_date)}</div></div>
              <div><label>${esc(t.appeals.reviewer)}</label><div class="kv-val">${esc(ap.reviewer_name || '—')}</div></div>
              <div><label>${esc(t.appeals.outcome)}</label><div class="kv-val">${esc(t.appealOutcomes[ap.decision_outcome] || ap.decision_outcome || '—')}</div></div>
              <div><label>${esc(t.appeals.notifiedAt)}</label><div class="kv-val">${formatDate(ap.notified_at)}</div></div>
              <div><label>${esc(t.appeals.closedAt)}</label><div class="kv-val">${formatDate(ap.closed_at)}</div></div>
            </div>
            <p style="margin:8px 0"><b>${esc(t.appeals.reasons)}:</b> ${esc(ap.reasons)}</p>
            ${ap.result_notes ? `<p style="margin:4px 0"><b>${esc(t.appeals.resultNotes)}:</b> ${esc(ap.result_notes)}</p>` : ''}
            <div style="margin-top:8px">
              <small class="mut">${esc(t.appeals.docs)}:</small>
              ${(ap.files || []).map((f) => `
                <div class="file-item" style="margin-top:4px">
                  <span>${ico('clip')} ${esc(f.filename)} (${formatSize(f.file_size)})</span>
                  <a class="btn alt sm noprint" href="${fileUrl(f.id, true)}">${esc(t.cases.downloadBtn)}</a>
                </div>
              `).join('') || `<span class="mut"> —</span>`}
              <div class="noprint" style="margin-top:6px">
                <label class="btn alt sm" style="cursor:pointer">+ ${esc(t.appeals.docs)}
                  <input type="file" hidden class="appeal-file-input" data-appeal-id="${ap.id}" multiple>
                </label>
              </div>
            </div>
            ${ap.current_step < 6 ? `
              <div class="stage-actions noprint">
                <div class="grid">
                  ${ap.current_step === 1 ? `<label>${esc(t.appeals.hearingDate)}<input type="date" id="apHearing_${ap.id}" value="${esc(ap.hearing_date)}"></label>` : ''}
                  ${ap.current_step <= 2 ? `<label>${esc(t.appeals.reviewer)}<input id="apReviewer_${ap.id}" value="${esc(ap.reviewer_name || uName(state.user))}"></label>` : ''}
                  ${ap.current_step === 3 ? `
                    <label>${esc(t.appeals.outcome)}
                      <select id="apOutcome_${ap.id}">
                        <option value="accepted">${esc(t.appealOutcomes.accepted)}</option>
                        <option value="modified">${esc(t.appealOutcomes.modified)}</option>
                        <option value="rejected">${esc(t.appealOutcomes.rejected)}</option>
                      </select>
                    </label>
                    <label>${esc(t.appeals.resultNotes)}<input id="apNotes_${ap.id}" value="${esc(ap.result_notes)}"></label>
                  ` : ''}
                  ${ap.current_step === 4 ? `<label>${esc(t.appeals.notifiedAt)}<input type="date" id="apNotify_${ap.id}" value="${today}"></label>` : ''}
                </div>
                <div><button type="button" class="btn ok sm" data-adv-appeal="${ap.id}" data-step="${ap.current_step}">${esc(t.appeals.advanceStep)}</button></div>
              </div>
            ` : ''}
          </div>
        `).join('')}

        ${!appeals.length ? (canSubmit ? `
          <p class="mut">${esc(t.appeals.deadlineNote)} <b>${formatDate(deadline)}</b></p>
          <div class="grid noprint">
            <label>${esc(t.appeals.reasons)}<input id="newAppealReasons"></label>
            <label>${esc(t.appeals.hearingDate)}<input type="date" id="newAppealHearing"></label>
            <div style="display:flex;align-items:flex-end"><button type="button" class="btn" id="submitAppealBtn">${esc(t.appeals.submitNew)}</button></div>
          </div>
        ` : `<p class="mut">${esc(t.appeals.deadlineExpired)} ${formatDate(deadline)}</p>`) : ''}
      </div>
    `;
  }

  function renderStudentsView() {
    const t = T();
    return `
      <div class="bar">
        <input id="studentSearchInput" placeholder="${esc(t.students.searchPlaceholder)}" value="${esc(state.studentQ)}">
      </div>
      ${state.studentsList.map((s) => `
        <div class="row" data-open-student="${esc(s.student_id)}">
          <div class="g">
            <b>${esc(s.student_name)}</b> <small class="mut">${esc(s.student_id)}</small> <span class="tag">${esc(t.subjectTypes?.[s.subject_type || 'student'] || '')}</span>
            <br><small class="mut">${esc(state.lang === 'ar' ? s.faculty_ar : s.faculty_en)} · ${esc(t.levels[s.academic_level] || s.academic_level)}</small>
          </div>
          <div class="tags">
            <span class="tag ok">${esc(t.cases.confirmedPriors)}: ${s.confirmed_count}</span>
            <span class="tag warn">${esc(t.cases.pendingPriors)}: ${s.pending_count}</span>
            <span class="tag">${esc(t.cases.dismissedPriors)}: ${s.dismissed_count}</span>
            ${s.appeals_count ? `<span class="tag acc">${esc(t.nav.appeals)}: ${s.appeals_count}</span>` : ''}
          </div>
        </div>
      `).join('') || `<div class="empty">${esc(t.dash.noData)}</div>`}
    `;
  }

  function renderStudentProfile() {
    const d = state.studentProfile;
    if (!d) return `<div class="empty">...</div>`;
    const t = T();
    const p = d.profile;
    return `
      <p class="noprint"><a class="back" data-nav="students">${esc(t.students.backToRegistry)}</a></p>
      <div class="card">
        <div class="card-head"><h3>${esc(t.students.profileTitle)}</h3></div>
        <div class="grid">
          <div><label>${esc(t.cases.studentName)}</label><div class="kv-val">${esc(p.student_name)}</div></div>
          <div><label>${esc(t.cases.studentId)}</label><div class="kv-val">${esc(p.student_id)}</div></div>
          <div><label>${state.lang === 'ar' ? 'الصفة / الفئة' : 'Subject Type'}</label><div class="kv-val">${esc(t.subjectTypes?.[p.subject_type || 'student'] || (p.subject_type || 'student'))}</div></div>
          <div><label>${esc(t.cases.faculty)}</label><div class="kv-val">${esc(state.lang === 'ar' ? p.faculty_ar : p.faculty_en)}</div></div>
          <div><label>${esc(t.cases.level)}</label><div class="kv-val">${esc(t.levels[p.academic_level] || p.academic_level)}</div></div>
        </div>
      </div>

      <div class="card">
        <div class="card-head"><h3>${esc(t.students.confirmedSection)}</h3><span class="tag ok">${d.confirmed_violations.length}</span></div>
        ${d.confirmed_violations.map(renderCaseRow).join('') || `<div class="empty">${esc(t.dash.noData)}</div>`}
      </div>

      <div class="card">
        <div class="card-head"><h3>${esc(t.students.pendingSection)}</h3><span class="tag warn">${d.pending_cases.length}</span></div>
        ${d.pending_cases.map(renderCaseRow).join('') || `<div class="empty">${esc(t.dash.noData)}</div>`}
      </div>

      <div class="card">
        <div class="card-head"><h3>${esc(t.students.dismissedSection)}</h3><span class="tag">${d.dismissed_cases.length}</span></div>
        ${d.dismissed_cases.map(renderCaseRow).join('') || `<div class="empty">${esc(t.dash.noData)}</div>`}
      </div>

      <div class="dash-grid">
        <div class="card">
          <div class="card-head"><h3>${esc(t.students.decisionsSection)}</h3></div>
          ${d.previous_decisions.map((dec) => `
            <div class="row" data-open-case="${dec.case_id}">
              <div class="g">
                <b>${esc(dec.complaint_number)}</b> — ${esc(state.lang === 'ar' ? dec.violation_type_ar : dec.violation_type_en)}
                <br><small class="mut">${esc(dec.legal_article)} · ${formatDate(dec.closed_at)}</small>
              </div>
              <span class="tag ok">${esc(dec.penalty || '—')}</span>
            </div>
          `).join('') || `<div class="empty">${esc(t.dash.noData)}</div>`}
        </div>

        <div class="card">
          <div class="card-head"><h3>${esc(t.students.appealsSection)}</h3></div>
          ${d.appeals.map((ap) => `
            <div class="row" data-open-case="${ap.case_id}">
              <div class="g">
                <b>${esc(ap.appeal_number)}</b> (${esc(ap.complaint_number)})
                <br><small class="mut">${formatDate(ap.submitted_at)} — ${esc(ap.reasons)}</small>
              </div>
              <span class="tag acc">${esc(t.appealSteps[ap.current_step - 1] || ap.status)}</span>
            </div>
          `).join('') || `<div class="empty">${esc(t.dash.noData)}</div>`}
        </div>
      </div>

      <div class="card">
        <div class="card-head"><h3>${esc(t.students.timelineSection)}</h3></div>
        <div class="log">
          ${d.timeline.map((ev) => `
            <div class="log-item" style="cursor:pointer" data-open-case="${ev.case_id}">
              <div><b>${formatDate(ev.date)}</b> — [${esc(ev.ref)}] ${esc(state.lang === 'ar' ? ev.title_ar : ev.title_en)}</div>
              <span class="tag">${esc(ev.kind)}</span>
            </div>
          `).join('') || `<div class="empty">${esc(t.dash.noData)}</div>`}
        </div>
      </div>
    `;
  }

  function renderAppealsListView() {
    const t = T();
    return `
      <div class="card">
        <div class="card-head"><h3>${esc(t.appeals.title)}</h3></div>
        ${state.appealsList.map((ap) => `
          <div class="row" data-open-case="${ap.case_id}">
            <div class="g">
              <b>${esc(ap.appeal_number)}</b> — ${esc(ap.student_name)} <small class="mut">(${esc(ap.complaint_number)})</small>
              <br><small class="mut">${formatDate(ap.submitted_at)} · ${esc(ap.reasons)}</small>
            </div>
            <div class="tags">
              <span class="tag ${ap.current_step >= 6 ? 'ok' : 'acc'}">${ap.current_step}/6 · ${esc(t.appealSteps[ap.current_step - 1] || ap.status)}</span>
            </div>
          </div>
        `).join('') || `<div class="empty">${esc(t.dash.noData)}</div>`}
      </div>
    `;
  }

  function renderRegsView() {
    const t = T();
    const canEdit = ['ad', 'vd', 'dn'].includes(state.user.role);
    if (state.regEditId !== null) {
      const r = state.regulations.find((x) => x.id === state.regEditId) || {
        type_ar: '', type_en: '', article_ar: '', article_en: '', text_ar: '', text_en: '',
        penalty_ar: '', penalty_en: '', repeat_penalty_ar: '', repeat_penalty_en: ''
      };
      return `
        <div class="card f">
          <div class="card-head"><h3>${state.regEditId < 0 ? esc(t.regs.addBtn) : esc(t.regs.edit)}</h3></div>
          <div class="grid">
            <label>${esc(t.regs.typeAr)}<input id="regTypeAr" value="${esc(r.type_ar)}"></label>
            <label>${esc(t.regs.typeEn)}<input id="regTypeEn" value="${esc(r.type_en)}"></label>
            <label>${esc(t.regs.artAr)}<input id="regArtAr" value="${esc(r.article_ar)}"></label>
            <label>${esc(t.regs.artEn)}<input id="regArtEn" value="${esc(r.article_en)}"></label>
            <label>${esc(t.regs.penAr)}<input id="regPenAr" value="${esc(r.penalty_ar)}"></label>
            <label>${esc(t.regs.penEn)}<input id="regPenEn" value="${esc(r.penalty_en)}"></label>
            <label>${esc(t.regs.repAr)}<input id="regRepAr" value="${esc(r.repeat_penalty_ar)}"></label>
            <label>${esc(t.regs.repEn)}<input id="regRepEn" value="${esc(r.repeat_penalty_en)}"></label>
          </div>
          <label>${esc(t.regs.txtAr)}<textarea id="regTxtAr" rows="3">${esc(r.text_ar)}</textarea></label>
          <label>${esc(t.regs.txtEn)}<textarea id="regTxtEn" rows="3">${esc(r.text_en)}</textarea></label>
          <div class="action-row">
            <button type="button" class="btn" id="saveRegBtn">${esc(t.regs.save)}</button>
            <button type="button" class="btn alt" id="cancelRegBtn">${esc(t.cases.cancel)}</button>
          </div>
        </div>
      `;
    }

    const srcName = (sid) => {
      const s = state.bylawSources.find((x) => x.id === sid);
      return s ? (state.lang === 'ar' ? s.name_ar : s.name_en) : sid;
    };
    return `
      <div class="bar">
        <span class="mut" style="flex:1">${esc(t.regs.title)}</span>
        ${canEdit ? `
          <select id="bylawSourceSelect" style="max-width:340px">
            ${state.bylawSources.map((s) => `<option value="${esc(s.id)}" ${state.selectedBylawSource === s.id ? 'selected' : ''}>${esc(state.lang === 'ar' ? s.name_ar : s.name_en)}</option>`).join('')}
          </select>
          <label class="btn alt" style="cursor:pointer">
            ${ico('file')} ${state.lang === 'ar' ? 'رفع ملف اللائحة / القانون' : 'Upload Legal Document'}
            <input type="file" id="uploadBylawInput" accept=".pdf,.docx,.txt,.md" hidden>
          </label>
          <button type="button" class="btn" id="newRegBtn">${esc(t.regs.addBtn)}</button>
        ` : ''}
      </div>
      ${state.bylawsList.length ? `
        <div class="card">
          <div class="card-head"><h3>${state.lang === 'ar' ? 'المصادر القانونية واللوائح المرفوعة' : 'Uploaded Legal Sources & Bylaws'}</h3></div>
          ${state.bylawsList.map((b) => `
            <div class="file-item">
              <div>
                ${ico('file')} <b>${esc(b.title)}</b>
                <span class="tag">${esc(srcName(b.source_id || 'uni_bylaw'))}</span>
                <small class="mut"> · ${formatSize(b.file_size)} · ${b.chunk_count} ${state.lang === 'ar' ? 'مادة/فقرة' : 'chunks'}</small>
              </div>
              ${canEdit ? `<button type="button" class="btn bad sm" data-del-bylaw="${b.id}">${esc(t.regs.del)}</button>` : ''}
            </div>
          `).join('')}
        </div>
      ` : ''}
      ${state.regulations.map((r) => `
        <div class="card">
          <div class="card-head">
            <h3>${esc(state.lang === 'ar' ? r.type_ar : r.type_en)}</h3>
            <span class="tag">${esc(state.lang === 'ar' ? r.article_ar : (r.article_en || r.article_ar)) || '—'}</span>
          </div>
          <p>${esc(state.lang === 'ar' ? r.text_ar : (r.text_en || r.text_ar)) || '—'}</p>
          <p class="mut">
            ${esc(t.regs.firstPenalty)}: <b>${esc(state.lang === 'ar' ? r.penalty_ar : (r.penalty_en || r.penalty_ar))}</b>
            · ${esc(t.regs.repeatPenalty)}: <b>${esc(state.lang === 'ar' ? r.repeat_penalty_ar : (r.repeat_penalty_en || r.repeat_penalty_ar))}</b>
          </p>
          ${canEdit ? `
            <div class="action-row">
              <button type="button" class="btn alt sm" data-edit-reg="${r.id}">${esc(t.regs.edit)}</button>
              <button type="button" class="btn bad sm" data-del-reg="${r.id}">${esc(t.regs.del)}</button>
            </div>
          ` : ''}
        </div>
      `).join('')}
    `;
  }

  function renderReportsView() {
    const t = T();
    const d = state.reportsData;
    if (!d) return `<div class="empty">...</div>`;
    const barCard = (title, items, mapFn = (x) => x) => {
      const mx = Math.max(1, ...items.map((x) => x.count));
      return `
        <div class="card">
          <div class="card-head"><h3>${esc(title)}</h3></div>
          <div class="bars">
            ${items.map((x) => `
              <div>
                <span>${esc(mapFn(x.label))}</span>
                <div class="bar-track"><i style="width:${Math.round((x.count / mx) * 100)}%"></i></div>
                <b>${x.count}</b>
              </div>
            `).join('') || `<div class="mut">${esc(t.dash.noData)}</div>`}
          </div>
        </div>
      `;
    };
    return `
      <div class="bar">
        <span class="mut" style="flex:1">${esc(t.rep.subtitle)}</span>
        <a class="btn alt" href="${authedUrl(`/api/reports/export?faculty_id=${encodeURIComponent(state.currentFaculty)}`)}">${esc(t.rep.exportCsv)}</a>
      </div>
      <div class="dash-grid">
        ${barCard(t.rep.byFaculty, state.lang === 'ar' ? d.by_faculty : d.by_faculty_en)}
        ${barCard(t.rep.byType, state.lang === 'ar' ? d.by_type : d.by_type_en)}
        ${barCard(t.rep.byClass, d.by_classification, (k) => t.classifications[k] || k)}
        ${barCard(t.rep.byLevel, d.by_level, (k) => t.levels[k] || k)}
        ${barCard(t.rep.byPriority, d.by_priority, (k) => t.priorities[k] || k)}
      </div>
    `;
  }

  function renderTrackBoxHtml() {
    const t = T();
    const tr = state.trackResult;
    let resHtml = '';
    if (tr) {
      if (!tr.found) {
        resHtml = `<p class="tag bad" style="margin-top:10px">${esc(t.trk.notFound)}</p>`;
      } else {
        const stName = tr.current_stage < 6 && tr.classification === 'pending'
          ? t.stages[tr.current_stage]?.t
          : t.classifications[tr.classification];
        resHtml = `
          <div style="margin-top:12px;padding:12px;border:1px solid var(--line);border-radius:8px;background:var(--surf-2)">
            <div><b>${esc(t.trk.statusLabel)}</b> ${classBadge(tr.classification)}</div>
            <div style="margin-top:6px"><b>${esc(t.trk.stageLabel)}</b> ${esc(stName)}</div>
            ${tr.appeal ? `<div style="margin-top:6px"><b>${esc(t.trk.appealLabel)}</b> ${esc(tr.appeal.appeal_number)} — ${esc(t.appealSteps[tr.appeal.current_step - 1] || tr.appeal.status)}</div>` : ''}
          </div>
        `;
      }
    }
    return `
      <p class="mut">${esc(t.trk.desc)}</p>
      <div class="grid">
        <label>${esc(t.cases.complaintNumber)}<input id="trkRef" placeholder="${esc(t.trk.refPlaceholder)}"></label>
        <label>${esc(t.cases.studentId)}<input id="trkSid" placeholder="20230145"></label>
        <div style="display:flex;align-items:flex-end"><button type="button" class="btn" id="trackSubmitBtn">${esc(t.trk.btn)}</button></div>
      </div>
      ${resHtml}
    `;
  }

  function renderTrackView() {
    const t = T();
    return `<div class="card"><div class="card-head"><h3>${esc(t.trk.title)}</h3></div>${renderTrackBoxHtml()}</div>`;
  }

  function renderAdminView() {
    const t = T();
    return `
      <div class="card">
        <div class="card-head"><h3>${esc(t.admin.recentVisTitle)}</h3></div>
        <div class="tags" style="gap:14px">
          ${Object.entries(t.roles).map(([k, label]) => `
            <label style="display:inline-flex;align-items:center;gap:6px;cursor:pointer">
              <input type="checkbox" class="recent-role-cb" value="${esc(k)}" ${state.recentActivityRoles.includes(k) ? 'checked' : ''}>
              <span>${esc(label)}</span>
            </label>
          `).join('')}
        </div>
        <div style="margin-top:12px">
          <button type="button" class="btn sm" id="saveRecentRolesBtn">${esc(t.admin.saveVis)}</button>
        </div>
      </div>

      <div class="card">
        <div class="card-head"><h3>${state.lang === 'ar' ? 'صلاحية تعديل الشكاوى (بما فيها المحفوظة)' : 'Case Edit Permissions'}</h3></div>
        <div class="tags" style="gap:14px">
          ${Object.entries(t.roles).map(([k, label]) => `
            <label style="display:inline-flex;align-items:center;gap:6px;cursor:pointer">
              <input type="checkbox" class="case-edit-role-cb" value="${esc(k)}" ${state.caseEditRoles.includes(k) ? 'checked' : ''} ${k === 'ad' ? 'disabled' : ''}>
              <span>${esc(label)}</span>
            </label>
          `).join('')}
        </div>
        <div style="margin-top:12px">
          <button type="button" class="btn sm" id="saveCaseEditRolesBtn">${esc(t.admin.saveVis)}</button>
        </div>
      </div>

      <div class="card">
        <div class="card-head"><h3>${state.lang === 'ar' ? 'ربط إشعارات منصة الجامعة' : 'University Portal Notifications'}</h3></div>
        <div class="grid">
          <label>${state.lang === 'ar' ? 'رابط Webhook للمنصة الرئيسية' : 'Portal Webhook URL'}
            <input id="piWebhook" placeholder="https://portal.nvu.edu.eg/api/notifications" value="${esc(state.portalIntegration.webhook_url || '')}">
          </label>
          <label>${state.lang === 'ar' ? 'مفتاح الربط (API Key)' : 'Integration API Key'}
            <input id="piKey" value="${esc(state.portalIntegration.api_key || '')}">
          </label>
        </div>
        <div class="action-row" style="margin-top:10px">
          <label style="display:inline-flex;align-items:center;gap:6px;cursor:pointer">
            <input type="checkbox" id="piEnabled" ${state.portalIntegration.enabled ? 'checked' : ''}>
            <span>${state.lang === 'ar' ? 'تفعيل الإرسال التلقائي' : 'Enable Auto-Push'}</span>
          </label>
          <button type="button" class="btn sm" id="savePortalIntBtn">${esc(t.cases.saveEdit)}</button>
        </div>
        <small class="mut" style="display:block;margin-top:8px">Pull API: <code>GET /api/integrations/student-notifications?student_id=ID</code> (Header: <code>X-Portal-Api-Key</code>)</small>
      </div>

      <div class="card">
        <div class="card-head"><h3>${esc(t.admin.facultiesTitle)}</h3></div>
        ${state.faculties.map((f) => `
          <div class="file-item">
            <div><b>${esc(f.name_ar)}</b> <small class="mut">· ${esc(f.name_en)}</small></div>
            <div class="tags">
              <button type="button" class="btn alt sm" data-edit-fac="${esc(f.id)}">${esc(t.regs.edit)}</button>
              <button type="button" class="btn bad sm" data-del-fac="${esc(f.id)}">${esc(t.regs.del)}</button>
            </div>
          </div>
        `).join('')}
        <div class="grid" style="margin-top:12px">
          <label>${esc(t.admin.facNameAr)}<input id="nfNameAr"></label>
          <label>${esc(t.admin.facNameEn)}<input id="nfNameEn"></label>
          <div style="display:flex;align-items:flex-end"><button type="button" class="btn" id="createFacBtn">${esc(t.admin.addFaculty)}</button></div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <h3>${esc(t.admin.title)}</h3>
          <button type="button" class="btn alt sm" id="verifyAuditBtn">${esc(t.cases.verifyAuditBtn)}</button>
        </div>
        ${state.auditVerify ? `
          <div class="banner-warn" style="border-color:${state.auditVerify.valid ? 'var(--ok)' : 'var(--bad)'}">
            ${state.auditVerify.valid
              ? `✔ ${esc(t.cases.auditValid.replace('{n}', String(state.auditVerify.total_entries)))}`
              : `⚠ ${esc(t.cases.auditBroken.replace('{id}', String(state.auditVerify.broken_at_id)))}`}
          </div>
        ` : ''}
        ${state.usersList.map((u) => {
          const isSelf = u.id === state.user.id;
          const btnLabel = u.active ? (state.lang === 'ar' ? 'تعطيل' : 'Disable') : (state.lang === 'ar' ? 'تفعيل' : 'Activate');
          const isEditing = state.editingUserId === u.id;
          return `
            <div class="file-item">
              <div>
                <b>${esc(uName(u))}</b> <small class="mut">(${esc(u.email)})</small>
                <span class="tag">${esc(t.roles[u.role] || u.role)}</span>
                <span class="tag ${u.active ? 'ok' : 'bad'}">${esc(u.active ? t.admin.active : t.admin.disabled)}</span>
              </div>
              <div class="tags">
                <button type="button" class="btn alt sm" data-edit-user="${u.id}">${esc(t.regs.edit)}</button>
                ${isSelf ? `<span class="tag acc">${state.lang === 'ar' ? 'حسابك الحالي' : 'Current'}</span>` : `
                  <button type="button" class="btn ${u.active ? 'alt' : 'ok'} sm" data-toggle-user="${u.id}" data-active="${u.active}">${esc(btnLabel)}</button>
                  <button type="button" class="btn bad sm" data-del-user="${u.id}">${esc(t.regs.del)}</button>
                `}
              </div>
            </div>
            ${isEditing ? `
              <div class="card" style="margin:6px 0 10px;background:var(--surf-2)">
                <div class="grid">
                  <label>${esc(t.admin.fullNameAr)}<input id="euNameAr" value="${esc(u.full_name_ar)}"></label>
                  <label>${esc(t.admin.fullNameEn)}<input id="euNameEn" value="${esc(u.full_name_en)}"></label>
                  <label>${esc(t.admin.email)}<input id="euEmail" type="email" value="${esc(u.email)}"></label>
                  <label>${esc(t.admin.role)}
                    <select id="euRole">
                      ${Object.entries(t.roles).map(([k, v]) => `<option value="${k}" ${u.role === k ? 'selected' : ''}>${esc(v)}</option>`).join('')}
                    </select>
                  </label>
                  <label>${state.lang === 'ar' ? 'كلمة مرور جديدة (اختياري)' : 'New Password (optional)'}<input id="euPass" type="password"></label>
                </div>
                <div class="action-row" style="margin-top:10px">
                  <button type="button" class="btn ok sm" id="saveEditUserBtn">${esc(t.cases.saveEdit)}</button>
                  <button type="button" class="btn alt sm" id="cancelEditUserBtn">${esc(t.cases.cancel)}</button>
                </div>
              </div>
            ` : ''}
          `;
        }).join('')}
      </div>
      <div class="card">
        <div class="card-head"><h3>${esc(t.admin.addUser)}</h3></div>
        <div class="grid">
          <label>${esc(t.admin.fullNameAr)}<input id="nuNameAr"></label>
          <label>${esc(t.admin.fullNameEn)}<input id="nuNameEn"></label>
          <label>${esc(t.admin.email)}<input id="nuEmail" type="email"></label>
          <label>${esc(t.admin.password)}<input id="nuPass" type="password"></label>
          <label>${esc(t.admin.role)}
            <select id="nuRole">
              ${Object.entries(t.roles).map(([k, v]) => `<option value="${k}">${esc(v)}</option>`).join('')}
            </select>
          </label>
          <div style="display:flex;align-items:flex-end"><button type="button" class="btn" id="createUserBtn">${esc(t.admin.addUser)}</button></div>
        </div>
      </div>
    `;
  }

  function render() {
    applyLocaleAndTheme();
    renderHeader();
    renderNav();

    if (!state.user) {
      renderLogin();
      return;
    }

    const main = $('#appMain');
    if (state.view === 'dash') main.innerHTML = renderDashboard();
    else if (state.view === 'cases') main.innerHTML = renderCasesView();
    else if (state.view === 'detail') main.innerHTML = renderCaseDetail();
    else if (state.view === 'students') main.innerHTML = renderStudentsView();
    else if (state.view === 'student_profile') main.innerHTML = renderStudentProfile();
    else if (state.view === 'appeals') main.innerHTML = renderAppealsListView();
    else if (state.view === 'regs') main.innerHTML = renderRegsView();
    else if (state.view === 'rep') main.innerHTML = renderReportsView();
    else if (state.view === 'trk') main.innerHTML = renderTrackView();
    else if (state.view === 'admin') main.innerHTML = renderAdminView();
  }

  async function loadViewData() {
    if (!state.user) return;
    const fac = encodeURIComponent(state.currentFaculty);
    if (state.view === 'dash') {
      state.dashboardData = await api(`/api/dashboard?faculty_id=${fac}`);
    } else if (state.view === 'cases') {
      const qs = new URLSearchParams({
        faculty_id: state.currentFaculty,
        q: state.filters.q,
        classification: state.filters.classification,
        priority: state.filters.priority
      });
      state.casesList = await api(`/api/cases?${qs.toString()}`);
    } else if (state.view === 'detail' && state.selectedCaseId) {
      state.caseDetail = await api(`/api/cases/${state.selectedCaseId}`);
    } else if (state.view === 'students') {
      const qs = new URLSearchParams({ faculty_id: state.currentFaculty, q: state.studentQ });
      state.studentsList = await api(`/api/students?${qs.toString()}`);
    } else if (state.view === 'student_profile' && state.selectedStudentId) {
      state.studentProfile = await api(`/api/students/${encodeURIComponent(state.selectedStudentId)}`);
    } else if (state.view === 'appeals') {
      state.appealsList = await api(`/api/appeals?faculty_id=${fac}`);
    } else if (state.view === 'regs') {
      const [regs, bylaws, sources] = await Promise.all([
        api('/api/regulations'),
        api('/api/bylaws'),
        api('/api/bylaws/sources')
      ]);
      state.regulations = regs;
      state.bylawsList = bylaws;
      state.bylawSources = sources;
    } else if (state.view === 'rep') {
      state.reportsData = await api(`/api/reports?faculty_id=${fac}`);
    } else if (state.view === 'admin') {
      const [users, recSettings, editSettings, piSettings] = await Promise.all([
        api('/api/users'),
        api('/api/settings/recent-activities'),
        api('/api/settings/case-edit'),
        api('/api/settings/portal-integration')
      ]);
      state.usersList = users;
      state.recentActivityRoles = recSettings.roles || ['ad'];
      state.caseEditRoles = editSettings.roles || ['sa', 'vd', 'ad'];
      state.portalIntegration = piSettings;
    }
    render();
  }

  function openCaseModal(existingCase = null) {
    const t = T();
    state.editingCaseId = existingCase ? existingCase.id : null;
    state.pendingEvidenceFiles = [];
    $('#caseModalTitle').textContent = existingCase ? `${t.cases.editBtn} (${existingCase.complaint_number})` : t.cases.newBtn;
    $('#saveCaseBtn').textContent = existingCase ? t.cases.saveEdit : t.cases.saveNew;
    $('#cancelCaseBtn').textContent = t.cases.cancel;

    const c = existingCase || {
      student_name: '', student_id: '', academic_level: '1', subject_type: 'student', civil_service_employee: 0,
      faculty_id: state.currentFaculty === 'all' ? (state.faculties[0]?.id || 'cs') : state.currentFaculty,
      violation_type_ar: state.regulations[0]?.type_ar || '',
      incident_date: new Date().toISOString().slice(0, 10),
      incident_time: new Date().toTimeString().slice(0, 5),
      location: '', complaint_source: 'faculty_member', priority: 'medium',
      confidentiality: 'normal', complainant_name: '', witnesses: '', description: ''
    };
    const witList = String(c.witnesses || '').split(/[،,]+/).map((s) => s.trim()).filter(Boolean);
    const isCustomType = Boolean(c.violation_type_ar) && !state.regulations.some((r) => r.type_ar === c.violation_type_ar);

    $('#caseFormFields').innerHTML = `
      <div class="grid">
        <label>${esc(t.cases.studentName)}<input id="fStudentName" required value="${esc(c.student_name)}"></label>
        <label>${esc(t.cases.studentId)}<input id="fStudentId" required value="${esc(c.student_id)}"></label>
        <label>${state.lang === 'ar' ? 'الصفة / الفئة' : 'Subject Type'}
          <select id="fSubjectType">
            ${Object.entries(t.subjectTypes || { student: 'طالب', employee: 'موظف / إداري', faculty: 'عضو هيئة تدريس', other: 'أخرى' }).map(([k, v]) => `<option value="${k}" ${(c.subject_type || 'student') === k ? 'selected' : ''}>${esc(v)}</option>`).join('')}
          </select>
        </label>
        <label>${esc(t.cases.level)}
          <select id="fLevel">
            ${Object.entries(t.levels).map(([k, v]) => `<option value="${k}" ${c.academic_level === k ? 'selected' : ''}>${esc(v)}</option>`).join('')}
          </select>
        </label>
        <label>${esc(t.cases.faculty)}
          <select id="fFaculty" ${existingCase ? 'disabled' : ''}>
            ${state.faculties.map((f) => `<option value="${esc(f.id)}" ${c.faculty_id === f.id ? 'selected' : ''}>${esc(state.lang === 'ar' ? f.name_ar : f.name_en)}</option>`).join('')}
          </select>
        </label>
        <label>${esc(t.cases.violationType)}
          <select id="fType">
            ${state.regulations.map((r) => `<option value="${esc(r.type_ar)}" ${c.violation_type_ar === r.type_ar ? 'selected' : ''}>${esc(state.lang === 'ar' ? r.type_ar : r.type_en)}</option>`).join('')}
            <option value="__other__" ${isCustomType ? 'selected' : ''}>${state.lang === 'ar' ? 'أخرى (اكتب نوع المخالفة)' : 'Other (Specify)'}</option>
          </select>
          <input id="fTypeOther" value="${isCustomType ? esc(c.violation_type_ar) : ''}" placeholder="${esc(t.cases.violationOtherPlaceholder || (state.lang === 'ar' ? 'اكتب نوع المخالفة...' : 'Enter violation type...'))}" style="margin-top:6px;display:${isCustomType ? 'block' : 'none'}" ${isCustomType ? 'required' : ''}>
        </label>
        <label>${esc(t.cases.incidentDate)}<input type="date" id="fDate" required value="${esc(c.incident_date)}"></label>
        <label>${esc(t.cases.incidentTime)}<input type="time" id="fTime" value="${esc(c.incident_time)}"></label>
        <label>${esc(t.cases.location)}<input id="fLocation" required value="${esc(c.location)}"></label>
        <label>${esc(t.cases.source)}
          <select id="fSource">
            ${Object.entries(t.sources).map(([k, v]) => `<option value="${k}" ${c.complaint_source === k ? 'selected' : ''}>${esc(v)}</option>`).join('')}
          </select>
        </label>
        <label>${esc(t.cases.priority)}
          <select id="fPriority">
            ${Object.entries(t.priorities).map(([k, v]) => `<option value="${k}" ${c.priority === k ? 'selected' : ''}>${esc(v)}</option>`).join('')}
          </select>
        </label>
        <label>${esc(t.cases.confidentiality)}
          <select id="fConf">
            ${Object.entries(t.confidentialities).map(([k, v]) => `<option value="${k}" ${c.confidentiality === k ? 'selected' : ''}>${esc(v)}</option>`).join('')}
          </select>
        </label>
        <label style="grid-column:1/-1">${esc(t.cases.complainant)}<input id="fComplainant" value="${esc(c.complainant_name)}"></label>
      </div>
      <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(170px,1fr));margin-top:10px">
        <label>${state.lang === 'ar' ? 'الشاهد الأول (اختياري)' : 'Witness 1 (Optional)'}<input id="fWit1" value="${esc(witList[0] || '')}" placeholder="${state.lang === 'ar' ? 'اختياري' : 'Optional'}"></label>
        <label>${state.lang === 'ar' ? 'الشاهد الثاني (اختياري)' : 'Witness 2 (Optional)'}<input id="fWit2" value="${esc(witList[1] || '')}" placeholder="${state.lang === 'ar' ? 'اختياري' : 'Optional'}"></label>
        <label>${state.lang === 'ar' ? 'الشاهد الثالث (اختياري)' : 'Witness 3 (Optional)'}<input id="fWit3" value="${esc(witList[2] || '')}" placeholder="${state.lang === 'ar' ? 'اختياري' : 'Optional'}"></label>
      </div>
      <div class="f" style="margin-top:10px">
        <label style="display:inline-flex;align-items:center;gap:6px;cursor:pointer">
          <input type="checkbox" id="fCivilService" ${c.civil_service_employee ? 'checked' : ''} style="width:auto;margin:0">
          <span>${state.lang === 'ar' ? 'موظف خاضع لقانون الخدمة المدنية (81/2016)' : 'Subject to Civil Service Law (81/2016)'}</span>
        </label>
        <div>
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
            <label style="margin:0">${esc(t.cases.description)}</label>
            <button type="button" class="btn alt sm" id="dictateDescBtn">${ico('mic')} ${state.lang === 'ar' ? 'إملاء صوتي للوصف' : 'Voice Dictation'}</button>
          </div>
          <textarea id="fDesc" rows="3" required style="width:100%;margin-top:6px;padding:8px 10px;border:1px solid var(--line);border-radius:7px;background:var(--bg);color:var(--ink)">${esc(c.description)}</textarea>
        </div>
        ${!existingCase ? `
          <div>
            <label>${esc(t.cases.evidenceUpload)}</label>
            <div class="dropzone" id="modalEvidenceDrop">
              <input type="file" id="modalEvidenceInput" multiple hidden>
              <p style="margin:0">${esc(t.cases.dropHint)}</p>
            </div>
            <div class="action-row" style="margin-top:8px">
              <button type="button" class="btn alt sm" data-rec-mode="audio" data-rec-target="modal">${ico('mic')} ${state.lang === 'ar' ? 'تسجيل صوت' : 'Record Audio'}</button>
              <button type="button" class="btn alt sm" data-rec-mode="video" data-rec-target="modal">${ico('video')} ${state.lang === 'ar' ? 'تسجيل فيديو' : 'Record Video'}</button>
            </div>
            <div id="modalRecorderBar"></div>
            <div id="modalEvidenceList" style="margin-top:8px"></div>
          </div>
        ` : ''}
      </div>
    `;
    $('#caseModal').showModal();
  }

  function renderPendingEvidenceList() {
    const box = $('#modalEvidenceList');
    if (!box) return;
    box.innerHTML = state.pendingEvidenceFiles.map((f, i) => `
      <div class="file-item">
        <span>${ico('clip')} ${esc(f.name)} <small class="mut">(${formatSize(f.size)})</small></span>
        <button type="button" class="btn bad sm" data-rm-pending-file="${i}">✕</button>
      </div>
    `).join('');
  }

  function printOfficialDoc(kind) {
    const d = state.caseDetail;
    if (!d) return;
    const c = d.case;
    const fac = fName(c.faculty_id);
    const today = new Date().toISOString().slice(0, 10);
    const isAr = state.lang === 'ar';
    const subjType = c.subject_type || 'student';
    const subjLabelAr = ({ student: 'الطالب/', employee: 'السيد/ة (موظف):', faculty: 'عضو هيئة التدريس:', other: 'المعني بالتحقيق/' })[subjType] || 'المعني/';
    const subjLabelEn = ({ student: 'Student', employee: 'Employee', faculty: 'Faculty Member', other: 'Subject' })[subjType] || 'Subject';
    const idLabelAr = subjType === 'student' ? 'الرقم الجامعي' : (subjType === 'employee' ? 'الرقم الوظيفي' : 'الرقم التعريفي');
    let title = '';
    let body = '';

    if (kind === 'summon') {
      title = isAr ? 'استدعاء رسمي للتحقيق' : 'Official Investigation Summon';
      body = isAr
        ? `يُستدعى ${subjLabelAr} <b>${esc(c.student_name)}</b> (${idLabelAr}: ${esc(c.student_id)} — ${esc(T().levels[c.academic_level] || c.academic_level)}) للحضور أمام لجنة التحقيق بشأن واقعة (${esc(vType(c))}) بتاريخ ${formatDate(c.incident_date)} في ${esc(c.location)}، وذلك لسماع أقواله. وفي حالة التخلف يُستكمل التحقيق في غيابه.<br><br>توقيع المسؤول المختص: ......................`
        : `${subjLabelEn} <b>${esc(c.student_name)}</b> (ID: ${esc(c.student_id)}) is hereby summoned before the Investigation Committee regarding (${esc(vType(c))}) on ${formatDate(c.incident_date)} at ${esc(c.location)}.<br><br>Authorized Signature: ......................`;
    } else if (kind === 'minutes') {
      title = isAr ? 'محضر سماع أقوال' : 'Investigation Hearing Minutes';
      body = isAr
        ? `تم سماع أقوال ${subjLabelAr} <b>${esc(c.student_name)}</b> (${esc(c.student_id)}) بشأن: ${esc(c.description)}<br><br>أقوال المشكو في حقه:<br>................................................................................<br>................................................................................<br><br>توقيع المعني: ...................... &nbsp;&nbsp; توقيع المحقق: ......................`
        : `Hearing statements of ${subjLabelEn} <b>${esc(c.student_name)}</b> (${esc(c.student_id)}) concerning: ${esc(c.description)}<br><br>Statement:<br>................................................................................<br><br>Subject Signature: ...................... &nbsp;&nbsp; Investigator Signature: ......................`;
    } else if (kind === 'decision') {
      title = isAr ? 'قرار مجلس التأديب / اللجنة' : 'Disciplinary Decision';
      body = isAr
        ? `بعد الاطلاع على ${esc(c.legal_article || 'اللائحة التنفيذية')} وعلى محاضر التحقيق مع ${subjLabelAr} <b>${esc(c.student_name)}</b> (${esc(c.student_id)}) في واقعة (${esc(vType(c))})، تقرر توقيع الجزاء التالي: <b>${esc(c.penalty || '..........')}</b>.<br><br>اعتماد رئيس الجهة / العميد: ......................`
        : `Pursuant to ${esc(c.legal_article || 'University Bylaws')} and investigation findings for ${subjLabelEn} <b>${esc(c.student_name)}</b> (${esc(c.student_id)}) regarding (${esc(vType(c))}), the Authority approves: <b>${esc(c.penalty || '..........')}</b>.<br><br>Dean / Head Approval: ......................`;
    } else if (kind === 'appeal' && d.appeals.length) {
      const ap = d.appeals[0];
      title = isAr ? 'إخطار نتيجة التظلم' : 'Appeal Decision Notice';
      body = isAr
        ? `بالإشارة إلى التظلم رقم <b>${esc(ap.appeal_number)}</b> المقدم من ${subjLabelAr} <b>${esc(c.student_name)}</b> (${esc(c.student_id)}) بتاريخ ${formatDate(ap.submitted_at)}، قررت اللجنة المختصة: <b>${esc(T().appealOutcomes[ap.decision_outcome] || ap.decision_outcome || 'قيد النظر')}</b>.<br>ملاحظات اللجنة: ${esc(ap.result_notes || '—')}<br><br>تاريخ الإخطار: ${formatDate(ap.notified_at || today)}`
        : `Regarding Appeal <b>${esc(ap.appeal_number)}</b> submitted by ${subjLabelEn} <b>${esc(c.student_name)}</b> (${esc(c.student_id)}) on ${formatDate(ap.submitted_at)}, the Committee decided: <b>${esc(T().appealOutcomes[ap.decision_outcome] || ap.decision_outcome || 'Pending')}</b>.<br>Notes: ${esc(ap.result_notes || '—')}`;
    }

    $('#printArea').innerHTML = `
      <div style="text-align:center"><img src="${LOGO}" height="86" alt=""></div>
      <h2 style="text-align:center;margin:6px 0">${esc(T().uniName)} — ${esc(fac)}</h2>
      <h3 style="text-align:center;margin:4px 0 18px">${esc(title)}</h3>
      <p><b>${esc(c.complaint_number)}</b> · ${formatDate(today)}</p>
      <p>${body}</p>
    `;
    document.body.classList.add('printing-doc');
    window.print();
    setTimeout(() => document.body.classList.remove('printing-doc'), 600);
  }

  async function doLogin(email, password) {
    try {
      const res = await api('/api/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password })
      });
      if (res.token) sessionStorage.setItem('nvu_token', res.token);
      state.backendOffline = false;
      state.user = res.user;
      const me = await api('/api/auth/me');
      state.faculties = me.faculties;
      state.regulations = me.regulations;
      state.ephemeralVercel = me.ephemeral_vercel_sqlite;
      state.view = 'dash';
      await loadViewData();
      showToast(state.lang === 'ar' ? `مرحباً ${uName(state.user)}` : `Welcome, ${uName(state.user)}`);
    } catch (err) {
      if (state.backendOffline) {
        render();
        showToast(err.message);
        return;
      }
      const el = $('#loginErr');
      if (err.status === 401) {
        if (el) el.textContent = T().login.errInvalid;
      } else if (err.status === 403) {
        if (el) el.textContent = state.lang === 'ar' ? 'هذا الحساب معطّل من الإدارة' : 'Account is disabled';
      } else {
        const srvMsg = state.lang === 'ar'
          ? `تعذر الاتصال بواجهة API (${err.status || 'Network'}): ${err.message}`
          : `API connection failed (${err.status || 'Network'}): ${err.message}`;
        if (el) el.textContent = srvMsg;
      }
      showToast(err.message);
    }
  }

  // Event delegation
  document.addEventListener('click', async (e) => {
    const t = e.target;

    if (t.closest('#langBtn')) {
      state.lang = state.lang === 'ar' ? 'en' : 'ar';
      localStorage.setItem('nvu_lang', state.lang);
      render();
      return;
    }

    if (t.closest('#themeBtn')) {
      const order = ['auto', 'light', 'dark'];
      state.theme = order[(order.indexOf(state.theme) + 1) % 3];
      localStorage.setItem('nvu_theme', state.theme);
      render();
      return;
    }

    if (t.closest('#logoutBtn')) {
      try { await api('/api/auth/logout', { method: 'POST' }); } catch (_) {}
      sessionStorage.removeItem('nvu_token');
      state.user = null;
      state.caseDetail = null;
      render();
      return;
    }

    if (t.closest('#addFacBtn')) {
      const nar = prompt(state.lang === 'ar' ? 'اسم الكلية (عربي):' : 'Faculty Name (Arabic):');
      if (!nar || !nar.trim()) return;
      const nen = prompt(state.lang === 'ar' ? 'اسم الكلية (إنجليزي):' : 'Faculty Name (English):') || nar.trim();
      const fac = await api('/api/faculties', { method: 'POST', body: JSON.stringify({ name_ar: nar.trim(), name_en: nen.trim() }) });
      state.faculties.push(fac);
      state.currentFaculty = fac.id;
      localStorage.setItem('nvu_fac', fac.id);
      await loadViewData();
      return;
    }

    const demoBtn = t.closest('[data-demo-email]');
    if (demoBtn) {
      await doLogin(demoBtn.dataset.demoEmail, demoBtn.dataset.demoPass);
      return;
    }

    if (t.closest('#toggleLoginTrackerBtn')) {
      state.showLoginTracker = !state.showLoginTracker;
      render();
      return;
    }

    const detailTabBtn = t.closest('[data-detail-tab]');
    if (detailTabBtn) {
      state.detailTab = detailTabBtn.dataset.detailTab;
      render();
      return;
    }

    const navBtn = t.closest('[data-nav]');
    if (navBtn) {
      state.view = navBtn.dataset.nav;
      state.regEditId = null;
      state.auditVerify = null;
      await loadViewData();
      return;
    }

    const openStudentBtn = t.closest('[data-open-student]');
    if (openStudentBtn) {
      e.stopPropagation();
      state.selectedStudentId = openStudentBtn.dataset.openStudent;
      state.view = 'student_profile';
      await loadViewData();
      scrollTo(0, 0);
      return;
    }

    const openCaseBtn = t.closest('[data-open-case]');
    if (openCaseBtn) {
      state.selectedCaseId = Number(openCaseBtn.dataset.openCase);
      state.returnOpen = false;
      state.auditVerify = null;
      state.aiPrediction = null;
      state.detailTab = 'stages';
      state.view = 'detail';
      await loadViewData();
      scrollTo(0, 0);
      return;
    }

    if (t.closest('#newCaseBtn')) {
      openCaseModal(null);
      return;
    }
    if (t.closest('#editCaseBtn') && state.caseDetail) {
      openCaseModal(state.caseDetail.case);
      return;
    }
    if (t.closest('#closeCaseModal') || t.closest('#cancelCaseBtn')) {
      $('#caseModal').close();
      return;
    }
    if (t.closest('#closePreviewModal')) {
      $('#previewModal').close();
      return;
    }
    if (t.closest('#modalEvidenceDrop')) {
      $('#modalEvidenceInput')?.click();
      return;
    }
    if (t.closest('#caseVaultDrop')) {
      $('#caseVaultInput')?.click();
      return;
    }

    const rmPending = t.closest('[data-rm-pending-file]');
    if (rmPending) {
      state.pendingEvidenceFiles.splice(Number(rmPending.dataset.rmPendingFile), 1);
      renderPendingEvidenceList();
      return;
    }

    if (t.closest('#applySuggestionBtn') && state.caseDetail) {
      const sug = state.caseDetail.suggestion;
      $('#artInput').value = state.lang === 'ar' ? sug.article_ar : sug.article_en;
      $('#penInput').value = state.lang === 'ar' ? sug.penalty_ar : sug.penalty_en;
      return;
    }

    if (t.closest('#saveLegalBtn')) {
      try {
        await api(`/api/cases/${state.selectedCaseId}`, {
          method: 'PUT',
          body: JSON.stringify({
            legal_article: $('#artInput').value.trim(),
            penalty: $('#penInput').value.trim()
          })
        });
        await loadViewData();
        showToast(state.lang === 'ar' ? 'تم حفظ المادة والعقوبة' : 'Legal details saved');
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    if (t.closest('#advanceStageBtn')) {
      try {
        state.caseDetail = await api(`/api/cases/${state.selectedCaseId}/stages/advance`, {
          method: 'POST',
          body: JSON.stringify({
            notes: $('#stageNotesInput')?.value || '',
            legal_article: $('#artInput')?.value,
            penalty: $('#penInput')?.value
          })
        });
        state.returnOpen = false;
        render();
        showToast(state.lang === 'ar' ? 'تم توقيع واعتماد المرحلة' : 'Stage signed and advanced');
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    if (t.closest('#toggleReturnBtn')) {
      state.returnOpen = !state.returnOpen;
      render();
      return;
    }

    if (t.closest('#confirmReturnBtn')) {
      const reason = $('#returnReasonInput')?.value.trim() || '';
      const target_stage = Number($('#returnTargetSelect')?.value || 0);
      if (reason.length < 3) {
        showToast(state.lang === 'ar' ? 'يرجى كتابة سبب الإرجاع' : 'Please enter return reason');
        return;
      }
      try {
        state.caseDetail = await api(`/api/cases/${state.selectedCaseId}/stages/return`, {
          method: 'POST',
          body: JSON.stringify({ target_stage, reason })
        });
        state.returnOpen = false;
        render();
        showToast(state.lang === 'ar' ? 'تم إرجاع الملف للمرحلة المحددة' : 'Returned to earlier stage');
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    if (t.closest('#dismissCaseBtn')) {
      const reason = prompt(T().cases.dismissPrompt);
      if (!reason || reason.trim().length < 3) return;
      try {
        state.caseDetail = await api(`/api/cases/${state.selectedCaseId}/dismiss`, {
          method: 'POST',
          body: JSON.stringify({ reason: reason.trim() })
        });
        render();
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    if (t.closest('#addSessionBtn')) {
      const d = $('#sessDate')?.value;
      const topic = $('#sessTopic')?.value.trim();
      if (!d || !topic) {
        showToast(state.lang === 'ar' ? 'أدخل تاريخ وموضوع الجلسة' : 'Enter session date and topic');
        return;
      }
      try {
        state.caseDetail = await api(`/api/cases/${state.selectedCaseId}/sessions`, {
          method: 'POST',
          body: JSON.stringify({
            committee_members: $('#sessCommittee')?.value || '',
            session_date: d,
            session_time: $('#sessTime')?.value || '',
            location: $('#sessLoc')?.value || '',
            topic
          })
        });
        render();
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    const sessBtn = t.closest('[data-sess-status]');
    if (sessBtn) {
      const [sid, st] = sessBtn.dataset.sessStatus.split(':');
      state.caseDetail = await api(`/api/cases/${state.selectedCaseId}/sessions/${sid}`, {
        method: 'PATCH',
        body: JSON.stringify({ status: st })
      });
      render();
      return;
    }

    const previewBtn = t.closest('[data-preview-file]');
    if (previewBtn) {
      const fid = previewBtn.dataset.previewFile;
      const mime = previewBtn.dataset.mime || '';
      const name = previewBtn.dataset.name || 'file';
      $('#previewTitle').textContent = name;
      if (mime.startsWith('image/')) {
        $('#previewBody').innerHTML = `<img src="${fileUrl(fid)}" style="max-width:100%;border-radius:8px" alt="${esc(name)}">`;
      } else if (mime.startsWith('audio/')) {
        $('#previewBody').innerHTML = `<audio controls autoplay src="${fileUrl(fid)}" style="width:100%"></audio>`;
      } else if (mime.startsWith('video/')) {
        $('#previewBody').innerHTML = `<video controls autoplay src="${fileUrl(fid)}" style="width:100%;max-height:65vh;border-radius:8px;background:#000"></video>`;
      } else if (mime === 'application/pdf' || mime.startsWith('text/')) {
        $('#previewBody').innerHTML = `<iframe src="${fileUrl(fid)}" style="width:100%;height:65vh;border:1px solid var(--line);border-radius:8px"></iframe>`;
      } else {
        $('#previewBody').innerHTML = `<p>${esc(name)}</p><a class="btn" href="${fileUrl(fid, true)}">${esc(T().cases.downloadBtn)}</a>`;
      }
      $('#previewModal').showModal();
      return;
    }

    const delFileBtn = t.closest('[data-del-file]');
    if (delFileBtn) {
      if (!confirm(state.lang === 'ar' ? 'حذف هذا المرفق؟' : 'Delete this attachment?')) return;
      await api(`/api/files/${delFileBtn.dataset.delFile}`, { method: 'DELETE' });
      await loadViewData();
      return;
    }

    if (t.closest('#submitAppealBtn')) {
      const reasons = $('#newAppealReasons')?.value.trim() || '';
      if (reasons.length < 5) {
        showToast(state.lang === 'ar' ? 'أدخل مبررات التظلم' : 'Enter appeal justification');
        return;
      }
      try {
        await api(`/api/cases/${state.selectedCaseId}/appeals`, {
          method: 'POST',
          body: JSON.stringify({
            reasons,
            hearing_date: $('#newAppealHearing')?.value || ''
          })
        });
        await loadViewData();
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    const advAppealBtn = t.closest('[data-adv-appeal]');
    if (advAppealBtn) {
      const apId = Number(advAppealBtn.dataset.advAppeal);
      const step = Number(advAppealBtn.dataset.step);
      const payload = {};
      if (step === 1) payload.hearing_date = $(`#apHearing_${apId}`)?.value || '';
      if (step <= 2) payload.reviewer_name = $(`#apReviewer_${apId}`)?.value || '';
      if (step === 3) {
        payload.decision_outcome = $(`#apOutcome_${apId}`)?.value || '';
        payload.result_notes = $(`#apNotes_${apId}`)?.value || '';
      }
      if (step === 4) payload.notified_at = $(`#apNotify_${apId}`)?.value || '';
      try {
        await api(`/api/appeals/${apId}/advance`, {
          method: 'POST',
          body: JSON.stringify(payload)
        });
        await loadViewData();
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    if (t.closest('#verifyAuditBtn')) {
      state.auditVerify = await api('/api/audit/verify');
      render();
      return;
    }

    const printBtn = t.closest('[data-print-doc]');
    if (printBtn) {
      printOfficialDoc(printBtn.dataset.printDoc);
      return;
    }

    if (t.closest('#trackSubmitBtn')) {
      const ref = $('#trkRef')?.value.trim() || '';
      const sid = $('#trkSid')?.value.trim() || '';
      if (!ref || !sid) return;
      state.trackResult = await api(`/api/track?complaint_number=${encodeURIComponent(ref)}&student_id=${encodeURIComponent(sid)}`);
      render();
      return;
    }

    if (t.closest('#newRegBtn')) { state.regEditId = -1; render(); return; }
    if (t.closest('#cancelRegBtn')) { state.regEditId = null; render(); return; }
    const editReg = t.closest('[data-edit-reg]');
    if (editReg) { state.regEditId = Number(editReg.dataset.editReg); render(); return; }
    const delReg = t.closest('[data-del-reg]');
    if (delReg) {
      if (!confirm(state.lang === 'ar' ? 'حذف المادة؟' : 'Delete article?')) return;
      await api(`/api/regulations/${delReg.dataset.delReg}`, { method: 'DELETE' });
      await loadViewData();
      return;
    }
    if (t.closest('#saveRegBtn')) {
      const payload = {
        type_ar: $('#regTypeAr').value.trim(),
        type_en: $('#regTypeEn').value.trim() || $('#regTypeAr').value.trim(),
        article_ar: $('#regArtAr').value.trim(),
        article_en: $('#regArtEn').value.trim(),
        text_ar: $('#regTxtAr').value.trim(),
        text_en: $('#regTxtEn').value.trim(),
        penalty_ar: $('#regPenAr').value.trim(),
        penalty_en: $('#regPenEn').value.trim(),
        repeat_penalty_ar: $('#regRepAr').value.trim(),
        repeat_penalty_en: $('#regRepEn').value.trim()
      };
      if (state.regEditId < 0) await api('/api/regulations', { method: 'POST', body: JSON.stringify(payload) });
      else await api(`/api/regulations/${state.regEditId}`, { method: 'PUT', body: JSON.stringify(payload) });
      state.regEditId = null;
      await loadViewData();
      return;
    }

    if (t.closest('#saveRecentRolesBtn')) {
      const roles = Array.from(document.querySelectorAll('.recent-role-cb:checked')).map((el) => el.value);
      try {
        const res = await api('/api/settings/recent-activities', {
          method: 'PUT',
          body: JSON.stringify({ roles })
        });
        state.recentActivityRoles = res.roles;
        showToast(state.lang === 'ar' ? 'تم حفظ صلاحية آخر الأنشطة' : 'Visibility settings saved');
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    if (t.closest('#savePortalIntBtn')) {
      try {
        state.portalIntegration = await api('/api/settings/portal-integration', {
          method: 'PUT',
          body: JSON.stringify({
            enabled: Boolean($('#piEnabled')?.checked),
            webhook_url: $('#piWebhook')?.value.trim() || '',
            api_key: $('#piKey')?.value.trim() || ''
          })
        });
        showToast(state.lang === 'ar' ? 'تم حفظ إعدادات الربط' : 'Integration saved');
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    if (t.closest('#notifyStudentBtn') && state.caseDetail) {
      const c = state.caseDetail.case;
      const msg = prompt(
        state.lang === 'ar' ? `نص الإشعار للطالب (${c.student_name}):` : `Notification message for ${c.student_name}:`,
        state.lang === 'ar' ? `يرجى متابعة الملف رقم ${c.complaint_number} في شؤون الطلاب.` : `Please follow up on case ${c.complaint_number} at Student Affairs.`
      );
      if (!msg || !msg.trim()) return;
      try {
        await api(`/api/cases/${c.id}/notify`, {
          method: 'POST',
          body: JSON.stringify({
            title_ar: `إشعار بخصوص الملف ${c.complaint_number}`,
            title_en: `Notice for Case ${c.complaint_number}`,
            message_ar: msg.trim(),
            message_en: msg.trim()
          })
        });
        showToast(state.lang === 'ar' ? 'تم إرسال الإشعار لمنصة الطالب' : 'Notification queued for student portal');
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    if (t.closest('#createFacBtn')) {
      const nar = $('#nfNameAr').value.trim();
      const nen = $('#nfNameEn').value.trim() || nar;
      if (!nar) return;
      const fac = await api('/api/faculties', { method: 'POST', body: JSON.stringify({ name_ar: nar, name_en: nen }) });
      state.faculties.push(fac);
      render();
      showToast(state.lang === 'ar' ? 'تمت إضافة الكلية' : 'Faculty added');
      return;
    }
    const editFacBtn = t.closest('[data-edit-fac]');
    if (editFacBtn) {
      const fid = editFacBtn.dataset.editFac;
      const f = state.faculties.find((x) => x.id === fid);
      if (!f) return;
      const nar = prompt(T().admin.facNameAr, f.name_ar);
      if (!nar || !nar.trim()) return;
      const nen = prompt(T().admin.facNameEn, f.name_en) || nar.trim();
      const updated = await api(`/api/faculties/${encodeURIComponent(fid)}`, {
        method: 'PUT',
        body: JSON.stringify({ name_ar: nar.trim(), name_en: nen.trim() })
      });
      Object.assign(f, updated);
      render();
      return;
    }
    const delFacBtn = t.closest('[data-del-fac]');
    if (delFacBtn) {
      const fid = delFacBtn.dataset.delFac;
      if (!confirm(state.lang === 'ar' ? 'حذف الكلية؟' : 'Delete faculty?')) return;
      try {
        await api(`/api/faculties/${encodeURIComponent(fid)}`, { method: 'DELETE' });
        state.faculties = state.faculties.filter((x) => x.id !== fid);
        if (state.currentFaculty === fid) state.currentFaculty = 'all';
        render();
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    const delBylawBtn = t.closest('[data-del-bylaw]');
    if (delBylawBtn) {
      if (!confirm(state.lang === 'ar' ? 'حذف ملف اللائحة؟' : 'Delete bylaw document?')) return;
      await api(`/api/bylaws/${delBylawBtn.dataset.delBylaw}`, { method: 'DELETE' });
      await loadViewData();
      return;
    }

    if (t.closest('#aiPredictBtn') && state.selectedCaseId) {
      try {
        showToast(state.lang === 'ar' ? 'جاري تحليل اللائحة...' : 'Analyzing bylaws...');
        state.aiPrediction = await api(`/api/cases/${state.selectedCaseId}/ai-predict`, { method: 'POST', body: '{}' });
        render();
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    if (t.closest('#applyAiBtn') && state.aiPrediction) {
      $('#artInput').value = state.lang === 'ar' ? state.aiPrediction.article_ar : state.aiPrediction.article_en;
      $('#penInput').value = state.lang === 'ar' ? state.aiPrediction.penalty_ar : state.aiPrediction.penalty_en;
      showToast(state.lang === 'ar' ? 'تم وضع التوقع في الحقول — اضغط حفظ' : 'Applied — click Save');
      return;
    }

    const recBtn = t.closest('[data-rec-mode]');
    if (recBtn) {
      const mode = recBtn.dataset.recMode;
      const target = recBtn.dataset.recTarget;
      const stIdx = recBtn.dataset.recStage !== undefined ? Number(recBtn.dataset.recStage) : null;
      await startMediaRecording(mode, target, stIdx);
      return;
    }

    if (t.closest('#stopRecBtn')) {
      stopMediaRecording();
      return;
    }

    if (t.closest('#dictateDescBtn')) {
      toggleDescDictation();
      return;
    }

    if (t.closest('#deleteCaseBtn') && state.caseDetail) {
      const c = state.caseDetail.case;
      if (!confirm(state.lang === 'ar' ? `حذف الشكوى ${c.complaint_number} نهائياً؟` : `Delete case ${c.complaint_number} permanently?`)) return;
      try {
        await api(`/api/cases/${c.id}`, { method: 'DELETE' });
        state.caseDetail = null;
        state.view = 'cases';
        await loadViewData();
        showToast(state.lang === 'ar' ? 'تم حذف الشكوى' : 'Case deleted');
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    if (t.closest('#saveCaseEditRolesBtn')) {
      const roles = Array.from(document.querySelectorAll('.case-edit-role-cb:checked')).map((el) => el.value);
      if (!roles.includes('ad')) roles.push('ad');
      try {
        const res = await api('/api/settings/case-edit', {
          method: 'PUT',
          body: JSON.stringify({ roles })
        });
        state.caseEditRoles = res.roles;
        showToast(state.lang === 'ar' ? 'تم حفظ صلاحية تعديل الشكاوى' : 'Edit permissions saved');
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    const editUserBtn = t.closest('[data-edit-user]');
    if (editUserBtn) {
      state.editingUserId = Number(editUserBtn.dataset.editUser);
      render();
      return;
    }
    if (t.closest('#cancelEditUserBtn')) {
      state.editingUserId = null;
      render();
      return;
    }
    if (t.closest('#saveEditUserBtn') && state.editingUserId) {
      const pass = $('#euPass').value;
      if (pass && pass.length < 6) {
        showToast(state.lang === 'ar' ? 'كلمة المرور يجب أن تكون 6 أحرف على الأقل' : 'Password must be at least 6 characters');
        return;
      }
      try {
        const body = {
          full_name_ar: $('#euNameAr').value.trim(),
          full_name_en: $('#euNameEn').value.trim(),
          email: $('#euEmail').value.trim(),
          role: $('#euRole').value
        };
        if (pass) body.password = pass;
        await api(`/api/users/${state.editingUserId}`, { method: 'PUT', body: JSON.stringify(body) });
        state.editingUserId = null;
        await loadViewData();
        showToast(state.lang === 'ar' ? 'تم تعديل الحساب' : 'Account updated');
      } catch (err) {
        showToast(err.message);
      }
      return;
    }
    const delUserBtn = t.closest('[data-del-user]');
    if (delUserBtn) {
      if (!confirm(state.lang === 'ar' ? 'حذف هذا الحساب نهائياً؟' : 'Delete this account permanently?')) return;
      try {
        await api(`/api/users/${delUserBtn.dataset.delUser}`, { method: 'DELETE' });
        await loadViewData();
        showToast(state.lang === 'ar' ? 'تم حذف الحساب' : 'Account deleted');
      } catch (err) {
        showToast(err.message);
      }
      return;
    }

    const toggleUserBtn = t.closest('[data-toggle-user]');
    if (toggleUserBtn) {
      const uid = toggleUserBtn.dataset.toggleUser;
      const cur = Number(toggleUserBtn.dataset.active);
      try {
        await api(`/api/users/${uid}`, { method: 'PATCH', body: JSON.stringify({ active: cur ? 0 : 1 }) });
        await loadViewData();
        showToast(cur ? (state.lang === 'ar' ? 'تم تعطيل الحساب' : 'Account disabled') : (state.lang === 'ar' ? 'تم تفعيل الحساب' : 'Account activated'));
      } catch (err) {
        showToast(err.message);
      }
      return;
    }
    if (t.closest('#createUserBtn')) {
      try {
        await api('/api/users', {
          method: 'POST',
          body: JSON.stringify({
            full_name_ar: $('#nuNameAr').value.trim(),
            full_name_en: $('#nuNameEn').value.trim(),
            email: $('#nuEmail').value.trim(),
            password: $('#nuPass').value,
            role: $('#nuRole').value
          })
        });
        await loadViewData();
        showToast(state.lang === 'ar' ? 'تم إنشاء المستخدم' : 'User created');
      } catch (err) {
        showToast(err.message);
      }
    }
  });

  document.addEventListener('submit', async (e) => {
    if (e.target.id === 'loginForm') {
      e.preventDefault();
      await doLogin($('#loginEmail').value.trim(), $('#loginPass').value);
      return;
    }
    if (e.target.id === 'caseForm') {
      e.preventDefault();
      const rawType = $('#fType').value;
      const customType = $('#fTypeOther')?.value.trim() || '';
      if (rawType === '__other__' && !customType) {
        $('#fTypeOther')?.focus();
        showToast(state.lang === 'ar' ? 'يرجى كتابة نوع المخالفة' : 'Please enter the violation type');
        return;
      }
      const chosenType = rawType === '__other__' ? customType : rawType;
      const payload = {
        faculty_id: $('#fFaculty').value,
        student_name: $('#fStudentName').value.trim(),
        student_id: $('#fStudentId').value.trim(),
        academic_level: $('#fLevel').value,
        subject_type: $('#fSubjectType')?.value || 'student',
        civil_service_employee: $('#fCivilService')?.checked ? 1 : 0,
        violation_type_ar: chosenType,
        ...(rawType === '__other__' ? { violation_type_en: customType } : {}),
        incident_date: $('#fDate').value,
        incident_time: $('#fTime').value,
        location: $('#fLocation').value.trim(),
        complaint_source: $('#fSource').value,
        priority: $('#fPriority').value,
        confidentiality: $('#fConf').value,
        complainant_name: $('#fComplainant').value.trim(),
        witnesses: [$('#fWit1')?.value.trim(), $('#fWit2')?.value.trim(), $('#fWit3')?.value.trim()].filter(Boolean).join('، '),
        description: $('#fDesc').value.trim()
      };
      try {
        if (state.editingCaseId) {
          await api(`/api/cases/${state.editingCaseId}`, { method: 'PUT', body: JSON.stringify(payload) });
          $('#caseModal').close();
          await loadViewData();
        } else {
          const created = await api('/api/cases', { method: 'POST', body: JSON.stringify(payload) });
          for (const f of state.pendingEvidenceFiles) {
            await uploadSingleFile(created.id, f, { stageIndex: 0, category: 'evidence' });
          }
          $('#caseModal').close();
          state.selectedCaseId = created.id;
          state.view = 'detail';
          await loadViewData();
        }
        showToast(state.lang === 'ar' ? 'تم حفظ الملف بنجاح' : 'Case saved successfully');
      } catch (err) {
        showToast(err.message);
      }
    }
  });

  let searchTimer = null;
  document.addEventListener('input', (e) => {
    if (e.target.id === 'caseSearchInput') {
      state.filters.q = e.target.value;
      clearTimeout(searchTimer);
      searchTimer = setTimeout(loadViewData, 220);
    } else if (e.target.id === 'studentSearchInput') {
      state.studentQ = e.target.value;
      clearTimeout(searchTimer);
      searchTimer = setTimeout(loadViewData, 220);
    }
  });

  document.addEventListener('change', async (e) => {
    if (e.target.id === 'facSelect') {
      state.currentFaculty = e.target.value;
      localStorage.setItem('nvu_fac', state.currentFaculty);
      await loadViewData();
    } else if (e.target.id === 'fType') {
      const otherEl = $('#fTypeOther');
      if (otherEl) {
        const isOther = e.target.value === '__other__';
        otherEl.style.display = isOther ? 'block' : 'none';
        otherEl.required = isOther;
        if (isOther) otherEl.focus();
      }
    } else if (e.target.id === 'fSubjectType') {
      const lv = $('#fLevel');
      if (lv) {
        const st = e.target.value;
        if (st === 'employee') lv.value = 'staff';
        else if (st === 'faculty') lv.value = 'faculty';
        else if (st === 'other') lv.value = 'other';
        else if (['staff', 'faculty', 'other'].includes(lv.value)) lv.value = '1';
      }
    } else if (e.target.id === 'caseClassFilter') {
      state.filters.classification = e.target.value;
      await loadViewData();
    } else if (e.target.id === 'casePrioFilter') {
      state.filters.priority = e.target.value;
      await loadViewData();
    } else if (e.target.id === 'modalEvidenceInput') {
      state.pendingEvidenceFiles.push(...Array.from(e.target.files || []));
      renderPendingEvidenceList();
    } else if (e.target.id === 'caseVaultInput') {
      try {
        for (const f of Array.from(e.target.files || [])) {
          await uploadSingleFile(state.selectedCaseId, f, { category: 'evidence' });
        }
        await loadViewData();
        showToast(state.lang === 'ar' ? 'تم رفع المرفقات' : 'Files uploaded');
      } catch (err) {
        showToast(err.message);
      }
    } else if (e.target.classList.contains('stage-file-input')) {
      const idx = Number(e.target.dataset.stageIdx);
      try {
        for (const f of Array.from(e.target.files || [])) {
          await uploadSingleFile(state.selectedCaseId, f, { stageIndex: idx, category: 'stage_doc' });
        }
        await loadViewData();
        showToast(state.lang === 'ar' ? 'تم إرفاق مستند المرحلة' : 'Stage document attached');
      } catch (err) {
        showToast(err.message);
      }
    } else if (e.target.id === 'bylawSourceSelect') {
      state.selectedBylawSource = e.target.value;
    } else if (e.target.id === 'uploadBylawInput') {
      const f = e.target.files?.[0];
      if (!f) return;
      if (f.size > 4 * 1024 * 1024) {
        showToast(state.lang === 'ar' ? 'الحد الأقصى للملف 4 م.ب' : 'Max 4 MB');
        return;
      }
      const sourceId = $('#bylawSourceSelect')?.value || state.selectedBylawSource || 'uni_bylaw';
      try {
        await api('/api/bylaws/upload', {
          method: 'POST',
          raw: true,
          headers: {
            'Content-Type': f.type || 'application/octet-stream',
            'X-Filename': encodeURIComponent(f.name),
            'X-Title': encodeURIComponent(f.name),
            'X-Source-Id': sourceId
          },
          body: f
        });
        await loadViewData();
        showToast(state.lang === 'ar' ? 'تم رفع وفهرسة اللائحة بنجاح' : 'Bylaw uploaded and indexed');
      } catch (err) {
        showToast(err.message);
      }
    } else if (e.target.classList.contains('appeal-file-input')) {
      const apId = Number(e.target.dataset.appealId);
      try {
        for (const f of Array.from(e.target.files || [])) {
          await uploadSingleFile(state.selectedCaseId, f, { appealId: apId, category: 'appeal_doc' });
        }
        await loadViewData();
        showToast(state.lang === 'ar' ? 'تم إرفاق مستند التظلم' : 'Appeal document attached');
      } catch (err) {
        showToast(err.message);
      }
    }
  });

  document.addEventListener('dragover', (e) => {
    const dz = e.target.closest('.dropzone');
    if (dz) {
      e.preventDefault();
      dz.classList.add('drag');
    }
  });
  document.addEventListener('dragleave', (e) => {
    const dz = e.target.closest('.dropzone');
    if (dz) dz.classList.remove('drag');
  });
  document.addEventListener('drop', async (e) => {
    const dz = e.target.closest('.dropzone');
    if (!dz) return;
    e.preventDefault();
    dz.classList.remove('drag');
    const files = Array.from(e.dataTransfer?.files || []);
    if (!files.length) return;
    if (dz.id === 'modalEvidenceDrop') {
      state.pendingEvidenceFiles.push(...files);
      renderPendingEvidenceList();
    } else if (dz.id === 'caseVaultDrop' && state.selectedCaseId) {
      try {
        for (const f of files) {
          await uploadSingleFile(state.selectedCaseId, f, { category: 'evidence' });
        }
        await loadViewData();
        showToast(state.lang === 'ar' ? 'تم رفع المرفقات' : 'Files uploaded');
      } catch (err) {
        showToast(err.message);
      }
    }
  });

  // Boot
  (async () => {
    applyLocaleAndTheme();
    try {
      const me = await api('/api/auth/me');
      state.user = me.user;
      state.faculties = me.faculties;
      state.regulations = me.regulations;
      state.ephemeralVercel = me.ephemeral_vercel_sqlite;
      await loadViewData();
    } catch (err) {
      state.user = null;
      if (err && err.status && err.status !== 401) {
        state.apiError = state.lang === 'ar'
          ? `تنبيه من الخادم (${err.status}): ${err.message}`
          : `Server warning (${err.status}): ${err.message}`;
      }
      render();
    }
  })();
})();
