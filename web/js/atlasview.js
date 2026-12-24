// Pantalla del atlas 3D (exploración libre, vista de incidencia y quiz de identificación)
import { esc, ic, $, norm, data, S, save, touchDay, shuffle, bul, toast } from './core.js';
import { LANG } from './i18n.js';
import { Atlas, SYS, LAYERS } from './atlas.js';

let atlas = null, host = null, ready = null, notes = [], lastMode = 'free';

async function ensure() {
  if (ready) return ready;
  host = document.createElement('div'); host.style.cssText = 'position:absolute;inset:0';
  ready = (async () => {
    const [names, an] = await Promise.all([data('names_es'), data('atlas_notes')]);
    notes = an?.notes || [];
    atlas = new Atlas(host);
    try { atlas.sex = localStorage.getItem('placa.sexo') === 'f' ? 'f' : 'm'; } catch (e) {}
    await atlas.init(names || {});
    await atlas.loadLandmarks();
    await Promise.all([atlas.setLayer('esqueleto', true, 1), atlas.setLayer('organos', true, 1), atlas.setLayer('piel', true, 0.22)]);
    await atlas.setSex(atlas.sex);
    atlas.view('anterior');
    return atlas;
  })();
  return ready;
}
// "=nombre" exige igualdad exacta; el resto son subcadenas del nombre en inglés
const noteFor = part => { const en = part.en.toLowerCase(); return notes.find(n => (n.match || []).some(m => m[0] === '=' ? en === m.slice(1) : en.includes(m))); };
const hex = n => '#' + n.toString(16).padStart(6, '0');

