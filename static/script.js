/* ══════════════════════════════════════════════════════════
   1. PERFORMANCE-OPTIMIZED AMBIENT EFFECTS
   ══════════════════════════════════════════════════════════ */
let isSystemPaused = false;
document.addEventListener('visibilitychange', () => { 
    isSystemPaused = document.hidden; 
    document.body.classList.toggle('system-paused', isSystemPaused);
});

(function initParticles() {
    const canvas = document.getElementById('particle-canvas'); if (!canvas) return;
    const ctx = canvas.getContext('2d');
    function resize() { canvas.width = window.innerWidth; canvas.height = window.innerHeight; }
    resize(); window.addEventListener('resize', resize);
    
    const PARTICLE_COUNT = window.innerWidth < 768 ? 40 : 90;
    const particles = [];
    function Particle(randomY) { this.init(randomY); }

    Particle.prototype.init = function(randomY) {
        this.x = Math.random() * canvas.width; this.y = randomY ? Math.random() * canvas.height : canvas.height + 6;
        this.size = Math.random() * 1.3 + 0.25; this.speedY = Math.random() * 0.22 + 0.04; this.speedX = (Math.random() - 0.5) * 0.08;
        this.baseOpacity = Math.random() * 0.45 + 0.08; this.glowing = false; this.glowPhase = 0;
        this.glowDuration = Math.random() * 1400 + 700; this.glowStart = 0; this.lastGlowEnd = performance.now(); this.nextGlowIn = Math.random() * 9000 + 2500;
    };

    Particle.prototype.update = function(now) {
        this.y -= this.speedY; this.x += this.speedX;
        if (this.y < -6 || this.x < -12 || this.x > canvas.width + 12) this.init(false);
        if (!this.glowing && now - this.lastGlowEnd > this.nextGlowIn) { this.glowing = true; this.glowStart = now; }
        if (this.glowing) {
            this.glowPhase = (now - this.glowStart) / this.glowDuration;
            if (this.glowPhase >= 1) { this.glowing = false; this.lastGlowEnd = now; this.nextGlowIn = Math.random() * 14000 + 4000; this.glowPhase = 0; }
        }
    };

    Particle.prototype.draw = function() {
        let intensity = this.glowing ? Math.sin(this.glowPhase * Math.PI) : 0;
        let opacity = this.baseOpacity + intensity * 0.85; let size = this.size + intensity * 2.2;
        if (intensity > 0.08) {
            let grad = ctx.createRadialGradient(this.x, this.y, 0, this.x, this.y, size * 6);
            grad.addColorStop(0, `rgba(56,189,248,${intensity * 0.28})`); grad.addColorStop(0.45, `rgba(167,139,250,${intensity * 0.1})`); grad.addColorStop(1, 'transparent');
            ctx.fillStyle = grad; ctx.beginPath(); ctx.arc(this.x, this.y, size * 6, 0, Math.PI * 2); ctx.fill();
        }
        let r = Math.round(190 + intensity * 55); let g = Math.round(215 + intensity * 25);
        ctx.fillStyle = `rgba(${r},${g},255,${Math.min(opacity, 1)})`; ctx.beginPath(); ctx.arc(this.x, this.y, size, 0, Math.PI * 2); ctx.fill();
    };

    for (let i = 0; i < PARTICLE_COUNT; i++) particles.push(new Particle(true));
    function animate(now) {
        requestAnimationFrame(animate); if (isSystemPaused) return; 
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        for (let j = 0; j < particles.length; j++) { particles[j].update(now); particles[j].draw(); }
    }
    requestAnimationFrame(animate);
})();

(function initCursorTrail() {
    const trail = document.getElementById('cursor-trail'); if (!trail) return;
    trail.style.display = 'block'; let mouseX = 0, mouseY = 0, trailX = 0, trailY = 0;
    document.addEventListener('mousemove', e => { mouseX = e.clientX; mouseY = e.clientY; });
    function animate() {
        requestAnimationFrame(animate); if (isSystemPaused) return;
        trailX += (mouseX - trailX) * 0.075; trailY += (mouseY - trailY) * 0.075;
        trail.style.left = trailX + 'px'; trail.style.top = trailY + 'px'; 
    }
    animate();
})();

/* ══════════════════════════════════════════════════════════
   2. CONFIGURATIONS & PRESETS
   ══════════════════════════════════════════════════════════ */

const STYLE_CONFIG = {
    neural:   { usesThemeVars: true,  bg: '#020617' },
    chaos:    { usesThemeVars: false, bg: '#0a0208' },
    terminal: { usesThemeVars: false, bg: '#050505' },
    aurora:   { usesThemeVars: false, bg: '#0f172a' },
    grid:     { usesThemeVars: false, bg: '#020617' },
    burst:    { usesThemeVars: false, bg: '#1e1b4b' },
    glass:    { usesThemeVars: false, bg: '#e2e8f0' },
    arcane:   { usesThemeVars: false, bg: '#170f23' }
};

const PRESETS = {
    cyberpunk: { style: 'chaos', animTxt: 'glitch', animBg: 'noise', format: 'portrait', layout: 'balanced', customColor: '#00ffcc' },
    minimal: { style: 'glass', animTxt: 'cascade', animBg: 'none', format: 'square', layout: 'expanded', customColor: null },
    hacker: { style: 'terminal', animTxt: 'typewriter', animBg: 'rain', format: 'landscape', layout: 'compact', customColor: null }
};

const ARCH_HEX = { "Chaos Coder": "#f472b6", "Pythonic Wizard": "#a78bfa", "Architect": "#38bdf8", "Speedster": "#fbbf24", "Tinkerer": "#38bdf8", "Minimalist": "#94a3b8", "Overthinker": "#a78bfa", "Balanced Engineer": "#38bdf8", "Overengineer": "#f472b6", "Storyteller": "#a78bfa", "Pragmatist": "#34d399", "Control Freak": "#f87171", "Perfectionist": "#facc15", "Apprentice": "#94a3b8", "Monolith Coder": "#64748b", "Console Cowboy": "#fb923c", "Bunker Builder": "#22c55e", "Kitchen Sink Engineer": "#e879f9", "The Improviser": "#f97316" };
const SIG_HEX = { "Chaos Coder": "#f472b6", "Pythonic Wizard": "#a78bfa", "Architect": "#38bdf8", "Speedster": "#fbbf24", "Tinkerer": "#38bdf8", "Minimalist": "#94a3b8", "Overthinker": "#a78bfa", "Balanced Engineer": "#38bdf8", "Overengineer": "#f472b6", "Storyteller": "#a78bfa", "Pragmatist": "#34d399", "Control Freak": "#f87171", "Perfectionist": "#facc15", "Apprentice": "#94a3b8", "Monolith Coder": "#64748b", "Console Cowboy": "#fb923c", "Bunker Builder": "#22c55e", "Kitchen Sink Engineer": "#e879f9", "The Improviser": "#f97316" };
const DIMS = { 'square':[600,600], 'portrait':[600,900], 'landscape':[1200,630], 'story':[1080,1920], 'mini':[400,400] };

