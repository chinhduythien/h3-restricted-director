/* H3 限制级 Brief 选择器 — 前端：读 /api/meta，改状态就 POST /api/compose。没有框架，没有外链。 */
(() => {
  'use strict';

  const $ = (s, root = document) => root.querySelector(s);
  const form = $('#briefForm');
  const state = { meta: null, values: null, result: null, seq: 0 };
  const STORE = 'h3-brief-selector.values.v1';

  const TEXT_KEYS = ['title', 'content', 'reference', 'assets', 'must', 'avoid', 'note', 'musicNote'];
  const STEP_META = {
    '01': ['01', '强度 × 玩法', '先定级：L1 暗示着装 → L7 多人复合。主玩法只选一个，叠层至多一个。'],
    '02': ['02', '场景 × 人物', '场景、主题、人格、服装：画面里是谁、在哪。'],
    '03': ['03', '镜头 × 身体', '视觉档位、景别、角度、光影、姿势、表情、风格。'],
    '04': ['04', '细节 × 素材', '裸露液体、妆容、发型、瑕疵、纹身、道具；输入模式与素材参考。'],
    '05': ['05', '规格 × 交付', '时长、镜头数、画幅、配乐；交什么格式、叫什么名字。']
  };

  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  function defaultValue(g) {
    if (g.kind === 'range') return Number(g.default);
    return String(g.default);
  }

  function emptyValues(meta) {
    const v = {};
    meta.groups.forEach((g) => { v[g.key] = defaultValue(g); });
    TEXT_KEYS.forEach((k) => { v[k] = ''; });
    v.referenceFocus = [];
    return v;
  }

  function optLabel(g, value) {
    if (g.kind === 'range') return String(value);
    const o = (g.options || []).find((x) => String(x.value) === String(value));
    return o ? o.label : String(value);
  }

  /* ------------------------------------------------------------------ */
  /* 渲染：把 schema 变成一张张选择卡                                    */
  /* ------------------------------------------------------------------ */
  function groupHead(g) {
    return `<div class="group-head"><h3>${esc(g.title)}</h3><p>${esc(g.hint || '')}</p></div>`;
  }

  function renderCards(g, rich) {
    const opts = g.options.map((o) => {
      const badge = o.badge ? `<em>${esc(o.badge)}</em>` : '';
      const sub = rich && o.sub ? `<span class="tier-sub">${esc(o.sub)}</span>` : '';
      const d = o.desc ? `<span class="choice-desc">${esc(o.desc)}</span>` : '';
      return `<label class="choice${rich ? ' tiercard' : ''}">
        <input class="sr-radio" type="radio" name="${esc(g.key)}" value="${esc(o.value)}">
        <span class="choice-body">
          <span class="choice-top"><strong>${esc(o.label)}</strong>${badge}</span>
          ${sub}${d}
        </span>
      </label>`;
    }).join('');
    return `<div class="choice-grid ${rich ? 'tier-grid' : ''}" role="radiogroup" aria-label="${esc(g.title)}">${opts}</div>`;
  }

  function renderChips(g) {
    const opts = g.options.map((o) => (
      `<label class="chip"><input class="sr-radio" type="radio" name="${esc(g.key)}" value="${esc(o.value)}"><span>${esc(o.label)}</span></label>`
    )).join('');
    return `<div class="chips" role="radiogroup" aria-label="${esc(g.title)}">${opts}</div>`;
  }

  function renderSelect(g) {
    const opts = g.options.map((o) => (
      `<option value="${esc(o.value)}" title="${esc(o.desc || '')}">${esc(o.label)}</option>`
    )).join('');
    return `<div class="select-row"><select class="select-input" name="${esc(g.key)}" aria-label="${esc(g.title)}">${opts}</select></div>`;
  }

  function renderRange(g) {
    return `<div class="range-row">
        <input type="range" name="${esc(g.key)}" min="${g.min}" max="${g.max}" step="${g.increment || 1}" value="${g.default}" aria-label="${esc(g.title)}">
        <output class="range-val" id="out-${esc(g.key)}" for="${esc(g.key)}"></output>
      </div>
      <div class="range-scale"><span>${g.min}${g.kind === 'range' ? ' ' + esc(g.unit || '') : ''}</span><span>${g.max}${esc(g.unit || '')}</span></div>`;
  }

  function renderGroup(g) {
    let body;
    if (g.kind === 'cards') body = renderCards(g, false);
    else if (g.kind === 'tiercards') body = renderCards(g, true);
    else if (g.kind === 'range') body = renderRange(g);
    else if (g.kind === 'select') body = renderSelect(g);
    else body = renderChips(g);
    return `<div class="group" data-group="${esc(g.key)}">${groupHead(g)}${body}</div>`;
  }

  function extras04() {
    const focus = state.meta.focusOptions || [];
    const focusChips = focus.map((x) => (`<label class="chip chip-focus"><input type="checkbox" name="referenceFocus" value="${esc(x)}"><span>${esc(x)}</span></label>`)).join('');
    return `
    <div class="group" data-group="reference">
      <div class="group-head"><h3>参考方向 <small>可不填</small></h3><p>片名 + 场景 + 时间码，或者链接、截图、短片。留空 = 你来定。</p></div>
      <input type="text" name="reference" class="text-input" maxlength="2000"
        placeholder="例：《xxx》第2集 00:12–00:25，学它的低机位和接触节奏">
      <div class="sub-label">想学什么 <small>可多选</small></div>
      <div class="chips">${focusChips}</div>
    </div>

    <div class="group" data-group="assets">
      <div class="group-head"><h3>素材 / 映射 <small>按输入模式</small></h3><p id="assetsHint">T2VA：不用素材，纯文字。</p></div>
      <textarea name="assets" rows="3" maxlength="4000"
        placeholder="例：图1 = 首帧；图2 = 尾帧。&#10;或：上方面部特写 = 唯一脸源，下方三视图 = 身体 / 衣装。"></textarea>
    </div>

    <div class="group" data-group="boundaries">
      <div class="group-head"><h3>边界 <small>可不填</small></h3><p>写死必须出现的东西，以及不能动的东西。</p></div>
      <div class="sub-label">必须保留 <small>动作 · 台词 · 数值 · 朝向 · 图号</small></div>
      <textarea name="must" rows="2" maxlength="4000" placeholder="例：第 2 镜一定要有她甩手；台词原文一字不改；3 米距离不变。"></textarea>
      <div class="sub-label">不要做</div>
      <textarea name="avoid" rows="2" maxlength="4000" placeholder="例：不要加旁白；不要把镜头切到门外；不要改她的右手。"></textarea>
      <div class="sub-label">补充 <small>可写气质 / 节奏 / 其它要求</small></div>
      <textarea name="note" rows="2" maxlength="4000" placeholder="例：整体克制一点，节奏慢半拍。"></textarea>
    </div>`;
  }

  function extras05() {
    return `
    <div class="group" data-group="title">
      <div class="group-head"><h3>片名 <small>可选 · 只用于文件名</small></h3><p>留空就用默认的「片名」。</p></div>
      <input type="text" name="title" class="text-input" maxlength="40" placeholder="例：雨夜天台">
    </div>`;
  }

  function renderAll() {
    let html = '';
    for (const step of ['01', '02', '03', '04', '05']) {
      const [num, title, sub] = STEP_META[step];
      html += `<section class="panel" id="step-${step}" aria-labelledby="h-${step}">
        <div class="panel-head"><span class="sec-no">${num}</span><div class="panel-title-wrap"><h2 id="h-${step}">${title}</h2><p>${sub}</p></div></div>`;
      state.meta.groups.filter((g) => g.step === step).forEach((g) => { html += renderGroup(g); });
      if (step === '03') {
        html += `<div class="group" data-group="musicNote" id="musicNoteWrap" hidden>
          <div class="group-head"><h3>配乐要求 <small>选了有配乐才有</small></h3><p>写给 non_diegetic_music 的一句话方向。</p></div>
          <input type="text" name="musicNote" class="text-input" maxlength="1000" placeholder="例：低沉大提琴长音，随转折渐起。">
        </div>`;
      }
      if (step === '04') html += extras04();
      if (step === '05') html += extras05();
      html += '</section>';
    }
    $('#groups').innerHTML = html;
  }

  function renderStepNav() {
    const rows = [['step-presets', '00', '搭配方案']];
    for (const step of ['01', '02', '03', '04', '05']) rows.push(['step-' + step, step, STEP_META[step][1]]);
    $('#stepNav').innerHTML = rows.map(([id, num, name]) =>
      `<a class="step-link" href="#${id}" data-target="${id}"><span>${num}</span>${esc(name)}</a>`
    ).join('');
    // step-presets 的锚点：给 preset section 加 id
    const ps = document.querySelector('.preset-strip'); if (ps) ps.id = 'step-presets';
  }

  function initSpy() {
    const links = Array.from(document.querySelectorAll('.step-link'));
    const sections = links.map((l) => document.getElementById(l.dataset.target)).filter(Boolean);
    const mark = () => {
      let cur = sections[0];
      for (const s of sections) if (s.getBoundingClientRect().top <= 140) cur = s;
      links.forEach((l) => l.classList.toggle('on', cur && l.dataset.target === cur.id));
    };
    addEventListener('scroll', () => requestAnimationFrame(mark), { passive: true });
    mark();
  }

  /* ------------------------------------------------------------------ */
  /* 状态 <-> 表单                                                       */
  /* ------------------------------------------------------------------ */
  function readForm() {
    const v = Object.assign({}, state.values);
    for (const g of state.meta.groups) {
      if (g.kind === 'range') {
        const el = form.elements[g.key];
        v[g.key] = Number(el && el.value !== undefined ? el.value : g.default);
      } else if (g.kind === 'select') {
        const el = form.elements[g.key];
        v[g.key] = el ? String(el.value) : String(g.default);
      } else {
        const el = form.querySelector(`input[name="${g.key}"]:checked`);
        v[g.key] = el ? el.value : String(g.default);
      }
    }
    for (const k of TEXT_KEYS) {
      const el = form.elements[k];
      v[k] = el ? String(el.value) : '';
    }
    v.referenceFocus = Array.from(form.querySelectorAll('input[name="referenceFocus"]:checked')).map((x) => x.value);
    state.values = v;
  }

  function syncForm() {
    const v = state.values;
    for (const g of state.meta.groups) {
      if (g.kind === 'range') {
        const el = form.elements[g.key];
        if (el) el.value = v[g.key];
      } else if (g.kind === 'select') {
        const el = form.elements[g.key];
        if (el) el.value = String(v[g.key]);
      } else {
        form.querySelectorAll(`input[name="${g.key}"]`).forEach((el) => { el.checked = String(el.value) === String(v[g.key]); });
      }
    }
    for (const k of TEXT_KEYS) { const el = form.elements[k]; if (el) el.value = v[k] || ''; }
    form.querySelectorAll('input[name="referenceFocus"]').forEach((el) => { el.checked = (v.referenceFocus || []).includes(el.value); });
    updateRangeOut();
    updateVisibility();
    updateCounts();
  }

  function updateRangeOut() {
    for (const g of state.meta.groups) {
      if (g.kind !== 'range') continue;
      const out = document.getElementById('out-' + g.key);
      if (!out) continue;
      const n = Number(state.values[g.key]);
      if (g.key === 'shots') out.textContent = n === 0 ? '0 · AI 自主' : (n === 1 ? '1 · 一镜到底' : n + ' 镜');
      else out.textContent = n + ' ' + (g.unit || '');
    }
  }

  function updateVisibility() {
    const wrap = $('#musicNoteWrap');
    if (wrap) wrap.hidden = state.values.music !== 'has';
    const hint = $('#assetsHint');
    if (hint && state.meta.labels && state.meta.labels.inputNeeds) {
      const needs = state.meta.labels.inputNeeds[state.values.inputMode] || '';
      hint.textContent = `${state.values.inputMode}：${needs}`;
    }
  }

  function updateCounts() {
    const c = $('#contentCount');
    if (c) c.textContent = (state.values.content || '').length.toLocaleString('zh-CN') + ' 字';
  }

  function persist() { try { localStorage.setItem(STORE, JSON.stringify(state.values)); } catch (_) {} }

  function restore() {
    try {
      const raw = localStorage.getItem(STORE);
      if (!raw) return null;
      const v = JSON.parse(raw);
      if (!v || typeof v !== 'object') return null;
      const base = emptyValues(state.meta);
      const out = Object.assign(base, v);
      // 只接受 schema 里仍合法的枚举值；不合法的回默认。
      for (const g of state.meta.groups) {
        if (g.kind === 'range') {
          const n = Number(out[g.key]);
          out[g.key] = Number.isFinite(n) ? Math.min(g.max, Math.max(g.min, Math.round(n))) : g.default;
        } else if (!g.options.some((o) => String(o.value) === String(out[g.key]))) out[g.key] = String(g.default);
      }
      out.referenceFocus = Array.isArray(out.referenceFocus) ? out.referenceFocus.filter((x) => state.meta.focusOptions.includes(x)) : [];
      return out;
    } catch (_) { return null; }
  }

  /* ------------------------------------------------------------------ */
  /* /api/compose → 右侧实时预览                                          */
  /* ------------------------------------------------------------------ */
  let composeTimer = null;
  function scheduleCompose() { clearTimeout(composeTimer); composeTimer = setTimeout(composeNow, 70); }

  async function composeNow() {
    const my = ++state.seq;
    let res, data;
    try {
      res = await fetch('/api/compose', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ values: state.values }) });
      data = await res.json();
    } catch (err) { setPreviewError('后端没有响应：' + err); return; }
    if (my !== state.seq) return;
    if (!res.ok || !data.ok) { setPreviewError(data && data.error ? data.error.message : '组装失败'); return; }
    applyPreview(data);
  }

  function setPreviewError(msg) { $('#issues').innerHTML = `<div class="issue err">${esc(msg)}</div>`; }

  function applyPreview(data) {
    state.result = data;
    $('#briefPre').textContent = data.brief;
    $('#charCount').textContent = Number(data.charCount).toLocaleString('zh-CN');
    $('#fingerprint').textContent = '#' + (data.fingerprint || '');
    $('#scoreNum').textContent = data.score;
    $('#scoreRing').style.setProperty('--score', data.score);
    $('#scoreRing').setAttribute('aria-label', '就绪度 ' + data.score + '%');

    const facts = $('#facts');
    facts.innerHTML = '';
    (data.facts || []).forEach((f) => {
      const el = document.createElement('span'); el.className = 'fact'; el.title = f.label;
      el.innerHTML = `<i>${esc(f.label)}</i>${esc(f.value)}`; facts.appendChild(el);
    });

    const issues = $('#issues');
    issues.innerHTML = '';
    const missingNames = { content: '原文', assets: '素材' };
    if (data.missing && data.missing.length) {
      const d = document.createElement('div'); d.className = 'issue err';
      d.textContent = '还缺必填项：' + data.missing.map((x) => missingNames[x] || x).join('、');
      issues.appendChild(d);
    }
    (data.warnings || []).forEach((w) => { const d = document.createElement('div'); d.className = 'issue warn'; d.textContent = w; issues.appendChild(d); });
    if (!data.missing || !data.missing.length) {
      if (!(data.warnings || []).length) {
        const d = document.createElement('div'); d.className = 'issue ok'; d.textContent = '✓ 已就绪 · 复制、下载或存到 exports';
        issues.appendChild(d);
      }
    }
    $('#scoreText').textContent = data.score >= 100 ? '就绪 · 可以拿走' : (data.score >= 60 ? '快好了 · 补上必填项' : '还缺：原文');

    // 缺 content 的时候把原文框描红
    const box = $('#content'); if (box) box.classList.toggle('needs-input', data.missing && data.missing.includes('content'));
  }

  /* ------------------------------------------------------------------ */
  /* 按钮                                                               */
  /* ------------------------------------------------------------------ */
  function toast(msg) {
    const el = $('#toast'); el.textContent = msg; el.classList.add('show');
    clearTimeout(toast._t); toast._t = setTimeout(() => el.classList.remove('show'), 2300);
  }

  function slug(t) { return String(t || '').trim().replace(/[\\/:*?"<>|]/g, '').slice(0, 24); }

  async function doCopy() {
    if (!state.result || !state.result.brief) return;
    const text = state.result.brief;
    try {
      if (navigator.clipboard && window.isSecureContext) await navigator.clipboard.writeText(text);
      else { const ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta); ta.select(); document.execCommand('copy'); ta.remove(); }
      toast('已复制 brief · ' + text.length + ' 字符');
    } catch (err) { toast('复制失败，请手动选择文本'); }
  }

  function doDownload() {
    if (!state.result) return;
    const name = `H3-${slug(state.values.title) || '片名'}-v1.txt`;
    const blob = new Blob([state.result.brief], { type: 'text/plain;charset=utf-8' });
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 3000);
    toast('已下载 ' + name);
  }

  async function doSave() {
    try {
      const res = await fetch('/api/save', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ values: state.values }) });
      const data = await res.json();
      if (!res.ok || !data.ok) { toast(data && data.error ? data.error.message : '保存失败'); return; }
      toast('已存到 exports：' + data.name);
      await loadSaved();
    } catch (err) { toast('保存失败：' + err); }
  }

  async function loadSaved() {
    try {
      const data = await (await fetch('/api/library')).json();
      const box = $('#saved');
      if (!data.files || !data.files.length) { box.hidden = true; return; }
      box.hidden = false;
      const names = data.files.slice(0, 3).map((f) => `<li>${esc(f.name)}</li>`).join('');
      box.innerHTML = `<span>已存入 exports · ${data.files.length} 条</span><ul>${names}</ul>`;
    } catch (_) {}
  }

  function applyPreset(p, btn) {
    Object.assign(state.values, p.values);
    syncForm(); persist(); scheduleCompose();
    document.querySelectorAll('.preset.is-active').forEach((x) => x.classList.remove('is-active'));
    if (btn) btn.classList.add('is-active');
    toast('已套用：' + p.name);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function renderPresets() {
    const box = $('#presets');
    box.innerHTML = state.meta.presets.map((p, i) => {
      const bits = [];
      if ('tier' in p.values) bits.push(optLabel(byKey('tier'), p.values.tier).replace('默认 ', ''));
      if ('shots' in p.values) bits.push(p.values.shots === 0 ? 'AI 自主' : (p.values.shots === 1 ? '一镜到底' : p.values.shots + ' 镜'));
      if ('angle' in p.values) bits.push('角度 ' + (p.values.angle === 'auto' ? '不限' : p.values.angle));
      if ('duration' in p.values) bits.push(p.values.duration + ' 秒');
      if ('music' in p.values && p.values.music === 'has') bits.push('有配乐');
      return `<button type="button" class="preset" role="listitem" data-preset="${i}">
        <span class="preset-idx">${String(i + 1).padStart(2, '0')}</span>
        <strong>${esc(p.name)}</strong>
        <span class="preset-note">${esc(p.note || '')}</span>
        <span class="preset-bits">${bits.map((b) => `<i>${esc(b)}</i>`).join('')}</span>
      </button>`;
    }).join('');
  }

  function byKey(k) { return state.meta.groups.find((g) => g.key === k); }

  async function doDice() {
    try {
      const data = await (await fetch('/api/suggest', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' })).json();
      if (data.ok && data.values) {
        for (const g of state.meta.groups) if (g.key in data.values) state.values[g.key] = data.values[g.key];
        syncForm(); persist(); scheduleCompose();
        document.querySelectorAll('.preset.is-active').forEach((x) => x.classList.remove('is-active'));
        toast('摇到一组：' + optLabel(byKey('tier'), state.values.tier) + ' · ' + state.values.shots + ' 镜 · ' + state.values.duration + ' 秒');
      }
    } catch (_) { toast('摇不动，后端没响应'); }
  }

  function doReset() {
    if (!confirm('清空所有选择与原文，回到默认？')) return;
    state.values = emptyValues(state.meta);
    syncForm(); persist(); scheduleCompose();
    document.querySelectorAll('.preset.is-active').forEach((x) => x.classList.remove('is-active'));
    toast('已回到默认');
  }

  async function doQuit() {
    if (!confirm('退出 ' + (state.meta && state.meta.app ? state.meta.app.name : 'H3 限制级 Brief 选择器') + '？这个本地页面会停止。')) return;
    try { await fetch('/api/shutdown', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' }); } catch (_) {}
    document.body.innerHTML = '<div class="bye"><h1>H3 限制级 Brief 选择器已退出</h1><p>可以关掉这个标签页了。下次双击桌面快捷方式重新打开。</p></div>';
  }

  /* ------------------------------------------------------------------ */
  /* boot                                                               */
  /* ------------------------------------------------------------------ */
  async function boot() {
    let meta;
    try { meta = await (await fetch('/api/meta')).json(); }
    catch (err) { document.body.innerHTML = '<div class="bye"><h1>后端没有响应</h1><p>请重新双击桌面快捷方式。</p></div>'; return; }
    state.meta = meta;
    state.values = emptyValues(meta);
    const restored = restore(); if (restored) state.values = restored;

    renderStepNav();
    renderAll();
    renderPresets();
    $('#comboCount').textContent = meta.counts.combinationsText || Number(meta.counts.combinations).toLocaleString('en-US');
    $('#appVersion').textContent = 'v' + meta.app.version;
    $('#appTagline').textContent = meta.app.tagline;
    $('#appOffline').textContent = meta.app.offline;
    if (meta.app.kicker) $('#kicker').textContent = meta.app.kicker;
    document.title = meta.app.name + ' · director-assistant';

    syncForm();
    initSpy();
    composeNow();
    loadSaved();

    form.addEventListener('input', () => {
      readForm(); persist(); updateRangeOut(); updateVisibility(); updateCounts(); scheduleCompose();
      document.querySelectorAll('.preset.is-active').forEach((x) => x.classList.remove('is-active'));
    });
    form.addEventListener('change', () => { readForm(); persist(); updateRangeOut(); updateVisibility(); scheduleCompose(); });

    $('#copyBtn').addEventListener('click', doCopy);
    $('#downloadBtn').addEventListener('click', doDownload);
    $('#saveBtn').addEventListener('click', doSave);
    $('#diceBtn').addEventListener('click', doDice);
    $('#resetBtn').addEventListener('click', doReset);
    $('#quitBtn').addEventListener('click', doQuit);
    $('#presets').addEventListener('click', (e) => {
      const b = e.target.closest('.preset'); if (!b) return;
      applyPreset(meta.presets[Number(b.dataset.preset)], b);
    });
    document.addEventListener('keydown', (e) => { if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') doCopy(); });
  }

  boot();
})();