export async function mountAtlas(view, params = {}) {
  view.classList.add('flush');
  view.innerHTML = `<div class="atlas" id="atlas">
    <div class="a-load"><i class="spin"></i>Cargando modelo 3D…</div>
    <div class="a-top"><button class="fab" data-a="back" aria-label="Volver a la vista anterior" hidden>${ic('undo')}</button><label class="search">${ic('search')}<input id="a-q" type="search" placeholder="Buscar estructura…" autocomplete="off" enterkeyhint="search"></label></div>
    <div class="a-views">${[['anterior', 'ANT'], ['posterior', 'POST'], ['derecha', 'DER'], ['izquierda', 'IZQ'], ['superior', 'SUP']].map(v => `<button data-v="${v[0]}">${v[1]}</button>`).join('')}</div>
    <div class="a-side">
      <button class="fab" data-a="layers" aria-label="Capas">${ic('layers')}</button>
      <button class="fab" data-a="xray" aria-label="Modo rayos X">${ic('radiation')}</button>
      <button class="fab" data-a="clip" aria-label="Plano de corte">${ic('slice')}</button>
      <button class="fab" data-a="marks" aria-label="Reparos óseos">${ic('target')}</button>
      <button class="fab" data-a="tags" aria-label="Etiquetas">${ic('tag')}</button>
      <button class="fab" data-a="reset" aria-label="Restablecer">${ic('rotate-ccw')}</button>
    </div>
    <div id="a-ui"></div>
    <div class="a-lab mv" id="a-lab"></div><span class="a-or l" id="a-ol"></span><span class="a-or r" id="a-or"></span>
    <p class="a-hint" id="a-hint">Girá con un dedo · zoom y desplazamiento con dos · doble toque para enfocar</p>
  </div>`;
  const root = $('#atlas', view), ui = $('#a-ui', root);
  let a;
  try { a = await ensure(); } catch (e) { $('.a-load', root).innerHTML = 'No se pudo cargar el modelo 3D.'; return; }
  if (!root.isConnected) return;
  let panel = null, clipAxis = null, clipT = 0.6, mode = params.mode || 'free';
  root.classList.toggle('quiz', mode === 'quiz');
  host.style.bottom = mode === 'quiz' ? '50%' : '0';
  root.prepend(host); $('.a-load', root).remove();
  a.resize();
  const hint = $('#a-hint', root);
  const setX = on => { a.setXray(on); root.classList.toggle('xr', on); $('[data-a=xray]', root).classList.toggle('on', on); };
  setX(a.xray);
  const backBtn = $('[data-a=back]', root);
  a.onHistory = n => { backBtn.hidden = !n || mode !== 'free'; };
  a.onHistory(a.hist.length);
  a.onProgress = (id, on) => { hint.textContent = on ? 'Cargando capa…' : ''; };

  const inset = () => { const el = ui.firstElementChild, px = el && mode !== 'quiz' ? el.offsetHeight + (el.classList.contains('sheet') ? 0 : 12) : 0; a.setInset(px); px ? root.style.setProperty('--ins', px + 'px') : root.style.removeProperty('--ins'); };
  const SIDE = { fr: { I: 'G' }, en: { I: 'L', D: 'R' } }[LANG] || {};
  const OR = { I: ['I', 'D', 'izquierda', 'derecha'], D: ['D', 'I', 'derecha', 'izquierda'], A: ['A', 'P', 'anterior', 'posterior'], P: ['P', 'A', 'posterior', 'anterior'] };
  a.onView = o => { const x = OR[o], r = $('#a-or', root), l = $('#a-ol', root); if (!r) return; r.textContent = SIDE[x[0]] || x[0]; l.textContent = SIDE[x[1]] || x[1]; r.title = 'Lado ' + (o === 'I' || o === 'D' ? x[2] + ' del paciente' : x[2]); l.title = 'Lado ' + (o === 'I' || o === 'D' ? x[3] + ' del paciente' : x[3]); };
  a.onView(a._o || 'I'); a.gestures = mode === 'free'; a.quiz = mode === 'quiz'; a.ghost.opacity = a.quiz ? 0.13 : 0.06; a.setInset(0);
  // ---- etiquetas sobre las estructuras: se recalculan cuando la cámara se detiene
  const lab = $('#a-lab', root); let etq = 1;   // 1 nombres · 2 números para adivinar · 0 ocultas
  try { const v = localStorage.getItem('placa.etiquetas'); etq = v === '0' ? 0 : v === '2' ? 2 : 1; } catch (e) {}
  const drawLabels = () => {
    if (!lab.isConnected) return;
    lab.innerHTML = '';
    if (!etq || mode !== 'free') return;
    const W = root.clientWidth, placed = [];
    for (const k of a.labels(24)) {
      if (placed.length >= 8) break;
      if (k.part === a.selected) continue;
      const el = document.createElement('button'); el.className = 'a-tag'; el.dataset.pid = k.part.id;
      const left = k.x < W / 2; if (left) el.classList.add('l');
      if (etq === 2) el.classList.add('n');
      el.innerHTML = `<i></i><span>${etq === 2 ? placed.length + 1 : esc(k.part.name)}</span>`; lab.appendChild(el);
      const tw = el.offsetWidth, th = el.offsetHeight, x = left ? k.x - tw + 8 : k.x - 8, y = k.y - th / 2;
      if (x < 58 || x + tw > W - 60 || placed.some(q => x < q.x + q.w + 5 && x + tw + 5 > q.x && y < q.y + q.h + 4 && y + th + 4 > q.y)) { el.remove(); continue; }
      el.style.transform = `translate(${Math.round(x)}px,${Math.round(y)}px)`; placed.push({ x, y, w: tw, h: th });
    }
    lab.classList.remove('mv');
  };
  a.onMove = () => lab.classList.add('mv');
  a.onSettle = drawLabels;
  $('[data-a=tags]', root).classList.toggle('on', !!etq);
  const close = () => { panel = null; ui.innerHTML = ''; inset(); };
  const sheet = (title, body) => { ui.innerHTML = `<div class="sheet"><div class="sheet-h"><h2>${title}</h2><button class="iconbtn" data-a="close" aria-label="Cerrar">${ic('x')}</button></div><div class="sheet-b">${body}</div></div>`; hint.textContent = ''; inset(); };

  function layersPanel() {
    panel = 'layers';
    sheet('Capas', `<div class="seg" style="margin-bottom:10px"><button data-sex="m" class="${a.sex === 'm' ? 'on' : ''}">Hombre</button><button data-sex="f" class="${a.sex === 'f' ? 'on' : ''}">Mujer</button></div>` + a.state().map(l => `<div class="layer ${l.visible ? 'on' : ''}" data-l="${l.id}">
      <button class="sw" data-a="tog" aria-label="Mostrar u ocultar ${esc(l.name)}">${ic(l.visible ? 'eye' : 'eye-off')}</button>
      <div><b>${esc(l.name)}</b><em>${l.count} estructuras</em></div><span class="tiny muted">${Math.round(l.opacity * 100)}%</span>
      <input type="range" min="5" max="100" value="${Math.round(l.opacity * 100)}" aria-label="Opacidad de ${esc(l.name)}"></div>`).join('') +
      (a.hiddenCount() ? `<button class="btn ghost sm block" data-a="showall" style="margin-top:10px">Mostrar las ${a.hiddenCount()} estructuras ocultas</button>` : '') +
      `<p class="tiny muted" style="margin-top:12px">Modelo: BodyParts3D © The Database Center for Life Science, CC BY-SA 2.1 Japón. Ligamentos y articulaciones: Z-Anatomy, CC BY-SA 4.0. Órganos femeninos: HuBMAP CCF 3D Reference Object Library, CC BY 4.0.${a.sex === 'f' ? ' En el modelo «Mujer», el esqueleto, los músculos y la piel siguen siendo los del modelo base masculino, y la ubicación de los órganos femeninos es aproximada.' : ''}</p>`);
  }
  function clipPanel() {
    panel = 'clip';
    ui.innerHTML = `<div class="a-clip"><div class="seg">${[[null, 'Sin corte'], ['axial', 'Axial'], ['coronal', 'Coronal'], ['sagital', 'Sagital']].map(x => `<button data-c="${x[0] || ''}" class="${clipAxis === x[0] ? 'on' : ''}">${x[1]}</button>`).join('')}</div>
      ${clipAxis ? `<input id="a-ct" type="range" min="0" max="1000" value="${Math.round(clipT * 1000)}" aria-label="Posición del corte">` : `<p class="tiny muted" style="margin-top:8px">Elegí un plano para cortar el modelo, como en TC o RM.</p>`}</div>`;
    hint.textContent = ''; inset();
  }
  function selPanel(part) {
    if (mode === 'quiz') return;
    if (!part) { if (panel === 'sel') close(); return; }
    panel = 'sel';
    const n = noteFor(part), sys = SYS[part.s] || SYS.otro;
    const tabs = n ? [['what', 'Qué es'], ['rx', 'Rx'], ['tc', 'TC'], ['rm', 'RM'], ['patho', 'Patología']].filter(t => n[t[0]] && n[t[0]].length) : [];
    sheet(esc(part.name), `<p class="small muted" style="margin-top:-4px"><span class="badge" style="margin-right:6px"><i style="width:8px;height:8px;border-radius:50%;background:${hex(sys.color)}"></i>${esc(sys.name)}</span>${esc(part.en.replace(/, nsn$/, ''))}</p>
      ${tabs.length ? `<div class="tabs3">${tabs.map((t, i) => `<button data-t="${t[0]}" class="${i ? '' : 'on'}">${t[1]}</button>`).join('')}</div><div id="a-note" class="small" style="line-height:1.5"></div>` : ''}
      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px">
        <button class="btn ghost sm" data-a="focus">${ic('focus')}Enfocar</button>
        <button class="btn ghost sm" data-a="isolate">${ic('crosshair')}Aislar</button>
        <button class="btn ghost sm" data-a="hide">${ic('eye-off')}Ocultar</button></div>`);
    const show = k => { const el = $('#a-note', ui); if (!el) return; el.innerHTML = k === 'patho' ? bul(n.patho) : esc(n[k]); ui.querySelectorAll('[data-t]').forEach(b => b.classList.toggle('on', b.dataset.t === k)); inset(); };
    if (tabs.length) show(tabs[0][0]);
    ui.onclick = e => { const t = e.target.closest('[data-t]'); if (t) show(t.dataset.t); };
  }
  a.onSelect = selPanel;
  function lmPanel(l) {
    if (!l) { if (panel === 'lm') close(); return; }
    panel = 'lm';
    const bone = a.parts.get(l.bone);
    sheet(esc(l.name), `<p class="small muted" style="margin-top:-4px"><span class="badge" style="margin-right:6px"><i style="width:8px;height:8px;border-radius:50%;background:#ffb224"></i>Reparo óseo</span>${l.level ? `Nivel ${esc(l.level)}` : esc(bone?.name || '')}</p>
      <p class="small" style="line-height:1.5;margin-top:10px">${esc(l.use)}</p>
      <div style="display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-top:12px">
        <button class="btn ghost sm" data-a="lmfocus">${ic('focus')}Enfocar</button>
        <button class="btn ghost sm" data-a="lmbone">${ic('bone')}Ver el hueso</button></div>`);
  }
  a.onLandmark = lmPanel;
  const setMarks = async on => {
    if (on && !a.layers.esqueleto.visible) await a.setLayer('esqueleto', true);
    await a.setLandmarks(on); $('[data-a=marks]', root).classList.toggle('on', a.lmOn);
    if (on && a.lmOn) hint.textContent = 'Tocá un punto naranja para ver el reparo';
  };
  $('[data-a=marks]', root).classList.toggle('on', a.lmOn);

  // ---- búsqueda
  const q = $('#a-q', root);
  let all = [];
  const index = () => { all = a.list().map(p => ({ p, k: norm(p.name) + ' ' + p.en })).concat(a.lm.map(l => ({ l, p: { name: l.name }, k: norm(l.name + ' reparo') }))); };
  index();
  const results = () => {
    root.querySelector('.a-results')?.remove();
    const s = norm(q.value.trim()); if (s.length < 2) return;
    const words = s.split(/\s+/);
    const hit = all.filter(x => words.every(w => x.k.includes(w))).sort((x, y) => x.p.name.length - y.p.name.length).slice(0, 30);
    const box = document.createElement('div'); box.className = 'a-results';
    box.innerHTML = hit.length ? hit.map(x => x.l ? `<button data-lm="${x.l.id}"><i style="background:#ffb224"></i>${esc(x.l.name)}<span>Reparo</span></button>` : `<button data-id="${x.p.id}"><i style="background:${hex((SYS[x.p.s] || SYS.otro).color)}"></i>${esc(x.p.name)}<span>${esc(LAYERS.find(l => l.id === x.p.layer).name)}</span></button>`).join('') : '<p class="empty" style="padding:16px">Sin resultados</p>';
    root.appendChild(box);
  };
  q.addEventListener('input', results);
  q.addEventListener('focus', () => { if (panel) close(); results(); });

  root.addEventListener('click', async e => {
    const r = e.target.closest('.a-results button');
    if (r) {
      root.querySelector('.a-results').remove(); q.value = ''; q.blur();
      if (r.dataset.lm) { const l = a.lm.find(x => x.id === r.dataset.lm); await setMarks(true); a.select(null, true); a.selectLandmark(l); a.focusLandmark(l); }
      else await a.reveal(r.dataset.id);
      return;
    }
    if (!e.target.closest('.a-top')) root.querySelector('.a-results')?.remove();
    const tg = e.target.closest('.a-tag'); if (tg) { const pt = a.parts.get(tg.dataset.pid);
      if (pt && tg.classList.contains('n')) { const w0 = tg.offsetWidth; tg.classList.remove('n'); $('span', tg).textContent = pt.name; if (tg.classList.contains('l')) { const m = /translate\((-?\d+)px,\s*(-?\d+)px\)/.exec(tg.style.transform); if (m) tg.style.transform = `translate(${Math.max(6, +m[1] - (tg.offsetWidth - w0))}px,${m[2]}px)`; } tg.style.zIndex = 3; return; }
      if (pt) a.select(pt); return; }
    const v = e.target.closest('[data-v]'); if (v) { a.view(v.dataset.v); return; }
    const sx = e.target.closest('[data-sex]');
    if (sx) {
      if (sx.dataset.sex !== a.sex) {
        sx.innerHTML = '<i class="spin"></i>';
        await a.setSex(sx.dataset.sex); a.clearHistory(); index();
        try { localStorage.setItem('placa.sexo', a.sex); } catch (err) {}
      }
      if (panel === 'layers') layersPanel();
      return;
    }
    const c = e.target.closest('[data-c]');
    if (c) { clipAxis = c.dataset.c || null; a.setClip(clipAxis, clipT); $('[data-a=clip]', root).classList.toggle('on', !!clipAxis); clipPanel(); return; }
    const b = e.target.closest('[data-a]'); if (!b) return;
    const act = b.dataset.a, sel = a.selected;
    if (act === 'close') { close(); if (sel) a.select(null, true); if (a.lmSel) a.selectLandmark(null, true); }
    else if (act === 'back') { a.back(); if (panel === 'layers') layersPanel(); }
    else if (act === 'marks') { await setMarks(!a.lmOn); if (!a.lmOn && panel === 'lm') close(); }
    else if (act === 'lmfocus' && a.lmSel) a.focusLandmark(a.lmSel);
    else if (act === 'lmbone' && a.lmSel) { const id = a.lmSel.bone; a.selectLandmark(null, true); await a.reveal(id); }
    else if (act === 'layers') panel === 'layers' ? close() : layersPanel();
    else if (act === 'clip') panel === 'clip' ? close() : clipPanel();
    else if (act === 'xray') setX(!a.xray);
    else if (act === 'tags') { etq = etq === 1 ? 2 : etq === 2 ? 0 : 1; b.classList.toggle('on', !!etq); try { localStorage.setItem('placa.etiquetas', String(etq)); } catch (err) {} drawLabels(); toast(['Etiquetas ocultas', 'Etiquetas con nombre', 'Números: pensá el nombre y tocá para verlo'][etq]); }
    else if (act === 'reset') { a.showAll(); clipAxis = null; a.setClip(null); $('[data-a=clip]', root).classList.remove('on'); a.select(null, true); close(); a.view('anterior'); a.clearHistory(); }
    else if (act === 'showall') { a.showAll(); layersPanel(); }
    else if (act === 'tog') { const id = b.closest('.layer').dataset.l; b.innerHTML = '<i class="spin"></i>'; await a.setLayer(id, !a.layers[id].visible); if (panel === 'layers') layersPanel(); }
    else if (act === 'focus' && sel) a.spotlight(sel);
    else if (act === 'isolate' && sel) a.isolate(sel);
    else if (act === 'hide' && sel) { a.hide(sel); close(); }
  });
  root.addEventListener('input', e => {
    if (e.target.id === 'a-ct') { clipT = e.target.value / 1000; a.setClip(clipAxis, clipT); return; }
    const l = e.target.closest('.layer'); if (l && e.target.type === 'range') { a.setLayer(l.dataset.l, null, e.target.value / 100); l.querySelector('span.tiny').textContent = e.target.value + '%'; }
  });

  // ---- vista de una incidencia: el modelo visto desde el tubo
  if (params.p) {
    const rx = await data('rx'); const pr = rx?.projections.find(x => x.id === params.p);
    if (pr && pr.view3d) {
      mode = 'beam';
      await a.setLayer('esqueleto', true, 1); await a.setLayer('piel', true, 0.5);
      for (const id of ['musculos', 'vasos', 'nervioso', 'ligamentos']) if (a.layers[id].visible) await a.setLayer(id, false);
      a.showAll(); a.setClip(null); setX(true); a.beamView(pr.view3d);
      ui.innerHTML = `<div class="a-beam">${ic('radiation')}<div style="flex:1"><b>${esc(pr.name)}</b><span>Vista desde el tubo · rayo central: ${esc(pr.centralRay || '')}</span></div><a class="btn sm" href="#/estudio/rx/${esc(pr.id)}">Ficha</a></div>`;
      hint.textContent = '';
    }
  }
  // al volver a la exploración libre desde una incidencia o el quiz, se restablece el modelo
  if (mode === 'free' && lastMode !== 'free') {
    const def = { esqueleto: 1, organos: 1, piel: 0.22 };
    for (const l of LAYERS) await a.setLayer(l.id, l.id in def, def[l.id] ?? 1);
    await a.setSex(a.sex);
    a.showAll(); a.setClip(null); a.select(null, true); setX(false); a.view('anterior');
  }
  if (mode !== 'free') a.clearHistory();
  if (mode !== 'free' && a.spot) a._setSpot(null);
  a.gestures = mode === 'free'; a.quiz = mode === 'quiz'; a.ghost.opacity = a.quiz ? 0.13 : 0.06; inset();
  if (mode !== 'free' && a.lmOn) await setMarks(false);
  lastMode = mode;
  // enlaces directos: ?sex=f cambia de modelo para esta visita, ?hide=id,id oculta piezas, ?s=id enfoca una
  if (params.sex && params.sex !== a.sex) { await a.setSex(params.sex); index(); }
  if (params.hide) for (const id of params.hide.split(',')) { const p = a.parts.get(id); if (p) { p.hidden = true; if (p.mesh) p.mesh.visible = false; } }
  if (params.s) await a.reveal(params.s);
  if (params.v) a.view(params.v);

  // ---- quiz de identificación
  if (mode === 'quiz') runQuiz(a, ui, hint, setX);
}