const STYLE_LABELS = { neural: 'Neural', chaos: 'Chaos', terminal: 'Terminal', aurora: 'Aurora', grid: 'Data Grid', burst: 'Signal Burst', glass: 'Glass', arcane: 'Arcane' };
const PRESET_LABELS = { cyberpunk: 'Cyberpunk', minimal: 'Minimal Clean', hacker: 'Glitch Hacker' };
const FORMAT_LABELS = { square: 'Square', portrait: 'Portrait', landscape: 'Landscape', story: 'Story', mini: 'Mini' };
const PRESET_LIVE_FX = { cyberpunk: 'noise', minimal: null, hacker: null };

const RADAR_AXES = ['Structure', 'Caution', 'Velocity', 'Expression', 'Complexity', 'Elegance'];

let currentProfile = null;

/* ── Live-preview swatches for the Visual Identity Engine controls ── */
function buildStyleSwatchCanvas(styleKey, colorOverride) {
    const canvas = document.createElement('span');
    canvas.className = `swatch-canvas style-${styleKey}`;
    if (colorOverride) { canvas.style.setProperty('--theme-hex', colorOverride); canvas.style.setProperty('--theme-sig', colorOverride); }
    canvas.style.setProperty('--sc-intensity', '0.55');

    const bg = document.createElement('span'); bg.className = 'sc-layer-bg'; canvas.appendChild(bg);
    const fx = document.createElement('span'); fx.className = 'sc-layer-fx'; canvas.appendChild(fx);

    const mock = document.createElement('span'); mock.className = 'swatch-mock sc-layer-content';
    const bar1 = document.createElement('span'); bar1.className = 'swatch-bar wide sc-primary';
    const bar2 = document.createElement('span'); bar2.className = 'swatch-bar narrow sc-secondary';
    const bar3 = document.createElement('span'); bar3.className = 'swatch-bar accent sc-signature';
    mock.append(bar1, bar2, bar3);
    canvas.appendChild(mock);
    return canvas;
}

function renderSwatchRow(containerId, keys, dataAttr, labelMap, opts = {}) {
    const row = document.getElementById(containerId); if (!row) return;
    const frag = document.createDocumentFragment();
    keys.forEach(key => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'ctrl-btn swatch-btn';
        btn.setAttribute(`data-${dataAttr}`, key);

        const visualStyle = (opts.styleFor ? opts.styleFor(key) : key);
        const colorOverride = opts.colorFor ? opts.colorFor(key) : null;
        const canvas = buildStyleSwatchCanvas(visualStyle, colorOverride);
        if (opts.liveFxFor) {
            const fx = opts.liveFxFor(key);
            if (fx) canvas.classList.add(`anim-bg-${fx}`);
        }
        btn.appendChild(canvas);

        const label = document.createElement('span'); label.className = 'swatch-label-text'; label.innerText = labelMap[key] || key;
        btn.appendChild(label);
        frag.appendChild(btn);
    });
    row.innerHTML = ''; row.appendChild(frag);
}

function renderFormatSwatches() {
    const row = document.getElementById('format-row'); if (!row) return;
    const frag = document.createDocumentFragment();
    const MAX_DIM = 34;
    Object.keys(FORMAT_LABELS).forEach(key => {
        const [w, h] = DIMS[key];
        const scale = MAX_DIM / Math.max(w, h);
        const btn = document.createElement('button');
        btn.type = 'button'; btn.className = 'ctrl-btn swatch-btn format-swatch';
        btn.setAttribute('data-format', key);

        const wrap = document.createElement('span'); wrap.className = 'format-icon-wrap';
        const icon = document.createElement('span'); icon.className = 'format-icon';
        icon.style.width = `${Math.max(6, Math.round(w * scale))}px`;
        icon.style.height = `${Math.max(6, Math.round(h * scale))}px`;
        wrap.appendChild(icon); btn.appendChild(wrap);

        const label = document.createElement('span'); label.className = 'swatch-label-text'; label.innerText = FORMAT_LABELS[key];
        btn.appendChild(label);
        frag.appendChild(btn);
    });
    row.innerHTML = ''; row.appendChild(frag);
}

function renderControlPreviews() {
    renderSwatchRow('style-row', Object.keys(STYLE_LABELS), 'style', STYLE_LABELS);
    renderSwatchRow('preset-row', Object.keys(PRESET_LABELS), 'preset', PRESET_LABELS, {
        styleFor: key => PRESETS[key]?.style || 'neural',
        colorFor: key => PRESETS[key]?.customColor || null,
        liveFxFor: key => PRESET_LIVE_FX[key],
    });
    renderFormatSwatches();
    const firstStyle = document.querySelector('#style-row [data-style="neural"]'); if (firstStyle) firstStyle.classList.add('active');
    const firstFormat = document.querySelector('#format-row [data-format="square"]'); if (firstFormat) firstFormat.classList.add('active');
}

// DOM Utilities
function safeRemoveClasses(el, prefixes) {
    if (!el) return;
    const toRemove = Array.from(el.classList).filter(c => prefixes.some(prefix => c.startsWith(prefix)));
    if (toRemove.length > 0) el.classList.remove(...toRemove);
}

/* ══════════════════════════════════════════════════════════
   3. BASE APP LOGIC
   ══════════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', function() {
    
    const bind = (id, event, handler) => { const el = document.getElementById(id); if (el) el.addEventListener(event, handler); };

    renderControlPreviews();
    initHeroParallax();

    bind('start-btn', 'click', () => {
        document.getElementById('hero-section')?.classList.add('hero-exit');
        setTimeout(() => { document.getElementById('app-interface')?.classList.remove('app-hidden', 'app-visible'); document.getElementById('app-interface')?.classList.add('app-visible'); }, 300);
        setTimeout(() => { const hs = document.getElementById('hero-section'); if(hs) hs.style.display = 'none'; document.getElementById('code-input')?.focus(); }, 650);
    });

    const challengeSelector = document.getElementById('challenge-selector');
    const codeInput = document.getElementById('code-input');
    const languageSelector = document.getElementById('language-selector');
    const fileNameLabel = document.getElementById('file-name-label');

    const LANG_EXT = { auto: 'py', python: 'py', javascript: 'js', c: 'c', cpp: 'cpp', html: 'html', css: 'css' };
    const LANG_FREE_MODE_HINT = {
        auto: '# Free Mode: Paste any supported language below.\n',
        python: '# Free Mode: Paste any Python code below.\n',
        javascript: '// Free Mode: Paste any JavaScript code below.\n',
        c: '/* Free Mode: Paste any C code below. */\n',
        cpp: '/* Free Mode: Paste any C++ code below. */\n',
        html: '<!-- Free Mode: Paste any HTML below. -->\n',
        css: '/* Free Mode: Paste any CSS below. */\n',
    };

    const CHALLENGES_DATA = window.CHALLENGES_DATA || {};

    /* Challenges are scoped per language now (CHALLENGES_DATA['python'],
       ['javascript'], etc.) rather than one flat list, so the dropdown's
       options get rebuilt every time the language changes instead of being
       rendered once server-side. */
    function populateChallenges(lang, opts = {}) {
        if (!challengeSelector) return;
        const effectiveLang = CHALLENGES_DATA[lang] ? lang : 'python';
        const list = CHALLENGES_DATA[effectiveLang] || [];
        const previousPrompts = Array.from(challengeSelector.options).map(o => o.value);
        const hadUntouchedPrompt = codeInput && previousPrompts.includes(codeInput.value);

        challengeSelector.innerHTML = '';
        list.forEach(entry => {
            const opt = document.createElement('option');
            opt.value = entry.prompt; opt.innerText = entry.title;
            challengeSelector.appendChild(opt);
        });

        if (opts.resetTextarea || (hadUntouchedPrompt && codeInput)) {
            codeInput.value = challengeSelector.options[0]?.value || (LANG_FREE_MODE_HINT[lang] || '');
        }
    }

    populateChallenges('python', { resetTextarea: true });

    if (challengeSelector && codeInput) {
        challengeSelector.addEventListener('change', e => { codeInput.value = e.target.value; codeInput.style.opacity = '0.2'; setTimeout(() => codeInput.style.opacity = '1', 150); codeInput.focus(); });
    }

    if (languageSelector) {
        languageSelector.addEventListener('change', e => {
            const lang = e.target.value;
            if (fileNameLabel) fileNameLabel.innerText = `SOURCE_PAYLOAD.${LANG_EXT[lang] || 'txt'}`;
            populateChallenges(lang === 'auto' ? 'python' : lang);
        });
    }

