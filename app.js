(() => {
  'use strict';

  const htmlEl = document.documentElement;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Non-render-blocking Google Fonts activation: let Hero cover image finish first on 4G, then swap fonts smoothly
  const gfontSheet = document.getElementById('gfontSheet');
  if (gfontSheet) {
    const activateFonts = () => { if (gfontSheet.media !== 'all') gfontSheet.media = 'all'; };
    const heroImg = document.querySelector('.hero-media img');
    if (!heroImg || heroImg.complete) {
      activateFonts();
    } else {
      heroImg.addEventListener('load', activateFonts, { once: true });
      heroImg.addEventListener('error', activateFonts, { once: true });
      setTimeout(activateFonts, 1400);
    }
  }

  /* ------------------------------------------------------------------
     1. Theme Toggle (Default: Light Mode; User Choice Saved)
  ------------------------------------------------------------------ */
  const THEME_KEY = 'mabu-theme';
  const themeBtn = document.getElementById('themeToggle');
  const themeIcon = document.getElementById('themeIcon');

  function applyTheme(theme) {
    const t = theme === 'dark' ? 'dark' : 'light';
    htmlEl.dataset.theme = t;
    if (themeIcon) themeIcon.textContent = t === 'dark' ? '☀' : '☾';
    try { localStorage.setItem(THEME_KEY, t); } catch (_) {}
  }

  let savedTheme = 'light';
  try {
    savedTheme = localStorage.getItem(THEME_KEY) === 'dark' ? 'dark' : 'light';
  } catch (_) {}
  applyTheme(savedTheme);

  if (themeBtn) {
    themeBtn.addEventListener('click', () => {
      applyTheme(htmlEl.dataset.theme === 'dark' ? 'light' : 'dark');
    });
  }

  /* ------------------------------------------------------------------
     1b. Elder-Friendly Font Scale Toggle (Standard <-> Large, A+)
  ------------------------------------------------------------------ */
  const FONT_KEY = 'mabu-font-scale';
  const fontBtn = document.getElementById('fontSizeToggle');
  const fontLabel = document.getElementById('fontToggleLabel');

  function applyFontScale(scale) {
    const isLarge = scale === 'large';
    htmlEl.dataset.fontScale = isLarge ? 'large' : 'normal';
    if (fontBtn) {
      fontBtn.classList.toggle('is-active', isLarge);
      fontBtn.setAttribute('aria-pressed', isLarge ? 'true' : 'false');
      fontBtn.setAttribute('title', isLarge ? '目前為大字模式，點擊還原標準字級' : '切換大字閱讀模式（標準／放大）');
    }
    if (fontLabel) fontLabel.textContent = isLarge ? 'A-' : 'A+';
    try { localStorage.setItem(FONT_KEY, isLarge ? 'large' : 'normal'); } catch (_) {}
  }

  let savedFontScale = 'normal';
  try {
    savedFontScale = localStorage.getItem(FONT_KEY) === 'large' ? 'large' : 'normal';
  } catch (_) {}
  applyFontScale(savedFontScale);

  if (fontBtn) {
    fontBtn.addEventListener('click', () => {
      applyFontScale(htmlEl.dataset.fontScale === 'large' ? 'normal' : 'large');
    });
  }

  /* ------------------------------------------------------------------
     2. Read Progress, Capsule Nav Scroll-Spy & 6-Hour Sky Progression
  ------------------------------------------------------------------ */
  const progressBar = document.getElementById('readProgressBar');
  const navPills = Array.from(document.querySelectorAll('.nav-pill[data-nav]'));
  const observedSections = Array.from(document.querySelectorAll('#footprint-map, section.chapter, #passport'));

  function setActiveNav(id) {
    navPills.forEach(a => {
      const on = a.dataset.nav === id;
      a.classList.toggle('is-active', on);
      if (on) a.scrollIntoView({ behavior: 'auto', block: 'nearest', inline: 'center' });
    });
  }

  window.addEventListener('scroll', () => {
    const docH = document.documentElement.scrollHeight - window.innerHeight;
    const pct = docH > 0 ? Math.min(100, Math.max(0, (window.scrollY / docH) * 100)) : 0;
    if (progressBar) progressBar.style.width = pct.toFixed(1) + '%';
    if (docH > 0 && window.scrollY >= docH - 140) {
      htmlEl.dataset.sky = 'day';
      setActiveNav('passport');
    }
  }, { passive: true });

  // Lazy video poster & portrait blurred backdrop hydration (cuts 4G startup contention while preventing black frames)
  function hydrateVideoPoster(vid) {
    if (!vid) return;
    const p = vid.getAttribute('data-poster');
    if (p && !vid.getAttribute('poster')) {
      vid.setAttribute('poster', p);
    }
    const stage = vid.closest('.video-stage-port[data-poster-bg]');
    if (stage && !stage.style.getPropertyValue('--poster-bg')) {
      const bg = stage.getAttribute('data-poster-bg');
      if (bg) stage.style.setProperty('--poster-bg', `url('${bg}')`);
    }
  }
  const lazyVideos = Array.from(document.querySelectorAll('video[data-poster]'));
  if ('IntersectionObserver' in window && lazyVideos.length) {
    const posterIO = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (!e.isIntersecting) return;
        hydrateVideoPoster(e.target);
        posterIO.unobserve(e.target);
      });
    }, { rootMargin: '650px 0px', threshold: 0.01 });
    lazyVideos.forEach(v => {
      posterIO.observe(v);
      v.addEventListener('pointerenter', () => hydrateVideoPoster(v), { once: true });
      v.addEventListener('touchstart', () => hydrateVideoPoster(v), { once: true, passive: true });
      v.addEventListener('play', () => hydrateVideoPoster(v), { once: true });
    });
  } else {
    lazyVideos.forEach(hydrateVideoPoster);
  }

  /* ------------------------------------------------------------------
     2b. No.32 (P137) Couple Selfie Keepsake Sparkle Interaction
  ------------------------------------------------------------------ */
  const COUPLE_KEY = 'mabu-couple-keepsake-v1';
  const coupleCard = document.querySelector('.polaroid-couple');
  const coupleBtn = document.getElementById('coupleKeepsakeBtn');
  const coupleTxt = document.getElementById('coupleKeepsakeText');
  const coupleSparkles = document.getElementById('coupleSparkleLayer');

  function burstCoupleSparkles() {
    if (!coupleSparkles || reducedMotion) return;
    const glyphs = ['✦', '♡', '✧', '💛', '✦', '♡'];
    glyphs.forEach((g, i) => {
      const sp = document.createElement('span');
      sp.className = 'couple-particle';
      sp.textContent = g;
      sp.style.left = (16 + i * 13 + (i % 2) * 4) + '%';
      sp.style.setProperty('--dx', ((i % 2 === 0 ? -1 : 1) * (12 + i * 4)) + 'px');
      sp.style.animationDelay = (i * 0.08) + 's';
      coupleSparkles.appendChild(sp);
      setTimeout(() => sp.remove(), 1700);
    });
  }

  function applyCoupleState(saved, animate) {
    if (coupleCard) coupleCard.classList.toggle('is-cherished', saved);
    if (coupleBtn) {
      coupleBtn.classList.toggle('is-active', saved);
      coupleBtn.setAttribute('aria-pressed', saved ? 'true' : 'false');
      const ic = coupleBtn.querySelector('.couple-heart-ic');
      if (ic) ic.textContent = saved ? '♥' : '♡';
    }
    if (coupleTxt) coupleTxt.textContent = saved ? '已珍藏這張兩人合照' : '珍藏兩人時刻';
    if (saved && animate) burstCoupleSparkles();
    try { localStorage.setItem(COUPLE_KEY, saved ? '1' : '0'); } catch (_) {}
  }

  if (coupleBtn) {
    let initSaved = false;
    try { initSaved = localStorage.getItem(COUPLE_KEY) === '1'; } catch (_) {}
    applyCoupleState(initSaved, false);
    coupleBtn.addEventListener('click', e => {
      e.stopPropagation();
      const next = coupleBtn.getAttribute('aria-pressed') !== 'true';
      applyCoupleState(next, next);
    });
  }

  /* ------------------------------------------------------------------
     3. 《尋光護照》 6-Stamp Vintage Collector
  ------------------------------------------------------------------ */
  const STAMP_KEY = 'mabu-passport-stamps-v1';
  const chapterEls = Array.from(document.querySelectorAll('section.chapter'));
  const miniCount = document.getElementById('passportMiniCount');
  const fullCount = document.getElementById('passportCounter');
  const stampToast = document.getElementById('stampToast');
  let toastTimer = null;

  let collected = new Set();
  try {
    const raw = JSON.parse(localStorage.getItem(STAMP_KEY) || '[]');
    if (Array.isArray(raw)) raw.forEach(id => collected.add(id));
  } catch (_) {}

  function renderPassport() {
    chapterEls.forEach(ch => {
      const cid = ch.dataset.chapter;
      const slot = document.querySelector(`[data-stamp-slot="${cid}"]`);
      const done = collected.has(cid);
      if (slot) {
        slot.classList.toggle('is-stamped', done);
        const st = slot.querySelector('.stamp-state');
        if (st) st.textContent = done ? '已蓋章 ✓' : '尚未集章';
      }
    });
    const n = collected.size;
    if (miniCount) miniCount.textContent = `${n}/6`;
    if (fullCount) fullCount.textContent = n === 6 ? '🎉 已收集 6 / 6 枚（尋光完成！）' : `已收集 ${n} / 6 枚`;
  }

  function showStampToast(msg) {
    if (!stampToast) return;
    stampToast.textContent = msg;
    stampToast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { stampToast.hidden = true; }, 2600);
  }

  function earnStamp(chEl, silent) {
    const cid = chEl.dataset.chapter;
    if (!cid || collected.has(cid)) return;
    collected.add(cid);
    try { localStorage.setItem(STAMP_KEY, JSON.stringify(Array.from(collected))); } catch (_) {}
    renderPassport();
    if (!silent) {
      showStampToast(`🎟️ 尋光護照蓋章：${chEl.dataset.stampIcon} ${chEl.dataset.stampName}（${collected.size}/6）`);
    }
  }

  const stampAllBtn = document.getElementById('passportStampAll');
  if (stampAllBtn) {
    stampAllBtn.addEventListener('click', () => {
      chapterEls.forEach(ch => earnStamp(ch, true));
      showStampToast('🎉 六枚《尋光護照》森林印章已全部蓋滿！');
    });
  }
  renderPassport();

  if ('IntersectionObserver' in window) {
    const spyIO = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (!e.isIntersecting) return;
        const id = e.target.id;
        setActiveNav(id);
        if (e.target.dataset.sky) {
          htmlEl.dataset.sky = e.target.dataset.sky;
        } else if (id === 'footprint-map') {
          htmlEl.dataset.sky = 'day';
        }
        if (e.target.classList.contains('chapter')) {
          earnStamp(e.target, false);
        }
      });
    }, { rootMargin: '-28% 0px -52% 0px', threshold: 0.01 });
    observedSections.forEach(s => spyIO.observe(s));
  }

  /* ------------------------------------------------------------------
     4. Expandable Per-Chapter Photo Pouches
  ------------------------------------------------------------------ */
  document.querySelectorAll('.pouch-toggle').forEach(btn => {
    btn.addEventListener('click', () => {
      const targetId = btn.getAttribute('aria-controls');
      const drawer = targetId ? document.getElementById(targetId) : null;
      if (!drawer) return;
      const opening = btn.getAttribute('aria-expanded') !== 'true';
      btn.setAttribute('aria-expanded', opening ? 'true' : 'false');
      drawer.hidden = !opening;
    });
  });

  /* ------------------------------------------------------------------
     5. Interactive Feature A: 美美《Bad》抖胸 2-Frame Flip Card (P120 <-> P121)
  ------------------------------------------------------------------ */
  const badCard = document.getElementById('badFlipCard');
  const badTap = document.getElementById('badTapZone');
  const badFlipBtn = document.getElementById('badFlipBtn');
  const badDanceBtn = document.getElementById('badDanceBtn');
  const badFramePill = document.getElementById('badFramePill');
  const badCapText = document.getElementById('badCapText');
  const badTime = badCard?.dataset.time || '12:50';
  const badMeta = [
    { pill: `第 1 格 · ${badTime}`, cap: '吃飽精神來了，美美突然在野餐墊上跳起《Bad》的抖胸。' },
    { pill: `第 2 格 · ${badTime}`, cap: '這張也是《Bad》抖胸連拍，瞇眼表情超好笑。' },
  ];
  let badFrame = 0;
  let badTimer = null;

  function setBadFrame(f) {
    badFrame = f % 2;
    if (badCard) badCard.dataset.frame = String(badFrame);
    if (badFramePill) badFramePill.textContent = badMeta[badFrame].pill;
    if (badCapText) badCapText.textContent = badMeta[badFrame].cap;
    if (badFlipBtn) badFlipBtn.textContent = `👆 切換動作（${badFrame + 1} / 2）`;
  }
  function stopBadDance() {
    if (badTimer) { clearInterval(badTimer); badTimer = null; }
    if (badDanceBtn) {
      badDanceBtn.setAttribute('aria-pressed', 'false');
      badDanceBtn.textContent = '💃 連拍抖胸';
    }
  }
  if (badTap) {
    badTap.addEventListener('click', () => { stopBadDance(); setBadFrame(badFrame + 1); });
    badTap.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); stopBadDance(); setBadFrame(badFrame + 1); }
    });
  }
  if (badFlipBtn) badFlipBtn.addEventListener('click', () => { stopBadDance(); setBadFrame(badFrame + 1); });
  if (badDanceBtn) {
    badDanceBtn.addEventListener('click', () => {
      if (badTimer) {
        stopBadDance();
      } else {
        badDanceBtn.setAttribute('aria-pressed', 'true');
        badDanceBtn.textContent = '⏸ 暫停抖胸';
        setBadFrame(badFrame + 1);
        badTimer = setInterval(() => setBadFrame(badFrame + 1), 380);
      }
    });
  }

  /* ------------------------------------------------------------------
     6. Interactive Feature B: 愛心沙坑全景 ⇄ 貫通隧道 Compare Slider
  ------------------------------------------------------------------ */
  const sandCompare = document.getElementById('sandCompare');
  const sandRange = document.getElementById('sandRange');
  const sandBtns = Array.from(document.querySelectorAll('[data-compare-set]'));
  function setSandSplit(val) {
    const v = Math.min(96, Math.max(4, Number(val)));
    if (sandCompare) sandCompare.style.setProperty('--split', v + '%');
    if (sandRange) sandRange.value = String(v);
    if (sandBtns.length) {
      let bestBtn = null;
      let bestDiff = Infinity;
      sandBtns.forEach(b => {
        const d = Math.abs(Number(b.dataset.compareSet) - v);
        if (d < bestDiff) { bestDiff = d; bestBtn = b; }
      });
      sandBtns.forEach(b => {
        const active = b === bestBtn && bestDiff <= 15;
        b.classList.toggle('craft-btn-primary', active);
        b.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
    }
  }
  if (sandRange) {
    sandRange.addEventListener('input', () => setSandSplit(sandRange.value));
  }
  sandBtns.forEach(b => {
    b.addEventListener('click', () => setSandSplit(b.dataset.compareSet));
  });
  setSandSplit(52);

  /* ------------------------------------------------------------------
     7. Interactive Feature C: 枯草找青蛙 True 2.2x Spotlight Magnifier (P274)
  ------------------------------------------------------------------ */
  const frogStage = document.getElementById('frogStage');
  const frogLens = document.getElementById('frogLens');
  const frogHintBtn = document.getElementById('frogHintBtn');
  const FROG_ZOOM = 2.2;

  function moveFrogLens(pctX, pctY) {
    if (!frogStage || !frogLens) return;
    const x = Math.min(96, Math.max(4, pctX));
    const y = Math.min(96, Math.max(4, pctY));
    const sw = frogStage.clientWidth || 560;
    const sh = frogStage.clientHeight || 380;
    const lw = frogLens.offsetWidth || 126;
    const lh = frogLens.offsetHeight || 126;
    const bgW = sw * FROG_ZOOM;
    const bgH = sh * FROG_ZOOM;
    const bgX = -((x / 100) * bgW - lw / 2);
    const bgY = -((y / 100) * bgH - lh / 2);
    frogLens.style.left = x + '%';
    frogLens.style.top = y + '%';
    frogLens.style.backgroundSize = `${bgW.toFixed(1)}px ${bgH.toFixed(1)}px`;
    frogLens.style.backgroundPosition = `${bgX.toFixed(1)}px ${bgY.toFixed(1)}px`;
    frogStage.dataset.active = 'true';
  }
  if (frogStage) {
    frogStage.addEventListener('pointermove', e => {
      const r = frogStage.getBoundingClientRect();
      moveFrogLens(((e.clientX - r.left) / r.width) * 100, ((e.clientY - r.top) / r.height) * 100);
    });
    frogStage.addEventListener('pointerleave', () => {
      if (!frogStage.classList.contains('show-hint')) frogStage.dataset.active = 'false';
    });
    frogStage.addEventListener('click', e => {
      const r = frogStage.getBoundingClientRect();
      moveFrogLens(((e.clientX - r.left) / r.width) * 100, ((e.clientY - r.top) / r.height) * 100);
    });
    window.addEventListener('resize', () => {
      if (frogStage.classList.contains('show-hint')) {
        moveFrogLens(Number(frogStage.dataset.fx || 47), Number(frogStage.dataset.fy || 58));
      }
    }, { passive: true });
  }
  if (frogHintBtn && frogStage) {
    frogHintBtn.addEventListener('click', () => {
      const on = !frogStage.classList.contains('show-hint');
      frogStage.classList.toggle('show-hint', on);
      frogHintBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
      frogHintBtn.textContent = on ? '🐸 已聚焦小青蛙' : '🔍 聚焦小青蛙';
      if (on) {
        moveFrogLens(Number(frogStage.dataset.fx || 47), Number(frogStage.dataset.fy || 58));
      } else {
        frogStage.dataset.active = 'false';
      }
    });
  }

  /* ------------------------------------------------------------------
     8. V17 Cinema Glass Subtitles + Progress Bar + Clickable Transcript
  ------------------------------------------------------------------ */
  const v17Video = document.getElementById('v17Video');
  const v17Layer = document.getElementById('v17CinemaLayer');
  const v17Pill = document.getElementById('v17CinemaPill');
  const v17Text = document.getElementById('v17CinemaText');
  const v17Progress = document.getElementById('v17SubProgress');
  const v17Toggle = document.getElementById('v17SubToggle');
  const cueChips = Array.from(document.querySelectorAll('#v17Transcript .cue-chip'));
  let v17Cues = [];
  try { v17Cues = JSON.parse(document.getElementById('v17-cues-data')?.textContent || '[]'); } catch (_) {}

  let subEnabled = true;
  let lastCueIdx = -2;

  function syncNativeTrackMode() {
    if (!v17Video || !v17Video.textTracks || !v17Video.textTracks.length) return;
    const isFS = document.fullscreenElement === v17Video;
    // Inline: hide native track so our Cinema Glass Pill renders cleanly without duplicate captions
    // Fullscreen: hand back to native track if subtitles are enabled
    v17Video.textTracks[0].mode = (isFS && subEnabled) ? 'showing' : 'hidden';
  }

  function pulseSubtitlePill() {
    if (!v17Pill || reducedMotion) return;
    v17Pill.classList.remove('is-cue-pulse');
    void v17Pill.offsetWidth;
    v17Pill.classList.add('is-cue-pulse');
  }

  function updateV17Subtitle() {
    if (!v17Video || !v17Pill || !v17Text) return;
    const t = v17Video.currentTime || 0;
    const idx = v17Cues.findIndex(c => t >= c.start && t <= c.end);
    cueChips.forEach((chip, i) => chip.classList.toggle('is-current', i === idx));
    if (idx !== -1) {
      const cue = v17Cues[idx];
      v17Pill.dataset.empty = 'false';
      v17Text.textContent = cue.text;
      if (idx !== lastCueIdx) { lastCueIdx = idx; pulseSubtitlePill(); }
      if (v17Progress) {
        const span = Math.max(0.1, cue.end - cue.start);
        const pct = Math.min(100, Math.max(0, ((t - cue.start) / span) * 100));
        v17Progress.style.width = pct.toFixed(1) + '%';
      }
    } else if (v17Video.paused && t < 0.2) {
      lastCueIdx = -1;
      v17Pill.dataset.empty = 'true';
      v17Text.textContent = '點擊播放・同步顯示現場對話字幕';
      if (v17Progress) v17Progress.style.width = '0%';
    } else {
      lastCueIdx = -1;
      v17Pill.dataset.empty = 'true';
      v17Text.textContent = '（荷花池畔現場收音）';
      if (v17Progress) v17Progress.style.width = '0%';
    }
  }

  let pendingSeek = null;

  if (v17Video) {
    v17Video.addEventListener('loadedmetadata', () => {
      syncNativeTrackMode();
      if (pendingSeek !== null) {
        v17Video.currentTime = pendingSeek;
        pendingSeek = null;
      }
    });
    v17Video.addEventListener('play', syncNativeTrackMode);
    v17Video.addEventListener('timeupdate', updateV17Subtitle);
    document.addEventListener('fullscreenchange', syncNativeTrackMode);
  }
  if (v17Toggle && v17Layer) {
    v17Toggle.addEventListener('click', () => {
      subEnabled = !subEnabled;
      v17Toggle.setAttribute('aria-pressed', subEnabled ? 'true' : 'false');
      v17Toggle.textContent = subEnabled ? '字幕：開' : '字幕：關';
      v17Layer.classList.toggle('is-hidden', !subEnabled);
      syncNativeTrackMode();
    });
  }
  cueChips.forEach((chip, idx) => {
    chip.addEventListener('click', () => {
      if (!v17Video) return;
      const target = Number(chip.dataset.seek || 0) + 0.05;
      cueChips.forEach((c, i) => c.classList.toggle('is-current', i === idx));
      if (v17Pill && v17Text && v17Cues[idx]) {
        v17Pill.dataset.empty = 'false';
        v17Text.textContent = v17Cues[idx].text;
        lastCueIdx = idx;
        pulseSubtitlePill();
        if (v17Progress) v17Progress.style.width = '12%';
      }
      if (v17Video.readyState >= 1) {
        v17Video.currentTime = target;
      } else {
        pendingSeek = target;
      }
      v17Video.play().catch(() => {});
    });
  });

  /* ------------------------------------------------------------------
     8b. Progressive-Enhancement Scroll Reveal (Respects Reduced Motion)
  ------------------------------------------------------------------ */
  const revealCards = Array.from(document.querySelectorAll('.reveal-card'));
  if (!reducedMotion && 'IntersectionObserver' in window && revealCards.length) {
    htmlEl.classList.add('has-reveal');
    const revIO = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (!e.isIntersecting) return;
        e.target.classList.add('is-revealed');
        revIO.unobserve(e.target);
      });
    }, { rootMargin: '0px 0px -4% 0px', threshold: 0.02 });
    revealCards.forEach(el => {
      if (el.closest('.pouch-drawer')) {
        el.classList.add('is-revealed');
      } else {
        revIO.observe(el);
      }
    });
  }

  // Pause other videos when one starts playing
  const allVideos = Array.from(document.querySelectorAll('video'));
  allVideos.forEach(vid => {
    vid.addEventListener('play', () => {
      allVideos.forEach(o => { if (o !== vid && !o.paused) o.pause(); });
    });
  });

  /* ------------------------------------------------------------------
     9. Ch.6 Warm String-Light Bokeh Particles (Respects Reduced Motion)
  ------------------------------------------------------------------ */
  const lanternCanvas = document.getElementById('lanternCanvas');
  if (lanternCanvas && !reducedMotion) {
    const ctx = lanternCanvas.getContext('2d');
    const ch6 = document.getElementById('ch6');
    let W = 0, H = 0, running = false, rafId = null;
    const orbs = Array.from({ length: 24 }, (_, i) => ({
      x: (i * 0.6180339 % 1),
      y: ((i * 0.381966 + 0.1) % 1),
      r: 3 + (i % 5) * 2.2,
      vy: 0.00018 + (i % 4) * 0.00009,
      phase: i * 1.1,
    }));

    function resizeLantern() {
      if (!ch6) return;
      W = lanternCanvas.width = ch6.clientWidth;
      H = lanternCanvas.height = ch6.clientHeight;
    }
    function drawLantern(ts) {
      if (!running || !ctx) return;
      ctx.clearRect(0, 0, W, H);
      orbs.forEach(o => {
        o.y -= o.vy;
        if (o.y < -0.05) o.y = 1.05;
        const px = (o.x + Math.sin(ts * 0.0004 + o.phase) * 0.015) * W;
        const py = o.y * H;
        const alpha = 0.22 + 0.18 * Math.sin(ts * 0.0014 + o.phase);
        const grad = ctx.createRadialGradient(px, py, 0, px, py, o.r * 3.2);
        grad.addColorStop(0, `rgba(255, 224, 140, ${alpha.toFixed(2)})`);
        grad.addColorStop(0.5, `rgba(240, 190, 82, ${(alpha * 0.45).toFixed(2)})`);
        grad.addColorStop(1, 'rgba(240, 190, 82, 0)');
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(px, py, o.r * 3.2, 0, Math.PI * 2);
        ctx.fill();
      });
      rafId = requestAnimationFrame(drawLantern);
    }

    resizeLantern();
    window.addEventListener('resize', resizeLantern, { passive: true });
    if ('IntersectionObserver' in window && ch6) {
      new IntersectionObserver(entries => {
        const vis = entries[0]?.isIntersecting;
        if (vis && !running) { running = true; resizeLantern(); rafId = requestAnimationFrame(drawLantern); }
        else if (!vis && running) { running = false; if (rafId) cancelAnimationFrame(rafId); }
      }, { threshold: 0.01 }).observe(ch6);
    }
  }

  /* ------------------------------------------------------------------
     10. Fullscreen Lightbox (All 81 Photos + Keyboard + Touch Swipe + Zoom)
  ------------------------------------------------------------------ */
  let LB_ITEMS = [];
  try { LB_ITEMS = JSON.parse(document.getElementById('lightbox-data')?.textContent || '[]'); } catch (_) {}

  const lb = document.getElementById('lightbox');
  const lbImg = document.getElementById('lbImg');
  const lbCounter = document.getElementById('lbCounter');
  const lbMeta = document.getElementById('lbMeta');
  const lbCap = document.getElementById('lbCap');
  const lbZoom = document.getElementById('lbZoom');
  const lbClose = document.getElementById('lbClose');
  const lbPrev = document.getElementById('lbPrev');
  const lbNext = document.getElementById('lbNext');
  const lbBackdrop = document.getElementById('lbBackdrop');
  const lbStage = document.getElementById('lbStage');
  const lbImgWrap = lbStage?.querySelector('.lb-img-wrap');

  let lbIdx = 0;

  function resetLbScroll() {
    if (lbImgWrap) {
      lbImgWrap.scrollTop = 0;
      lbImgWrap.scrollLeft = 0;
    }
  }

  function renderLb() {
    const item = LB_ITEMS[lbIdx];
    if (!item || !lbImg) return;
    lbImg.src = item.src;
    lbImg.alt = item.caption;
    lbImg.width = item.w;
    lbImg.height = item.h;
    if (lbCounter) lbCounter.textContent = `${lbIdx + 1} / ${LB_ITEMS.length}`;
    if (lbMeta) lbMeta.textContent = `${item.time} · ${item.srcLabel}`;
    if (lbCap) lbCap.textContent = item.caption;
    resetLbScroll();
  }

  function openLb(index) {
    if (!lb || !LB_ITEMS.length) return;
    lbIdx = ((index % LB_ITEMS.length) + LB_ITEMS.length) % LB_ITEMS.length;
    lb.classList.remove('is-zoomed');
    if (lbZoom) lbZoom.textContent = '放大';
    renderLb();
    window.scrollTo({ top: window.scrollY, left: 0, behavior: 'instant' });
    lb.hidden = false;
    htmlEl.style.overflow = 'hidden';
    document.body.style.overflow = 'hidden';
  }
  function closeLb() {
    if (!lb) return;
    lb.hidden = true;
    lb.classList.remove('is-zoomed');
    htmlEl.style.overflow = '';
    document.body.style.overflow = '';
  }

  document.querySelectorAll('.polaroid[data-lb-index]').forEach(el => {
    const open = () => openLb(Number(el.dataset.lbIndex));
    el.addEventListener('click', open);
    el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(); } });
  });
  document.querySelectorAll('[data-open-lb]').forEach(btn => {
    btn.addEventListener('click', e => {
      e.stopPropagation();
      openLb(Number(btn.dataset.openLb));
    });
  });

  if (lbPrev) lbPrev.addEventListener('click', () => { lbIdx = (lbIdx - 1 + LB_ITEMS.length) % LB_ITEMS.length; renderLb(); });
  if (lbNext) lbNext.addEventListener('click', () => { lbIdx = (lbIdx + 1) % LB_ITEMS.length; renderLb(); });
  if (lbClose) lbClose.addEventListener('click', closeLb);
  if (lbBackdrop) lbBackdrop.addEventListener('click', closeLb);
  if (lbZoom) {
    lbZoom.addEventListener('click', () => {
      const z = lb.classList.toggle('is-zoomed');
      lbZoom.textContent = z ? '還原' : '放大';
      resetLbScroll();
    });
  }
  if (lbImg) {
    lbImg.addEventListener('click', () => {
      if (lb.classList.contains('is-zoomed')) {
        lb.classList.remove('is-zoomed');
        if (lbZoom) lbZoom.textContent = '放大';
        resetLbScroll();
      }
    });
  }

  document.addEventListener('keydown', e => {
    if (!lb || lb.hidden) return;
    if (e.key === 'Escape') closeLb();
    else if (e.key === 'ArrowLeft') { lbIdx = (lbIdx - 1 + LB_ITEMS.length) % LB_ITEMS.length; renderLb(); }
    else if (e.key === 'ArrowRight') { lbIdx = (lbIdx + 1) % LB_ITEMS.length; renderLb(); }
  });

  // Touch swipe inside lightbox
  let swipeX = null;
  if (lbStage) {
    lbStage.addEventListener('touchstart', e => { swipeX = e.touches[0].clientX; }, { passive: true });
    lbStage.addEventListener('touchend', e => {
      if (swipeX === null || lb.classList.contains('is-zoomed')) return;
      const dx = e.changedTouches[0].clientX - swipeX;
      swipeX = null;
      if (Math.abs(dx) > 48) {
        lbIdx = dx < 0 ? (lbIdx + 1) % LB_ITEMS.length : (lbIdx - 1 + LB_ITEMS.length) % LB_ITEMS.length;
        renderLb();
      }
    }, { passive: true });
  }
})();