async function runQuiz(a, ui, hint, setX) {
  setX(false); a.setClip(null); a.showAll();
  const pools = { esqueleto: 'Huesos', ligamentos: 'Ligamentos', organos: 'Órganos', vasos: 'Corazón y vasos', musculos: 'Músculos', nervioso: 'Encéfalo' };
  if (a.sex === 'f') pools.mujer = 'Órganos femeninos';
  let layer = 'esqueleto', n = 0, ok = 0;
  const baseName = p => p.name.replace(/\s+(derech[oa]|izquierd[oa]|droite?|gauche)\b/i, '').replace(/^(right|left)\s+(\w)/i, (_, s, c) => c.toUpperCase());
  async function next() {
    for (const id of Object.keys(pools)) await a.setLayer(id, id === layer, 1);
    await a.setLayer('piel', true, 0.12);
    const pool = a.list().filter(p => p.layer === layer && p.s !== 'diente' && p.nt > 250);
    const target = pool[Math.floor(Math.random() * pool.length)];
    const others = shuffle([...new Set(pool.filter(p => baseName(p) !== baseName(target)).map(baseName))]).slice(0, 3);
    const opts = shuffle([baseName(target), ...others]);
    const center = () => { const b = a._box(target), sz = b.getSize(b.min.clone()); a.fit(b.expandByScalar(Math.min(0.1, Math.max(0.035, Math.max(sz.x, sz.y, sz.z) * 0.8)))); };
    a.select(target, true); a._setSpot(target); center();
    ui.innerHTML = `<div class="sheet" style="height:50%;max-height:50%"><div class="sheet-h"><h2>¿Qué estructura está resaltada?</h2><button class="chip" data-center aria-label="Centrar" title="Centrar" style="margin-left:auto;padding:6px 9px">${ic('focus')}</button><span class="badge acc">${ok}/${n}</span></div>
      <div class="sheet-b"><div class="chips" style="padding-bottom:4px">${Object.entries(pools).map(([k, v]) => `<button class="chip ${k === layer ? 'on' : ''}" data-pool="${k}">${v}</button>`).join('')}</div>
      <div id="q3">${opts.map(o => `<button class="q-opt" data-o="${esc(o)}"><i></i>${esc(o)}</button>`).join('')}</div></div></div>`;
    hint.textContent = '';
    ui.onclick = async e => {
      if (e.target.closest('[data-center]')) { center(); return; }
      const pl = e.target.closest('[data-pool]'); if (pl) { layer = pl.dataset.pool; next(); return; }
      const o = e.target.closest('.q-opt'); const box = ui.querySelector('#q3');
      if (o && !box.classList.contains('locked')) {
        box.classList.add('locked'); n++; const good = o.dataset.o === baseName(target); if (good) ok++;
        S.atlas3d.n++; if (good) S.atlas3d.ok++; save(); touchDay();
        box.querySelectorAll('.q-opt').forEach(b => { if (b.dataset.o === baseName(target)) b.classList.add('right'); else if (b === o) b.classList.add('wrong'); else b.classList.add('dim'); });
        ui.querySelector('.badge').textContent = `${ok}/${n}`;
        box.insertAdjacentHTML('beforeend', `<button class="btn block" data-next style="margin-top:12px">Siguiente ${ic('arrow-right')}</button>`);
      }
      if (e.target.closest('[data-next]')) next();
    };
  }
  next();
}