bind('reset-btn', 'click', () => {
        document.body.classList.remove('no-scroll');
        
        // 1. Reset Textarea & Dropdown
        const codeInput = document.getElementById('code-input');
        if (codeInput) {
            codeInput.value = '';
            codeInput.classList.remove('shrunk');
        }
        const selector = document.getElementById('challenge-selector');
        const langSel = document.getElementById('language-selector');
        if (langSel) langSel.value = 'auto';
        if (typeof populateChallenges === 'function') populateChallenges('python', { resetTextarea: false });
        if (selector) selector.selectedIndex = 0;
        const fnl = document.getElementById('file-name-label');
        if (fnl) fnl.innerText = 'SOURCE_PAYLOAD.py';

        // 2. Restore Action Bar
        document.querySelector('.action-bar')?.classList.remove('bar-hidden');
        const analyzeBtn = document.getElementById('analyze-btn');
        if (analyzeBtn) {
            analyzeBtn.innerText = "Run Diagnostic";
            analyzeBtn.disabled = false;
        }

        // 3. Hide Scanners and Results
        const resultsView = document.getElementById('results-view');
        if (resultsView) {
            resultsView.classList.remove('results-visible');
            resultsView.classList.add('results-hidden');
        }
        
        const scanTerminal = document.getElementById('scan-terminal');
        if (scanTerminal) {
            scanTerminal.classList.remove('scan-visible');
            scanTerminal.classList.add('scan-hidden');
        }

        document.getElementById('rare-alert')?.classList.remove('show', 'visible');
        document.querySelectorAll('.fade-in-section').forEach(el => el.classList.remove('visible'));

        // 4. Reset Progress Bars
        const pBar = document.getElementById('primary-bar');
        if (pBar) pBar.style.width = "0%";
        const sBar = document.getElementById('secondary-bar');
        if (sBar) sBar.style.width = "0%";

        // 5. Clear State
        currentProfile = null;

        // 6. Scroll Up & Focus
        window.scrollTo({ top: 0, behavior: 'smooth' });
        setTimeout(() => codeInput?.focus(), 100);
    });
    
    bind('copy-btn', 'click', () => {
        if (!currentProfile) return;
        const btn = document.getElementById('copy-btn');
        const text = `I ran my code through a personality analyzer:\n\n${currentProfile.primary_formatted}\n` + 
                     (currentProfile.secondary_formatted ? `+ ${currentProfile.secondary_formatted}\n` : "") +
                     (currentProfile.composite_signature ? `\n"${currentProfile.composite_signature.text}"\n` : "") +
                     `\n#CodePersonalityAnalyzer`;
        navigator.clipboard.writeText(text).then(() => { if(btn) { btn.innerText = "Copied!"; setTimeout(() => btn.innerText = "Copy Text", 3000); }});
    });

    /* Shared loading-UI choreography for both the paste-and-analyze flow
       and the file/zip upload flow, so they look and behave identically. */
    function showScanUI() {
        document.querySelector('.action-bar')?.classList.add('bar-hidden');
        document.getElementById('results-view')?.classList.add('results-hidden');
        document.querySelectorAll('.fade-in-section').forEach(el => el.classList.remove('visible'));
        setTimeout(() => {
            const term = document.getElementById('scan-terminal');
            if (term) { term.classList.remove('scan-hidden'); term.classList.add('scan-visible'); }
            const bar = document.getElementById('scan-progress-bar'); if (bar) bar.style.width = "100%";
            const lbl = document.getElementById('scan-label-text'); if (lbl) lbl.style.opacity = '1';
        }, 200);
    }
    function finishScanUI(data) {
        currentProfile = data;
        setTimeout(() => { document.getElementById('scan-terminal')?.classList.add('scan-hidden'); renderAppResults(data); }, 1200);
    }
    function failScanUI(message) { alert(message); location.reload(); }

    bind('analyze-btn', 'click', async () => {
        const rawCode = codeInput?.value.trim(); if (!rawCode) return;
        const btn = document.getElementById('analyze-btn');
        if(btn) { btn.innerText = "PROCESSING..."; btn.disabled = true; }
        if(codeInput) codeInput.classList.add('shrunk');
        showScanUI();

        try {
            const selectedLang = document.getElementById('language-selector')?.value || 'auto';
            const res = await fetch('/api/analyze', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ code: rawCode, language: selectedLang }) });
            const data = await res.json(); if (!res.ok) throw new Error(data.error);
            finishScanUI(data);
        } catch (error) { failScanUI("Diagnostic Failed: " + error.message); }
    });

    /* ── File / .zip upload ── */
    const uploadInput = document.getElementById('file-upload-input');
    const uploadBtn = document.getElementById('upload-btn');
    const dropOverlay = document.getElementById('drop-overlay');
    const inputWrapper = document.getElementById('input-wrapper');

    async function uploadAndAnalyze(file) {
        if (!file) return;
        if (uploadBtn) { uploadBtn.disabled = true; uploadBtn.innerText = `Analyzing ${file.name}...`; }
        if (codeInput) codeInput.classList.add('shrunk');
        showScanUI();

        try {
            const formData = new FormData();
            formData.append('file', file);
            const res = await fetch('/api/analyze-project', { method: 'POST', body: formData });
            const data = await res.json(); if (!res.ok) throw new Error(data.error);
            finishScanUI(data);
        } catch (error) {
            if (uploadBtn) { uploadBtn.disabled = false; uploadBtn.innerHTML = '<span class="upload-icon">⇪</span>Upload File / .zip'; }
            failScanUI("Upload Failed: " + error.message);
        }
    }

    if (uploadBtn && uploadInput) {
        uploadBtn.addEventListener('click', () => uploadInput.click());
        uploadInput.addEventListener('change', e => { const f = e.target.files?.[0]; if (f) uploadAndAnalyze(f); uploadInput.value = ''; });
    }

    if (inputWrapper && dropOverlay) {
        let dragDepth = 0;
        inputWrapper.addEventListener('dragenter', e => { e.preventDefault(); dragDepth++; dropOverlay.classList.add('drop-active'); });
        inputWrapper.addEventListener('dragover', e => e.preventDefault());
        inputWrapper.addEventListener('dragleave', e => { e.preventDefault(); dragDepth = Math.max(0, dragDepth - 1); if (dragDepth === 0) dropOverlay.classList.remove('drop-active'); });
        inputWrapper.addEventListener('drop', e => {
            e.preventDefault(); dragDepth = 0; dropOverlay.classList.remove('drop-active');
            const f = e.dataTransfer?.files?.[0]; if (f) uploadAndAnalyze(f);
        });
    }

    function renderAppResults(p) {
        document.body.classList.remove('no-scroll');
        const view = document.getElementById('results-view'); if(view) { view.classList.remove('results-hidden'); view.classList.add('results-visible'); }
        const primHex = ARCH_HEX[p.primary_key] || '#38bdf8';
        const langBadge = document.getElementById('res-lang-badge');
        if (langBadge) {
            let badgeText = p.detected_language_label ? `Detected: ${p.detected_language_label}` : '';
            const meta = p.project_meta;
            if (meta && meta.is_project) {
                badgeText += ` · ${meta.file_count} files, ${meta.total_lines.toLocaleString()} lines analyzed`;
                const skipped = Object.entries(meta.skipped_languages || {});
                if (skipped.length) badgeText += ` (also found: ${skipped.map(([l, c]) => `${c} ${l}`).join(', ')})`;
            }
            langBadge.innerText = badgeText;
        }

        const match = p.primary_formatted?.match(/\d+/);
        const primPct = match ? parseInt(match[0]) : 100;
        if (primPct > 85 && p.secondary_formatted) document.getElementById('rare-alert')?.classList.add('show');

        const pName = document.getElementById('primary-name'); if(pName) { pName.innerText = p.primary_formatted; pName.style.color = primHex; }
        const pBar = document.getElementById('primary-bar'); if(pBar) { pBar.style.background = primHex; pBar.style.boxShadow = `0 0 14px ${primHex}70`; }

        if (p.composite_signature) {
            const glow = document.getElementById('signature-glow'); if(glow) glow.style.background = `linear-gradient(135deg, ${primHex}55, ${primHex}15, rgba(167,139,250,0.2))`;
            const sName = document.getElementById('sig-name'); if(sName) { sName.innerText = p.composite_signature.name; sName.style.color = primHex; }
            const sText = document.getElementById('sig-text'); if(sText) sText.innerText = `"${p.composite_signature.text}"`;
        }

        const secCont = document.getElementById('secondary-container');
        if (p.secondary_formatted && secCont) {
            secCont.style.display = 'block';
            const sn = document.getElementById('secondary-name'); if(sn) sn.innerText = '+ ' + p.secondary_formatted;
            const sMatch = p.secondary_formatted?.match(/\d+/);
            const secPct = sMatch ? parseInt(sMatch[0]) : 20;
            const sBar = document.getElementById('secondary-bar');
            if(sBar) { sBar.style.background = "linear-gradient(90deg, var(--purple), #7c3aed)"; setTimeout(() => sBar.style.width = secPct + '%', 1250); }
        } else if (secCont) { secCont.style.display = 'none'; }

        const traitsList = document.getElementById('traits-list');
        if (traitsList) {
            const frag = document.createDocumentFragment();
            p.base_traits.forEach((t) => {
                const li = document.createElement('li'); li.innerText = t; li.style.opacity = '1'; frag.appendChild(li);
            });
            traitsList.innerHTML = ''; traitsList.appendChild(frag);
        }

        const verdict = document.getElementById('verdict-text'); if(verdict) verdict.innerText = p.summary;
        renderRadarChart(p.radar, primHex);
        document.querySelectorAll('.fade-in-section').forEach(el => el.classList.add('visible'));
        const aBtn = document.getElementById('analyze-btn'); if(aBtn) { aBtn.innerText = "Run Diagnostic"; aBtn.disabled = false; }
        setTimeout(() => view?.scrollIntoView({ behavior: 'smooth' }), 140);
    }

    /* ══════════════════════════════════════════════════════════
       CODE DNA RADAR CHART (pure inline SVG, no dependencies)
       ══════════════════════════════════════════════════════════ */
    function renderRadarChart(radar, hex) {
        const holder = document.getElementById('radar-chart');
        const legendEl = document.getElementById('radar-legend');
        if (!holder) return;
        if (!radar) { holder.innerHTML = ''; if (legendEl) legendEl.innerHTML = ''; return; }

        // Shadows the module-level default: HTML/CSS profiles carry their own
        // axis set (Semantics/Accessibility/... , Specificity/Modernity/...)
        // instead of the code-oriented Structure/Caution/... axes, so the
        // chart needs to read whatever six keys this particular profile sent.
        const RADAR_AXES = Object.keys(radar);

        const size = 280, cx = size / 2, cy = size / 2, maxR = size / 2 - 44;
        const axisCount = RADAR_AXES.length;
        const angleFor = i => (Math.PI * 2 * i) / axisCount - Math.PI / 2;
        const pointFor = (i, frac) => {
            const a = angleFor(i);
            return [cx + Math.cos(a) * maxR * frac, cy + Math.sin(a) * maxR * frac];
        };

        let svg = `<svg viewBox="0 0 ${size} ${size}" class="radar-svg" xmlns="http://www.w3.org/2000/svg">`;

        // Concentric rings
        [0.25, 0.5, 0.75, 1].forEach(frac => {
            const pts = RADAR_AXES.map((_, i) => pointFor(i, frac).join(',')).join(' ');
            svg += `<polygon points="${pts}" class="radar-ring" />`;
        });

        // Spokes
        RADAR_AXES.forEach((_, i) => {
            const [x, y] = pointFor(i, 1);
            svg += `<line x1="${cx}" y1="${cy}" x2="${x}" y2="${y}" class="radar-spoke" />`;
        });

        // Data polygon — built at its real target size, then scaled from 0
        // via CSS transform (attribute-based `points` transitions aren't
        // reliably animatable, transform always is).
        const dataPts = RADAR_AXES.map((axis, i) => pointFor(i, Math.max(0.04, (radar[axis] || 0) / 100)).join(',')).join(' ');
        svg += `<polygon points="${dataPts}" class="radar-data-fill" fill="${hex}33" stroke="${hex}" style="transform-origin:${cx}px ${cy}px;" />`;

        // Vertex dots
        RADAR_AXES.forEach((axis, i) => {
            const [x, y] = pointFor(i, Math.max(0.04, (radar[axis] || 0) / 100));
            svg += `<circle cx="${x}" cy="${y}" r="3.2" class="radar-dot" fill="${hex}" style="transform-origin:${x}px ${y}px; transition-delay:${0.55 + i * 0.05}s" />`;
        });

        // Axis labels
        RADAR_AXES.forEach((axis, i) => {
            const [x, y] = pointFor(i, 1.22);
            const anchor = Math.abs(Math.cos(angleFor(i))) < 0.2 ? 'middle' : (Math.cos(angleFor(i)) > 0 ? 'start' : 'end');
            svg += `<text x="${x}" y="${y}" class="radar-label" text-anchor="${anchor}" dominant-baseline="middle">${axis}</text>`;
        });

        svg += `</svg>`;
        holder.innerHTML = svg;

        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                holder.querySelector('.radar-data-fill')?.classList.add('radar-in');
                holder.querySelectorAll('.radar-dot').forEach(d => d.classList.add('radar-in'));
            });
        });

        if (legendEl) {
            legendEl.innerHTML = '';
            RADAR_AXES.forEach(axis => {
                const li = document.createElement('li');
                li.innerHTML = `<span class="radar-legend-name">${axis}</span><span class="radar-legend-track"><span class="radar-legend-fill" style="width:0%; background:${hex}"></span></span><span class="radar-legend-val">${radar[axis] || 0}</span>`;
                legendEl.appendChild(li);
                requestAnimationFrame(() => { const fill = li.querySelector('.radar-legend-fill'); if (fill) fill.style.width = `${radar[axis] || 0}%`; });
            });
        }
    }

    /* ── Subtle hero mouse-parallax (kept lightweight, respects reduced motion) ── */
    function initHeroParallax() {
        if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
        const title = document.getElementById('hero-title'); if (!title) return;
        let tx = 0, ty = 0, cx = 0, cy = 0;
        document.addEventListener('mousemove', e => {
            const nx = (e.clientX / window.innerWidth - 0.5) * 2;
            const ny = (e.clientY / window.innerHeight - 0.5) * 2;
            tx = nx * 8; ty = ny * 6;
        });
        function loop() {
            requestAnimationFrame(loop); if (isSystemPaused) return;
            cx += (tx - cx) * 0.06; cy += (ty - cy) * 0.06;
            title.style.transform = `translate(${cx}px, ${cy}px)`;
        }
        loop();
    }

    /* ══════════════════════════════════════════════════════════
       4. VISUAL IDENTITY ENGINE (V8 STATE ARCHITECTURE)
       ══════════════════════════════════════════════════════════ */
    
    let studioState = { 
        format: 'square', style: 'neural', layout: 'balanced',
        animTxt: 'none', animBg: 'none', animCard: 'none', 
        intensity: 50, toggleTraits: true, toggleQuote: true, customColor: null 
    };

    let stateHistory = [];
    let cachedDerived = null;
    let renderTimeout;
    let activeBgPlugin = null;
    
    const RENDER_FLAGS = { contentDirty: true, formatDirty: true, themeDirty: true, fxDirty: true }; 

    function setState(newState, saveHistory = true) {
        if (saveHistory) {
            stateHistory.push(JSON.parse(JSON.stringify(studioState))); 
            if (stateHistory.length > 50) stateHistory.shift(); 
        }
        
        if (newState.toggleTraits !== undefined || newState.toggleQuote !== undefined) RENDER_FLAGS.contentDirty = true;
        if (newState.format !== undefined || newState.layout !== undefined) RENDER_FLAGS.formatDirty = true;
        if (newState.style !== undefined || newState.customColor !== undefined || newState.intensity !== undefined) RENDER_FLAGS.themeDirty = true;
        if (newState.animTxt !== undefined || newState.animBg !== undefined || newState.animCard !== undefined) RENDER_FLAGS.fxDirty = true;

        studioState = { ...studioState, ...newState };
        cachedDerived = getDerivedState(); 
        
        updateUIControls();
        clearTimeout(renderTimeout);
        renderTimeout = setTimeout(renderPreview, 16); 
    }

    function getDerivedState() {
        return {
            baseHex: studioState.customColor || ARCH_HEX[currentProfile?.primary_key] || '#38bdf8',
            baseSig: studioState.customColor || SIG_HEX[currentProfile?.primary_key] || '#f472b6',
            intensity: studioState.intensity / 100,
            bgColor: STYLE_CONFIG[studioState.style]?.bg || '#020617'
        };
    }

    function getAutoStyle(profile) {
        if (!profile) return 'neural';
        const p = profile.primary_key;
        if (p === 'Chaos Coder') return 'chaos'; if (p === 'Pythonic Wizard') return 'arcane';
        if (p === 'Architect' || p === 'Overengineer') return 'grid'; if (p === 'Minimalist') return 'glass';
        if (p === 'Speedster') return 'burst'; if (p === 'Storyteller') return 'aurora';
        if (p === 'Tinkerer') return 'terminal'; if (p === 'Control Freak') return 'grid'; if (p === 'Perfectionist') return 'glass';
        if (p === 'Monolith Coder') return 'terminal'; if (p === 'Console Cowboy') return 'terminal';
        if (p === 'Bunker Builder') return 'grid'; if (p === 'Kitchen Sink Engineer') return 'burst';
        if (p === 'The Improviser') return 'chaos'; return 'neural';
    }

    /* ── Modal Open / Close ── */
    bind('share-open-btn', 'click', () => {
        if (!currentProfile) return;
        stateHistory = [];
        Object.keys(RENDER_FLAGS).forEach(k => RENDER_FLAGS[k] = true);
        
        const card = document.getElementById('share-card-container');
        if(card) card.classList.add('loading'); 

        setState({ 
            style: getAutoStyle(currentProfile), customColor: null,
            animTxt: 'cascade', animBg: 'aurora', animCard: 'none'
        }, false);
        
        const autoLabel = document.getElementById('auto-match-label'); if (autoLabel) autoLabel.innerText = `Auto-calibrated to ${currentProfile.primary_key}.`;
        
        document.body.classList.add('modal-open'); document.getElementById('share-modal')?.classList.add('modal-open');
        window.addEventListener('resize', handleResizeScale); 
        
        setTimeout(() => { if(card) card.classList.remove('loading'); handleResizeScale(); }, 600);
    });

    bind('modal-close-btn', 'click', closeShareModal);
    document.getElementById('share-modal')?.addEventListener('click', e => { if (e.target.id === 'share-modal') closeShareModal(); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && document.body.classList.contains('modal-open')) closeShareModal(); });

    function closeShareModal() { 
        stopAnimations(); 
        const card = document.getElementById('share-card-container');
        if(card) { card.className = 'share-card'; card.removeAttribute('style'); }
        document.getElementById('share-modal')?.classList.remove('modal-open'); document.body.classList.remove('modal-open');
        window.removeEventListener('resize', handleResizeScale);
    }

    /* ── Action Buttons ── */
    bind('undo-btn', 'click', () => {
        if (stateHistory.length > 0) {
            Object.keys(RENDER_FLAGS).forEach(k => RENDER_FLAGS[k] = true);
            studioState = stateHistory.pop();
            cachedDerived = getDerivedState();
            updateUIControls();
            clearTimeout(renderTimeout); renderTimeout = setTimeout(renderPreview, 16);
        }
    });

    bind('random-btn', 'click', () => {
        const styles = ['neural', 'chaos', 'terminal', 'aurora', 'grid', 'burst', 'glass', 'arcane'];
        const animTxts = ['none', 'typewriter', 'glitch', 'cascade', 'shimmer', 'scramble'];
        const animBgs = ['none', 'rain', 'scanline', 'particles', 'pulse', 'noise', 'aurora', 'starfield', 'glowsweep'];
        const animCards = ['none', 'glow', 'tilt', 'float', 'breathe', 'shake'];
        setState({
            style: styles[Math.floor(Math.random()*styles.length)],
            animTxt: animTxts[Math.floor(Math.random()*animTxts.length)],
            animBg: animBgs[Math.floor(Math.random()*animBgs.length)],
            animCard: animCards[Math.floor(Math.random()*animCards.length)],
            customColor: null
        });
    });

    /* ── Data-Driven Bindings ── */
    const bindRow = (id, key) => {
        document.getElementById(id)?.addEventListener('click', e => {
            const btn = e.target.closest('.ctrl-btn'); if(!btn) return;
            setState({ [key]: btn.getAttribute(`data-${key.replace(/[A-Z]/g, l => `-${l.toLowerCase()}`)}`) });
        });
    };
    bindRow('format-row', 'format'); bindRow('style-row', 'style'); bindRow('layout-row', 'layout');
    bindRow('anim-txt-row', 'animTxt'); bindRow('anim-bg-row', 'animBg'); bindRow('anim-card-row', 'animCard');

    document.getElementById('preset-row')?.addEventListener('click', e => {
        const btn = e.target.closest('.ctrl-btn'); if(!btn) return;
        const preset = PRESETS[btn.getAttribute('data-preset')];
        if (preset) setState(preset);
    });

    document.getElementById('intensity-slider')?.addEventListener('input', e => setState({ intensity: e.target.value }));
    document.getElementById('custom-color-picker')?.addEventListener('input', e => setState({ customColor: e.target.value }));
    bind('reset-color-btn', 'click', () => setState({ customColor: null }));

    document.getElementById('toggle-row')?.addEventListener('click', e => {
        const btn = e.target.closest('.ctrl-btn'); if(!btn) return;
        const t = btn.getAttribute('data-toggle');
        if(t === 'traits') setState({ toggleTraits: !studioState.toggleTraits });
        if(t === 'quote') setState({ toggleQuote: !studioState.toggleQuote });
    });

    function updateUIControls() {
        document.querySelectorAll('.ctrl-btn').forEach(b => b.classList.remove('active'));
        const qs = (sel) => { const el = document.querySelector(sel); if(el) el.classList.add('active'); }
        qs(`[data-format="${studioState.format}"]`); qs(`[data-style="${studioState.style}"]`); qs(`[data-layout="${studioState.layout}"]`);
        qs(`[data-anim-txt="${studioState.animTxt}"]`); qs(`[data-anim-bg="${studioState.animBg}"]`); qs(`[data-anim-card="${studioState.animCard}"]`);
        if(studioState.toggleTraits) qs('[data-toggle="traits"]'); if(studioState.toggleQuote) qs('[data-toggle="quote"]');
    }

    /* ── Render Modules Pipeline ── */
    function renderPreview() {
        const card = document.getElementById('share-card-container'); if (!card) return;
        if (!cachedDerived) cachedDerived = getDerivedState();
        
        if (RENDER_FLAGS.formatDirty) { applyFormat(card); RENDER_FLAGS.formatDirty = false; }
        if (RENDER_FLAGS.themeDirty) { applyTheme(card, cachedDerived); RENDER_FLAGS.themeDirty = false; }
        if (RENDER_FLAGS.contentDirty) { applyContent(); RENDER_FLAGS.contentDirty = false; }
        if (RENDER_FLAGS.fxDirty) { applyAnimations(card); RENDER_FLAGS.fxDirty = false; }
    }

    function handleResizeScale() {
        if(!document.getElementById('share-modal')?.classList.contains('modal-open')) return;
        const frame = document.getElementById('preview-frame'); const card = document.getElementById('share-card-container');
        if (!frame || !card) return;
        const rect = frame.getBoundingClientRect();
        
        // Dynamic scaling purely via CSS variables allows Tilt transforms to compose gracefully
        const scale = Math.min((rect.width - 40) / DIMS[studioState.format][0], (rect.height - 40) / DIMS[studioState.format][1], 1);
        card.style.setProperty('--card-scale', scale);
    }

    function applyFormat(card) {
        safeRemoveClasses(card, ['format-', 'layout-']);
        card.classList.add(`format-${studioState.format}`, `layout-${studioState.layout}`);
        handleResizeScale();
    }

    function applyTheme(card, dState) {
        safeRemoveClasses(card, ['style-']);
        card.classList.add(`style-${studioState.style}`);
        card.style.setProperty('--sc-intensity', dState.intensity);

        const config = STYLE_CONFIG[studioState.style];
        if (config && config.usesThemeVars) {
            card.style.setProperty('--theme-hex', dState.baseHex); 
            card.style.setProperty('--theme-sig', dState.baseSig);
        } else {
            card.style.removeProperty('--theme-hex'); card.style.removeProperty('--theme-sig');
        }
    }

    function applyContent() {
        if (!currentProfile) return;
        document.getElementById('sc-signature-block')?.classList.toggle('hide-element', !studioState.toggleQuote);
        document.getElementById('sc-traits')?.classList.toggle('hide-element', !studioState.toggleTraits);
        document.querySelector('.toggle-divider')?.classList.toggle('hide-element', !studioState.toggleTraits);

        const pEl = document.getElementById('sc-primary'); if(pEl) pEl.innerText = currentProfile.primary_formatted;
        const sEl = document.getElementById('sc-secondary'); if(sEl) sEl.innerText = currentProfile.secondary_formatted ? `+ ${currentProfile.secondary_formatted}` : '';
        
        if(currentProfile.composite_signature) {
            const sn = document.getElementById('sc-sig-name'); if(sn) sn.innerText = currentProfile.composite_signature.name;
            const q = document.getElementById('sc-sig-quote');
            if (q) { 
                q.innerText = `"${currentProfile.composite_signature.text}"`; 
                q.setAttribute('data-full-text', `"${currentProfile.composite_signature.text}"`); 
            }
        }
        
        const traitsBox = document.getElementById('sc-traits');
        if (traitsBox) {
            const frag = document.createDocumentFragment();
            currentProfile.base_traits.slice(0,4).forEach(t => { 
                const d = document.createElement('div'); d.className = 'sc-trait-item cascade-el';
                d.innerHTML = `<span class="sc-trait-bullet">▸</span>`;
                d.appendChild(document.createTextNode(t)); // Prevent HTML injection
                frag.appendChild(d);
            });
            traitsBox.innerHTML = ''; traitsBox.appendChild(frag);
        }
    }

    /* ── Plugin Architecture & Animations ── */
    let twTimeout = null;
    let twActive = false;
    let scrambleTimeout = null;
    let scrambleActive = false;

    const EFFECTS_PLUGINS = {
        rain: {
            init: () => spawnEffects('rain', 40, '{}[];=<>#$'),
            destroy: () => { const el = document.getElementById('fx-rain'); if(el) el.innerHTML = ''; }
        },
        particles: {
            init: () => spawnEffects('particles', 30, '●'),
            destroy: () => { const el = document.getElementById('fx-particles'); if(el) el.innerHTML = ''; }
        },
        starfield: {
            init: () => spawnEffects('stars', 45, ''),
            destroy: () => { const el = document.getElementById('fx-stars'); if(el) el.innerHTML = ''; }
        },
        scanline: { init: (card) => card.classList.add('anim-bg-scanline'), destroy: (card) => card.classList.remove('anim-bg-scanline') },
        pulse: { init: (card) => card.classList.add('anim-bg-pulse'), destroy: (card) => card.classList.remove('anim-bg-pulse') },
        noise: { init: (card) => card.classList.add('anim-bg-noise'), destroy: (card) => card.classList.remove('anim-bg-noise') },
        aurora: { init: (card) => card.classList.add('anim-bg-aurora'), destroy: (card) => card.classList.remove('anim-bg-aurora') },
        glowsweep: { init: (card) => card.classList.add('anim-bg-glowsweep'), destroy: (card) => card.classList.remove('anim-bg-glowsweep') },
        none: { init: () => {}, destroy: () => {} }
    };

    function applyAnimations(card) {
        stopAnimations();
        safeRemoveClasses(card, ['anim-txt-', 'anim-bg-', 'anim-card-']);
        
        card.classList.add(`anim-txt-${studioState.animTxt}`);
        if(studioState.animTxt === 'cascade') void card.offsetWidth; 
        
        twActive = (studioState.animTxt === 'typewriter');
        if (twActive) runTypewriter();

        scrambleActive = (studioState.animTxt === 'scramble');
        if (scrambleActive) runScramble();
        
        if (activeBgPlugin) EFFECTS_PLUGINS[activeBgPlugin]?.destroy(card);
        activeBgPlugin = studioState.animBg;
        EFFECTS_PLUGINS[activeBgPlugin]?.init(card);

        card.classList.add(`anim-card-${studioState.animCard}`);
        if(studioState.animCard === 'tilt') setupTilt(card);
    }

    function stopAnimations() {
        twActive = false; clearTimeout(twTimeout);
        scrambleActive = false; clearTimeout(scrambleTimeout);
        const quoteEl = document.getElementById('sc-sig-quote');
        if (quoteEl && quoteEl.getAttribute('data-full-text')) {
            quoteEl.innerText = quoteEl.getAttribute('data-full-text');
            quoteEl.style.opacity = '1';
            quoteEl.style.minHeight = 'auto';
        }
        const pEl = document.getElementById('sc-primary');
        if (pEl) { pEl.classList.remove('scrambling'); if (pEl.getAttribute('data-full-text')) pEl.innerText = pEl.getAttribute('data-full-text'); }
        document.getElementById('preview-frame').onmousemove = null;
        document.getElementById('share-card-container')?.style.setProperty('--tilt-x', '0deg');
        document.getElementById('share-card-container')?.style.setProperty('--tilt-y', '0deg');
    }

    /* ── Scramble Reveal: decode-style text scramble on the primary line ── */
    const SCRAMBLE_CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#%&$@!?';
    function runScramble() {
        if (!scrambleActive) return;
        const pEl = document.getElementById('sc-primary'); if (!pEl) return;
        const finalText = pEl.getAttribute('data-full-text') || pEl.innerText;
        pEl.setAttribute('data-full-text', finalText);
        pEl.classList.add('scrambling');

        const cycle = () => {
            if (!scrambleActive) return;
            let revealed = 0;
            const step = () => {
                if (!scrambleActive) return;
                let out = '';
                for (let i = 0; i < finalText.length; i++) {
                    const ch = finalText[i];
                    if (ch === ' ' || i < revealed) { out += ch; }
                    else { out += SCRAMBLE_CHARS[Math.floor(Math.random() * SCRAMBLE_CHARS.length)]; }
                }
                pEl.innerText = out;
                revealed += 1;
                if (revealed <= finalText.length) {
                    scrambleTimeout = setTimeout(step, 28);
                } else {
                    pEl.innerText = finalText;
                    scrambleTimeout = setTimeout(cycle, 3400); // pause, then re-scramble (loops like typewriter)
                }
            };
            step();
        };
        cycle();
    }

    /* ── The True Natural Typewriter ── */
    function runTypewriter() {
        if (!twActive) return;
        const quoteEl = document.getElementById('sc-sig-quote'); if (!quoteEl) return;
        const text = quoteEl.getAttribute('data-full-text'); if (!text) return;
        
        // Lock layout height natively
        quoteEl.textContent = text;
        quoteEl.style.minHeight = 'auto'; 
        quoteEl.style.minHeight = `${quoteEl.scrollHeight}px`;
        
        quoteEl.style.opacity = '1';
        quoteEl.textContent = ''; 
        
        // Native TextNode injection prevents O(N^2) memory spikes
        const textNode = document.createTextNode('');
        quoteEl.appendChild(textNode);
        
        let i = 0;
        clearTimeout(twTimeout);

        function typeChar() {
            if (!twActive) return;
            if (i < text.length) {
                textNode.appendData(text[i]); 
                i++;
                const delay = ['.',',','!','?'].includes(text[i-1]) ? 200 : (Math.random() * 30 + 30);
                twTimeout = setTimeout(typeChar, delay);
            } else {
                twTimeout = setTimeout(() => {
                    if (!twActive) return;
                    quoteEl.style.opacity = '0';
                    quoteEl.style.transition = 'opacity 0.4s ease';
                    twTimeout = setTimeout(() => {
                        if (!twActive) return;
                        quoteEl.style.transition = 'none';
                        quoteEl.textContent = ''; 
                        quoteEl.appendChild(textNode);
                        textNode.data = '';
                        i = 0;
                        typeChar(); // Loop natively without recursive stack overflow
                    }, 500);
                }, 3000);
            }
        }
        typeChar();
    }

    function spawnEffects(type, count, chars) {
        const container = document.getElementById('fx-' + type); if (!container) return;
        container.innerHTML = ''; 
        const frag = document.createDocumentFragment();
        for(let i=0; i<count; i++) {
            let el = document.createElement('div'); el.className = type === 'rain' ? 'rain-char' : (type === 'stars' ? 'star-particle' : 'sc-particle');
            if(type === 'rain') { el.innerText = chars[Math.floor(Math.random()*chars.length)]; el.style.left = `${Math.random()*100}%`; el.style.animationDuration = `${2+Math.random()*2}s`; }
            if(type === 'particles') { el.style.left = `${Math.random()*100}%`; el.style.top = `${Math.random()*100}%`; el.style.width = el.style.height = `${Math.random()*4+2}px`; el.style.animationDuration = `${3+Math.random()*3}s`; }
            if(type === 'stars') { el.style.left = `${Math.random()*100}%`; el.style.top = `${Math.random()*100}%`; el.style.width = el.style.height = `${Math.random()*2.2+0.8}px`; el.style.animationDuration = `${1.5+Math.random()*2.5}s`; }
            el.style.animationDelay = `${Math.random()*2}s`; frag.appendChild(el);
        }
        container.appendChild(frag);
    }

    function setupTilt(card) {
        const frame = document.getElementById('preview-frame'); if (!frame) return;
        frame.onmousemove = e => {
            if (isSystemPaused || card.classList.contains('capturing')) return;
            const rect = frame.getBoundingClientRect();
            const x = e.clientX - rect.left - rect.width/2; const y = e.clientY - rect.top - rect.height/2;
            card.style.setProperty('--tilt-x', `${-y/30}deg`);
            card.style.setProperty('--tilt-y', `${x/30}deg`);
        };
        frame.onmouseleave = () => {
            card.style.setProperty('--tilt-x', `0deg`);
            card.style.setProperty('--tilt-y', `0deg`);
        };
    }

    /* ══════════════════════════════════════════════════════════
       5. OFFSCREEN EXPORT PIPELINE
       ══════════════════════════════════════════════════════════ */
    
    function getCaptureQuality() { return parseInt(document.getElementById('export-quality')?.value || "2"); }

    const ExportEngine = {
        setupOffscreenNode: () => {
            const liveCard = document.getElementById('share-card-container');
            const clone = liveCard.cloneNode(true);
            
            safeRemoveClasses(clone, ['anim-txt-cascade', 'anim-txt-typewriter', 'anim-txt-shimmer', 'anim-card-tilt']);
            clone.classList.add('capturing'); 
            
            const q = clone.querySelector('#sc-sig-quote');
            if (q && q.getAttribute('data-full-text')) { q.textContent = q.getAttribute('data-full-text').replace(/^"|"$/g, ''); q.style.opacity = '1'; }

            const container = document.getElementById('export-container');
            if(container) { container.innerHTML = ''; container.appendChild(clone); }
            return clone;
        },
        teardown: () => { const c = document.getElementById('export-container'); if(c) c.innerHTML = ''; },
        renderFrame: async (targetNode, scale, w, h) => {
            if (!cachedDerived) cachedDerived = getDerivedState();
            return await html2canvas(targetNode, { scale: scale, backgroundColor: cachedDerived.bgColor, width: w, height: h, useCORS: true });
        }
    };

    /* ── High-Res PNG Capture ── */
    bind('dl-image-btn', 'click', async function() {
        if (!currentProfile) return;
        const btn = this; btn.disabled = true; btn.innerText = 'Rendering PNG...';
        
        const clone = ExportEngine.setupOffscreenNode();
        const [w, h] = DIMS[studioState.format];

        await new Promise(r => requestAnimationFrame(r)); // Ensure DOM is painted

        try {
            const canvas = await ExportEngine.renderFrame(clone, getCaptureQuality(), w, h);
            let a = document.createElement('a'); a.download = `neural-code-${studioState.style}.png`; a.href = canvas.toDataURL('image/png'); a.click();
        } catch(e) { console.error(e); }
        finally { ExportEngine.teardown(); btn.disabled = false; btn.innerText = 'Export PNG'; }
    });

    /* ── GIF Encoder ──
       Previously this cloned the card into an offscreen node and marked
       it `.capturing`, which globally disables CSS animation/transform —
       meaning every one of the 8 "frames" captured was pixel-identical.
       The GIF was structurally incapable of showing motion. Fixed by
       capturing from the LIVE, actually-animating card instead (matching
       how WebM export already works), and by explicitly restarting any
       one-shot reveal (Cascade/Typewriter/Scramble) right as capture
       begins so the GIF's window lines up with the reveal in progress
       instead of grabbing 8 copies of its already-settled end state. */
    bind('dl-gif-btn', 'click', async function() {
        if (!currentProfile) return;
        if (typeof gifshot === 'undefined') return alert("GIF library missing.");
        const btn = this; btn.disabled = true; btn.innerText = 'Encoding GIF...';

        const liveCard = document.getElementById('share-card-container');
        liveCard.style.setProperty('--tilt-x', '0deg'); liveCard.style.setProperty('--tilt-y', '0deg');
        if (!cachedDerived) cachedDerived = getDerivedState();

        const ONE_SHOT_TEXT_FX = ['cascade', 'typewriter', 'scramble'];
        if (ONE_SHOT_TEXT_FX.includes(studioState.animTxt)) {
            applyAnimations(liveCard); // restart the reveal so capture catches it mid-motion
            await new Promise(r => setTimeout(r, 80));
        }

        const [w, h] = DIMS[studioState.format];
        const targetW = w > 520 ? 520 : w;
        const targetH = (h / w) * targetW;
        const scale = targetW / w;

        const FRAME_COUNT = 18;
        const FRAME_INTERVAL_MS = 140; // capture cadence == playback cadence, so motion speed is preserved
        let frameURLs = [];

        try {
            for (let i = 0; i < FRAME_COUNT; i++) {
                btn.innerText = `Encoding GIF ${i + 1}/${FRAME_COUNT}...`;
                const c = await html2canvas(liveCard, { scale, backgroundColor: cachedDerived.bgColor, width: w, height: h, useCORS: true });
                const blob = await new Promise(res => c.toBlob(res, 'image/png'));
                frameURLs.push(URL.createObjectURL(blob));
                await new Promise(r => setTimeout(r, FRAME_INTERVAL_MS));
            }

            btn.innerText = 'Assembling GIF...';
            gifshot.createGIF({ images: frameURLs, gifWidth: targetW, gifHeight: targetH, interval: FRAME_INTERVAL_MS / 1000, numWorkers: 4 }, obj => {
                if (!obj.error) { let a = document.createElement('a'); a.download = `neural-code-${studioState.style}.gif`; a.href = obj.image; a.click(); }
                else { console.error(obj.error); alert('GIF encoding failed — try a shorter format or lower quality.'); }
                frameURLs.forEach(url => URL.revokeObjectURL(url));
                btn.disabled = false; btn.innerText = 'Export GIF';
            });
        } catch(e) {
            console.error(e);
            frameURLs.forEach(url => URL.revokeObjectURL(url));
            btn.disabled = false; btn.innerText = 'Export GIF';
        }
    });

    /* ── WebM Video Recorder ── */
    bind('dl-anim-btn', 'click', async function() {
        if (!currentProfile) return;
        const btn = this; btn.disabled = true; btn.innerText = 'Recording Video...';
        
        const liveCard = document.getElementById('share-card-container');
        liveCard.style.setProperty('--tilt-x', '0deg'); liveCard.style.setProperty('--tilt-y', '0deg');
        
        const [w, h] = DIMS[studioState.format];
        const vCanvas = document.createElement('canvas'); vCanvas.width = w; vCanvas.height = h;
        const ctx = vCanvas.getContext('2d');
        const stream = vCanvas.captureStream(20);
        const recorder = new MediaRecorder(stream, { mimeType: 'video/webm' });
        const chunks = [];

        recorder.ondataavailable = e => { if(e.data.length > 0) chunks.push(e.data); };
        recorder.onstop = () => {
            let a = document.createElement('a'); a.download = `neural-code-anim.webm`; a.href = URL.createObjectURL(new Blob(chunks, { type: 'video/webm' })); a.click();
            btn.disabled = false; btn.innerText = 'Export WEBM';
        };

        recorder.start();
        let fCount = 0;
        async function captureRecordFrame() {
            if (fCount >= 60) return recorder.stop(); 
            const c = await html2canvas(liveCard, { scale: getCaptureQuality(), backgroundColor: cachedDerived.bgColor, width: w, height: h, useCORS: true });
            ctx.drawImage(c, 0, 0, w, h); fCount++; requestAnimationFrame(captureRecordFrame); 
        }
        captureRecordFrame();
    });

});