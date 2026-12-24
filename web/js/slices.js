// Visor de cortes: estudios reales de TC y RM en los tres planos, con ventana ajustable
import { esc, ic, $, $$ } from './core.js';
import { locJson } from './i18n.js';

let INDEX = null;
const VOLS = new Map();
const index = async () => INDEX || (INDEX = await locJson('vol_index', 'vol/index.json').catch(() => null) || { volumes: [] });

async function load(meta, onProgress) {
  if (VOLS.has(meta.id)) return VOLS.get(meta.id);
  if (typeof DecompressionStream === 'undefined') throw new Error('old');
  const res = await fetch('vol/' + meta.file);
  if (!res.ok) throw new Error('net');
  const total = meta.bytes || +res.headers.get('content-length') || 0;
  let got = 0;
  const counted = res.body.pipeThrough(new TransformStream({ transform(chunk, ctl) { got += chunk.byteLength; if (total) onProgress(Math.min(1, got / total)); ctl.enqueue(chunk); } }));
  const buf = await new Response(counted.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const [nx, ny, nz] = meta.dims;
  const a = new Int16Array(buf, 0, nx * ny * nz);
  for (let r = 0, rows = ny * nz; r < rows; r++) { const o = r * nx; for (let x = 1; x < nx; x++) a[o + x] += a[o + x - 1]; }
  VOLS.set(meta.id, a);
  return a;
}

const PRESETS = [['Pulmón', -600, 1500], ['Mediastino', 40, 400], ['Abdomen', 50, 350], ['Hígado', 60, 150], ['Hueso', 500, 2000]];
const PLANES = { axial: 'Axial', coronal: 'Coronal', sagital: 'Sagital' };
const MODNAME = { tc: 'Tomografía', rm: 'Resonancia' };

export async function slicesList({ setTop, page, head }) {
  setTop('Visor de cortes', true);
  const { volumes } = await index();
  if (!volumes.length) return page(`${head('Estudio', 'Visor de cortes')}<p class="empty">Los estudios todavía no están disponibles.</p>`);
  page(`${head('Estudio', 'Visor de cortes', 'Estudios reales para recorrer corte por corte en los tres planos, con la ventana que elijas.')}
    <section class="sec"><div class="rows">${volumes.map(v => `<a class="row" href="#/estudio/cortes/${esc(v.id)}"><span class="rt"><b>${esc(v.title)}</b><span>${esc(v.desc || '')}</span></span><span class="badge">${MODNAME[v.modality] || ''}</span></a>`).join('')}</div></section>
    <p class="tiny muted" style="margin-top:12px">Cada estudio se descarga la primera vez que lo abrís (${volumes.map(v => (v.bytes / 1048576).toFixed(0) + ' MB').join(', ')}).</p>`);
}

export async function slicesView(id, { setTop, page, head }) {
  const { volumes } = await index();
  const m = volumes.find(v => v.id === id);
  setTop(m ? m.title : 'Visor de cortes', true);
  if (!m) return page('<p class="empty">Estudio no encontrado.</p>');
  const isTC = m.modality === 'tc';
  page(`<div class="sl">
      <div class="sl-stage" id="sl-stage"><canvas id="sl-c"></canvas>
        <span class="sl-o t" id="o-t"></span><span class="sl-o b" id="o-b"></span><span class="sl-o l" id="o-l"></span><span class="sl-o r" id="o-r"></span>
        <span class="sl-info tl" id="sl-pos"></span><span class="sl-info tr" id="sl-win"></span><span class="sl-info bl" id="sl-val"></span>
        <div class="sl-load" id="sl-load"><i class="spin"></i><span>Descargando estudio…</span></div>
      </div>
      <input id="sl-s" class="sl-range" type="range" min="0" max="1" value="0" aria-label="Corte">
      <div class="seg" id="sl-planes">${Object.entries(PLANES).map(([k, v]) => `<button data-p="${k}" class="${k === 'axial' ? 'on' : ''}">${v}</button>`).join('')}</div>
      <div class="seg" id="sl-tools" style="margin-top:8px"><button data-t="scroll" class="on">${ic('layers')} Recorrer</button><button data-t="win">${ic('contrast')} Ventana</button></div>
      ${isTC ? `<div class="chips" style="margin-top:10px">${PRESETS.map((p, i) => `<button class="chip" data-w="${i}">${p[0]}</button>`).join('')}</div>` : ''}
      <p class="small muted" id="sl-help" style="margin-top:${isTC ? 0 : 10}px"></p>
      <div class="card" style="margin-top:12px"><p class="small">${esc(m.desc || '')}</p>
        <p class="tiny muted" style="margin-top:8px">Vóxel ${m.spacing.map(s => (+s).toFixed(1)).join(' × ')} mm · ${m.dims.join(' × ')}. Estudio anonimizado y reducido para el teléfono: sirve para estudiar anatomía y ventanas, no para diagnóstico.</p>
        <p class="tiny muted" style="margin-top:6px">Fuente: ${m.source ? `<a href="${esc(m.source)}" target="_blank" rel="noopener">${esc(m.credit || m.source)}</a>` : esc(m.credit || '')} · ${esc(m.license || '')}${m.citation ? '<br>' + esc(m.citation) : ''}</p></div>
    </div>`);
  const cv = $('#sl-c'), ctx = cv.getContext('2d'), stage = $('#sl-stage'), slider = $('#sl-s');
  let vol;
  try { vol = await load(m, k => { const s = $('#sl-load span'); if (s) s.textContent = `Descargando estudio… ${Math.round(k * 100)} %`; }); }
  catch (e) { const l = $('#sl-load'); if (l) l.innerHTML = e.message === 'old' ? 'Este visor necesita una versión más nueva de Safari (16.4 o posterior).' : 'No se pudo descargar el estudio. Revisá la conexión.'; return; }
  if (!cv.isConnected) return;
  $('#sl-load').remove();

  const [nx, ny, nz] = m.dims, [sx, sy, sz] = m.spacing;
  const st = { plane: 'axial', pos: { axial: nz >> 1, coronal: ny >> 1, sagital: nx >> 1 }, tool: 'scroll', wl: isTC ? 40 : Math.round((m.range?.[1] ?? 3500) * 0.42), ww: isTC ? 400 : Math.round((m.range?.[1] ?? 3500) * 0.85) };
  // geometría de cada plano: ancho, alto, tamaño físico, cantidad de cortes y letras de orientación (arriba, abajo, izquierda, derecha)
  const G = {
    axial: { w: nx, h: ny, pw: sx, ph: sy, n: nz, o: ['Ant', 'Post', 'Der', 'Izq'] },
    coronal: { w: nx, h: nz, pw: sx, ph: sz, n: ny, o: ['Sup', 'Inf', 'Der', 'Izq'] },
    sagital: { w: ny, h: nz, pw: sy, ph: sz, n: nx, o: ['Sup', 'Inf', 'Ant', 'Post'] },
  };
  let img, px, raf = 0;
  const layout = () => {
    const g = G[st.plane]; cv.width = g.w; cv.height = g.h;
    const W = stage.clientWidth, ratio = (g.h * g.ph) / (g.w * g.pw), maxH = Math.min(W * 1.15, window.innerHeight * 0.52);
    let w = W, h = W * ratio; if (h > maxH) { h = maxH; w = h / ratio; }
    cv.style.width = w + 'px'; cv.style.height = h + 'px'; stage.style.height = Math.max(h, 180) + 'px';
    img = ctx.createImageData(g.w, g.h); px = new Uint32Array(img.data.buffer);
    slider.max = g.n - 1; slider.value = st.pos[st.plane];
    ['t', 'b', 'l', 'r'].forEach((k, i) => { $('#o-' + k).textContent = g.o[i]; });
    $('#sl-help').textContent = st.tool === 'scroll' ? 'Deslizá el dedo hacia arriba o abajo sobre la imagen para recorrer los cortes. Tocá un punto para medir.' : 'Deslizá en horizontal para el ancho (WW) y en vertical para el nivel (WL).';
  };
  const sample = (u, v, k) => st.plane === 'axial' ? vol[(k * ny + v) * nx + u] : st.plane === 'coronal' ? vol[((nz - 1 - v) * ny + k) * nx + u] : vol[((nz - 1 - v) * ny + u) * nx + k];
  const draw = () => {
    raf = 0; const g = G[st.plane], k = st.pos[st.plane], lo = st.wl - st.ww / 2, sc = 255 / st.ww; let i = 0;
    if (st.plane === 'axial') { let o = k * ny * nx; for (let n = g.w * g.h; i < n; i++, o++) { let c = (vol[o] - lo) * sc; c = c < 0 ? 0 : c > 255 ? 255 : c | 0; px[i] = 0xff000000 | c << 16 | c << 8 | c; } }
    else for (let v = 0; v < g.h; v++) for (let u = 0; u < g.w; u++, i++) { let c = (sample(u, v, k) - lo) * sc; c = c < 0 ? 0 : c > 255 ? 255 : c | 0; px[i] = 0xff000000 | c << 16 | c << 8 | c; }
    ctx.putImageData(img, 0, 0);
    if (!$('#sl-pos')) return;
    $('#sl-pos').textContent = `${PLANES[st.plane]} ${k + 1}/${g.n}`;
    $('#sl-win').textContent = isTC ? `WL ${Math.round(st.wl)} · WW ${Math.round(st.ww)}` : `Brillo ${Math.round(st.wl)} · Contraste ${Math.round(st.ww)}`;
  };
  const ask = () => { if (!raf) raf = requestAnimationFrame(draw); };
  const setPos = k => { const g = G[st.plane]; st.pos[st.plane] = Math.max(0, Math.min(g.n - 1, Math.round(k))); slider.value = st.pos[st.plane]; ask(); };
  const setWin = (wl, ww) => { st.wl = wl; st.ww = Math.max(isTC ? 20 : 50, ww); $$('[data-w]').forEach(b => b.classList.toggle('on', isTC && PRESETS[b.dataset.w][1] === st.wl && PRESETS[b.dataset.w][2] === st.ww)); ask(); };

  layout(); setWin(st.wl, st.ww);
  if (isTC && /abdomen/.test(m.id)) setWin(50, 350);

  slider.oninput = () => setPos(+slider.value);
  $('#sl-planes').onclick = e => { const b = e.target.closest('[data-p]'); if (!b) return; st.plane = b.dataset.p; $$('#sl-planes button').forEach(x => x.classList.toggle('on', x === b)); $('#sl-val').textContent = ''; layout(); ask(); };
  $('#sl-tools').onclick = e => { const b = e.target.closest('[data-t]'); if (!b) return; st.tool = b.dataset.t; $$('#sl-tools button').forEach(x => x.classList.toggle('on', x === b)); layout(); ask(); };
  $('#view').onclick = e => { const b = e.target.closest('[data-w]'); if (b) { const p = PRESETS[b.dataset.w]; setWin(p[1], p[2]); } };

  let drag = null;
  cv.onpointerdown = e => { cv.setPointerCapture(e.pointerId); drag = { x: e.clientX, y: e.clientY, k: st.pos[st.plane], wl: st.wl, ww: st.ww, moved: false }; };
  cv.onpointermove = e => {
    if (!drag) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (Math.abs(dx) + Math.abs(dy) > 6) drag.moved = true; if (!drag.moved) return;
    if (st.tool === 'scroll') setPos(drag.k - dy / 5);
    else { const f = isTC ? (drag.ww > 800 ? 4 : 1.5) : 8; setWin(Math.round(drag.wl + dy * f), Math.round(drag.ww + dx * f * 2)); }
  };
  cv.onpointerup = cv.onpointercancel = e => {
    if (drag && !drag.moved) {
      const r = cv.getBoundingClientRect(), g = G[st.plane];
      const u = Math.max(0, Math.min(g.w - 1, Math.floor((e.clientX - r.left) / r.width * g.w))), v = Math.max(0, Math.min(g.h - 1, Math.floor((e.clientY - r.top) / r.height * g.h)));
      const val = sample(u, v, st.pos[st.plane]);
      $('#sl-val').textContent = isTC ? `${val} UH · ${tissue(val)}` : `Señal ${val}`;
    }
    drag = null;
  };
  cv.onwheel = e => { e.preventDefault(); setPos(st.pos[st.plane] + (e.deltaY > 0 ? -1 : 1)); };
  const onResize = () => { if (!cv.isConnected) { window.removeEventListener('resize', onResize); return; } layout(); ask(); };
  window.addEventListener('resize', onResize);
}

const tissue = h => h < -900 ? 'aire' : h < -500 ? 'pulmón' : h < -30 ? 'grasa' : h < 15 ? 'líquido' : h < 90 ? 'partes blandas' : h < 250 ? 'realce o hueso esponjoso' : 'hueso o contraste denso';
