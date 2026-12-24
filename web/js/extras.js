// Tarjetas de repaso espaciado, cuaderno personal, simulador de exposición, buscador y copia de seguridad
import { esc, ic, $, $$, norm, data, images, S, save, touchDay, today, row, toast, shuffle } from './core.js';
import { toolList } from './tools.js';
import { LOCALE } from './i18n.js';

S.fc ||= {}; S.notes ||= {}; S.fav ||= {};

// ===================== TARJETAS (repaso espaciado, sistema de cajas)
const GAP = [0, 1, 3, 7, 16, 35];           // días hasta el próximo repaso según la caja
const DECKS = [
  ['rayo', 'Rayo central', 'Dónde se centra cada incidencia'],
  ['tecnica', 'Técnica de cada incidencia', 'DFP, kV, mAs, respiración y receptor'],
  ['criterios', 'Criterios de calidad', 'Qué tiene que mostrar una placa bien hecha'],
  ['mamo', 'Mamografía', 'Para qué sirve cada proyección'],
  ['glosario', 'Glosario', 'Términos y abreviaturas'],
];
const li = a => `<ul class="bul">${a.map(x => `<li>${esc(x)}</li>`).join('')}</ul>`;
const p = t => `<p>${esc(t)}</p>`;
async function deckCards(deck) {
  if (deck === 'glosario') { const d = await data('glossary'); return (d?.terms || []).map(t => ({ id: 'glosario:' + norm(t.term), f: t.term, q: '¿Qué significa?', b: p(t.def) })); }
  if (deck === 'mamo') { const d = await data('mamo'); return (d?.projections || []).map(x => ({ id: 'mamo:' + x.id, f: `${x.abbr ? x.abbr + ' · ' : ''}${x.name}`, q: '¿Para qué sirve esta proyección?', b: p(x.purpose), href: '#/estudio/mamografia/p/' + x.id })); }
  const d = await data('rx'); const pr = d?.projections || [];
  if (deck === 'rayo') return pr.filter(x => x.centralRay).map(x => ({ id: 'rayo:' + x.id, f: x.name, q: '¿Dónde va el rayo central?', b: p(x.centralRay), href: '#/estudio/rx/' + x.id }));
  if (deck === 'tecnica') return pr.map(x => ({ id: 'tecnica:' + x.id, f: x.name, q: 'DFP, kV, mAs y respiración', b: `<dl class="kv">${[['DFP', x.dfp], ['kV', x.kv], ['mAs', x.mas], ['Respiración', x.respiration], ['Receptor', x.receptor]].filter(y => y[1]).map(([k, v], i) => `<div class="${i > 2 ? 'full' : ''}"><dt>${k}</dt><dd>${esc(v)}</dd></div>`).join('')}</dl>`, href: '#/estudio/rx/' + x.id }));
  if (deck === 'criterios') return pr.filter(x => x.criteria?.length).map(x => ({ id: 'criterios:' + x.id, f: x.name, q: '¿Qué criterios de calidad tiene que cumplir?', b: li(x.criteria), href: '#/estudio/rx/' + x.id }));
  return [];
}
const due = c => { const s = S.fc[c.id]; return s && s.d <= today(); };
const addDays = n => { const d = new Date(); d.setDate(d.getDate() + n); return d.toISOString().slice(0, 10); };
export async function cardsDue() { let n = 0; for (const [k] of DECKS) n += (await deckCards(k)).filter(due).length; return n; }

export async function cardsHub({ setTop, page, head }) {
  setTop('Tarjetas', true);
  const rows = [];
  for (const [k, name, sub] of DECKS) {
    const cs = await deckCards(k); if (!cs.length) continue;
    const pend = cs.filter(due).length, nuevas = cs.filter(c => !S.fc[c.id]).length, dom = cs.filter(c => (S.fc[c.id]?.b || 0) >= 4).length;
    rows.push(`<a class="row" href="#/practica/tarjetas/${k}"><span class="rt"><b>${esc(name)}</b><span>${esc(sub)}</span><span style="margin-top:3px">${pend} para hoy · ${nuevas} nuevas · ${dom}/${cs.length} dominadas</span><span class="bar" style="margin-top:6px"><i style="width:${dom / cs.length * 100}%"></i></span></span>${pend ? `<span class="badge acc">${pend}</span>` : ic('chevron-right', 'chev')}</a>`);
  }
  page(`${head('Práctica', 'Tarjetas de repaso', 'Mirás la pregunta, pensás la respuesta y das vuelta la tarjeta. Las que te cuestan vuelven pronto; las que sabés, cada vez más espaciadas.')}
    <section class="sec"><div class="rows">${rows.join('')}</div></section>
    <section class="sec"><div class="note">${ic('info')}<span>Cada sesión trae hasta 15 tarjetas: primero las que tocan hoy, después algunas nuevas. Con cinco minutos por día alcanza.</span></div></section>`);
}

export async function cardsSession(deck, { setTop, page }) {
  const meta = DECKS.find(d => d[0] === deck); setTop(meta ? meta[1] : 'Tarjetas', true);
  const all = await deckCards(deck);
  const pend = all.filter(due).sort((a, b) => S.fc[a.id].d < S.fc[b.id].d ? -1 : 1);
  const queue = [...pend.slice(0, 15), ...shuffle(all.filter(c => !S.fc[c.id])).slice(0, Math.max(0, Math.min(10, 15 - pend.length)))];
  if (!queue.length) return page(`<p class="empty">No hay tarjetas para hoy en este mazo. Volvé mañana.</p><a class="btn ghost block" href="#/practica/tarjetas">Ver los otros mazos</a>`);
  const total = queue.length; let done = 0, ok = 0, again = 0;
  const draw = () => {
    const c = queue[0];
    if (!c) return page(`<div class="card" style="text-align:center;padding:26px 16px"><p class="eyebrow">Sesión terminada</p><h2 class="h-xl" style="margin:6px 0">${ok} de ${total} sabidas</h2><p class="lead">${again ? `Repetiste ${again} hasta que salieron.` : 'Ninguna para repetir.'} Las próximas aparecen solas el día que toca.</p></div>
      <div class="grid" style="grid-template-columns:1fr 1fr;margin-top:14px"><a class="btn ghost" href="#/practica/tarjetas">Mazos</a><button class="btn" id="otra">Otra sesión</button></div>`), ($('#otra').onclick = () => cardsSession(deck, { setTop, page }));
    page(`<div class="bar" style="margin-bottom:12px"><i style="width:${done / total * 100}%"></i></div>
      <p class="tiny muted">Tarjeta ${Math.min(done + 1, total)} de ${total}${S.fc[c.id] ? '' : ' · nueva'}</p>
      <button class="fcard" id="fc"><span class="eyebrow">${esc(c.q)}</span><b>${esc(c.f)}</b><span class="tiny muted fc-tap">Tocá para ver la respuesta</span></button>
      <div id="fb" hidden><div class="card fc-back">${c.b}</div>
        ${c.href ? `<a class="tiny" style="display:inline-block;margin:8px 2px 0;color:var(--accent);font-weight:600" href="${c.href}">Abrir la ficha completa</a>` : ''}
        <div class="fc-rate"><button class="btn ghost" data-r="0">Otra vez</button><button class="btn ghost" data-r="1">Con esfuerzo</button><button class="btn" data-r="2">La sabía</button></div></div>`);
    $('#fc').onclick = () => { $('#fb').hidden = false; $('#fc').classList.add('open'); };
    $('#fb').onclick = e => {
      const b = e.target.closest('[data-r]'); if (!b) return; const r = +b.dataset.r, s = S.fc[c.id] || { b: 0 };
      queue.shift();
      if (r === 0) { S.fc[c.id] = { b: 0, d: today() }; queue.push(c); again++; }
      else { const box = r === 2 ? Math.min(5, s.b + 1) : Math.max(1, s.b); S.fc[c.id] = { b: box, d: addDays(GAP[box]) }; done++; if (r === 2) ok++; }
      save(); touchDay(); draw();
    };
  };
  draw();
}

// ===================== CUADERNO (favoritas, técnica propia y notas por incidencia)
export function noteBlock(id) {
  const n = S.notes[id] || {}, fav = !!S.fav[id];
  const inp = (k, label, ph) => `<label class="field"><span>${label}</span><input data-n="${k}" inputmode="decimal" value="${esc(n[k] || '')}" placeholder="${ph}"></label>`;
  return `<section class="block" id="nb"><h3>${ic('notebook')}Mi cuaderno</h3>
    <button class="btn ghost block sm" id="nb-fav" aria-pressed="${fav}">${ic('star')}<span>${fav ? 'Guardada en mis incidencias' : 'Guardar en mis incidencias'}</span></button>
    <div class="f3" style="margin-top:10px">${inp('kv', 'Mi kV', 'kV')}${inp('mas', 'Mi mAs', 'mAs')}${inp('dfp', 'Mi DFP', 'cm')}</div>
    <label class="field"><span>Mis notas</span><textarea data-n="t" rows="3" placeholder="Cómo se hace en tu servicio, equipo, trucos…">${esc(n.t || '')}</textarea></label>
    <p class="tiny muted">Se guarda solo, en tu teléfono. Lo encontrás todo junto en Más → Mi cuaderno.</p></section>`;
}
export function bindNote(id) {
  const box = $('#nb'); if (!box) return;
  box.addEventListener('input', e => {
    const k = e.target.dataset.n; if (!k) return; const n = S.notes[id] || {};
    const v = e.target.value.trim(); if (v) n[k] = e.target.value; else delete n[k];
    if (Object.keys(n).length) S.notes[id] = n; else delete S.notes[id]; save();
  });
  $('#nb-fav').onclick = () => {
    if (S.fav[id]) delete S.fav[id]; else S.fav[id] = 1; save();
    const b = $('#nb-fav'); b.setAttribute('aria-pressed', !!S.fav[id]); $('span', b).textContent = S.fav[id] ? 'Guardada en mis incidencias' : 'Guardar en mis incidencias';
  };
}
export async function cuaderno({ setTop, page, head }) {
  setTop('Mi cuaderno', true);
  const pr = (await data('rx'))?.projections || [];
  const favs = pr.filter(x => S.fav[x.id]), tec = pr.filter(x => { const n = S.notes[x.id]; return n && (n.kv || n.mas || n.dfp); }), notas = pr.filter(x => S.notes[x.id]?.t);
  page(`${head('Más', 'Mi cuaderno', 'Tus incidencias guardadas, la técnica que usás en tu servicio y tus notas. Se cargan desde la ficha de cada incidencia.')}
    <section class="sec"><div class="sec-h"><h3 class="h-md">Mis incidencias</h3><span class="tiny muted">${favs.length}</span></div>
      ${favs.length ? `<div class="rows">${favs.map(x => row('#/estudio/rx/' + x.id, x.name, x.centralRay)).join('')}</div>` : '<p class="small muted">Todavía no guardaste ninguna. Abrí una incidencia y tocá «Guardar en mis incidencias»: sirve para armar tu rutina del día.</p>'}</section>
    <section class="sec"><div class="sec-h"><h3 class="h-md">Mi tabla de técnicas</h3><span class="tiny muted">${tec.length}</span></div>
      ${tec.length ? `<div class="card tight"><table class="table"><thead><tr><th>Incidencia</th><th>kV</th><th>mAs</th><th>DFP</th></tr></thead><tbody>${tec.map(x => { const n = S.notes[x.id]; return `<tr><td><a href="#/estudio/rx/${x.id}" style="color:var(--accent);font-weight:600">${esc(x.name)}</a></td><td class="num">${esc(n.kv || '—')}</td><td class="num">${esc(n.mas || '—')}</td><td class="num">${esc(n.dfp || '—')}</td></tr>`; }).join('')}</tbody></table></div>` : '<p class="small muted">Anotá el kV, el mAs y la distancia que usás con tu equipo en cada incidencia y acá se arma tu tabla.</p>'}</section>
    <section class="sec"><div class="sec-h"><h3 class="h-md">Mis notas</h3><span class="tiny muted">${notas.length}</span></div>
      ${notas.length ? `<div class="rows">${notas.map(x => row('#/estudio/rx/' + x.id, x.name, S.notes[x.id].t)).join('')}</div>` : '<p class="small muted">Sin notas por ahora.</p>'}</section>
    <section class="sec"><a class="btn ghost block" href="#/estudio/rx">${ic('scan')}Ir a las incidencias</a></section>`);
}

// ===================== COPIA DE SEGURIDAD
export function backup({ setTop, page, head }) {
  setTop('Copia de seguridad', true);
  page(`${head('Más', 'Copia de seguridad', 'Tu avance vive solo en este teléfono. Guardá una copia cada tanto, o usala para pasar todo a otro dispositivo.')}
    <section class="sec"><div class="card"><h3 class="h-md">Guardar una copia</h3><p class="small muted" style="margin:6px 0 12px">Descarga un archivo con tus preguntas, casos, tarjetas, racha y cuaderno.</p><button class="btn block" id="bk-out">Descargar copia</button></div></section>
    <section class="sec"><div class="card"><h3 class="h-md">Recuperar una copia</h3><p class="small muted" style="margin:6px 0 12px">Reemplaza el avance de este teléfono por el del archivo que elijas.</p><label class="btn ghost block" style="cursor:pointer">Elegir archivo<input id="bk-in" type="file" accept="application/json,.json" hidden></label></div></section>`);
  $('#bk-out').onclick = () => {
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(S)], { type: 'application/json' }));
    a.download = `placa-copia-${today()}.json`; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); toast('Copia descargada');
  };
  $('#bk-in').onchange = async e => {
    const f = e.target.files[0]; if (!f) return;
    try {
      const d = JSON.parse(await f.text());
      if (!d || typeof d !== 'object' || d.v !== 1 || typeof d.q !== 'object') throw 0;
      if (!confirm('¿Reemplazar el avance de este teléfono por el de la copia?')) return;
      for (const k of Object.keys(S)) delete S[k]; Object.assign(S, d); save(); toast('Copia recuperada'); setTimeout(() => location.reload(), 700);
    } catch { toast('Ese archivo no es una copia de Placa'); }
  };
}

// ===================== SIMULADOR DE EXPOSICIÓN
const REF = { torax: { kv: 120, mas: 3, d: 180, g: 1 }, msup: { kv: 55, mas: 3, d: 100, g: 0 }, minf: { kv: 62, mas: 5, d: 100, g: 0 }, pelvis: { kv: 75, mas: 20, d: 100, g: 1 }, columna: { kv: 75, mas: 16, d: 150, g: 1 }, abdomen: { kv: 75, mas: 25, d: 100, g: 1 } };
const SIM = { 'rx-torax-pa-normal': 'Tórax PA', 'rx-mano-pa-normal': 'Mano PA', 'rx-rodilla-ap-normal': 'Rodilla AP', 'rx-pelvis-ap-normal': 'Pelvis AP', 'rx-cervical-lat-normal': 'Cervical lateral' };
const num = (n, d = 1) => n.toLocaleString(LOCALE, { maximumFractionDigits: d });
export async function simulador({ setTop, page, head }, pick) {
  setTop('Simulador', true);
  const im = await images(); const list = Object.keys(SIM).map(id => im[id]).filter(Boolean);
  if (!list.length) return page('<p class="empty">El simulador todavía no está disponible.</p>');
  const img = im[pick] || list[0], ref = REF[img.region] || { kv: 70, mas: 10, d: 100, g: 1 };
  page(`${head('Herramienta', 'Simulador de exposición', 'Cambiá la técnica y mirá qué le pasa a la imagen, al indicador de exposición y a la dosis.')}
    <div class="chips" style="margin-top:12px">${list.map(i => `<button class="chip ${i.id === img.id ? 'on' : ''}" data-chip="${i.id}">${esc(SIM[i.id])}</button>`).join('')}</div>
    <div class="sim-img"><canvas id="sc"></canvas><span class="badge" id="sdi"></span></div>
    <div class="out" style="margin-top:10px"><b id="so1">—</b><span id="so2"></span></div>
    <section class="sec"><div class="card">
      <label class="sl"><span>kV <b id="lkv"></b></span><input id="kv" type="range" min="40" max="140" step="1"></label>
      <label class="sl"><span>mAs <b id="lmas"></b></span><input id="mas" type="range" min="-10" max="20" step="1"></label>
      <label class="sl"><span>Distancia foco-receptor <b id="ld"></b></span><input id="d" type="range" min="80" max="200" step="5"></label>
      <div class="chips" style="padding-bottom:2px;margin-top:6px"><button class="chip" id="g">Parrilla</button><button class="chip" id="rst">Técnica de referencia</button><button class="chip" id="r15">Regla del 15 %</button></div>
    </div></section>
    <section class="sec"><div class="note">${ic('info')}<span>Modelo simplificado para estudiar: regla del 15 % para el kV, ley del inverso del cuadrado para la distancia y factor de parrilla ≈ 4. En digital el brillo se corrige solo: lo que delata la técnica es el ruido, el contraste y el indicador de exposición.</span></div></section>
    <p class="credit" style="margin-top:8px">${esc(img.author || '')} · ${esc(img.license || '')} · Wikimedia Commons</p>`);
  const cv = $('#sc'), cx = cv.getContext('2d', { willReadFrequently: true });
  const el = new Image(); el.src = img.file; await el.decode().catch(() => {});
  const W = 340, H = Math.round(W * img.h / img.w); cv.width = W; cv.height = H; cx.drawImage(el, 0, 0, W, H);
  let base; try { base = cx.getImageData(0, 0, W, H); } catch { return; }
  const g0 = new Float32Array(W * H), nz = new Float32Array(W * H); let mean = 0;
  for (let i = 0; i < W * H; i++) { g0[i] = (base.data[i * 4] + base.data[i * 4 + 1] + base.data[i * 4 + 2]) / 765; mean += g0[i]; nz[i] = Math.random() + Math.random() + Math.random() - 1.5; }
  mean /= W * H;
  const m0 = Math.round(Math.log2(ref.mas) * 4), mas0 = 2 ** (m0 / 4); const st = { ...ref, m: m0 }; const out = cx.createImageData(W, H);
  const masOf = m => 2 ** (m / 4);
  const draw = () => {
    const mas = masOf(st.m);
    const E = mas / mas0 * 2 ** ((st.kv - ref.kv) / (0.15 * ref.kv)) * (ref.d / st.d) ** 2 * (st.g === ref.g ? 1 : st.g ? 0.25 : 4);
    const di = 10 * Math.log10(E), dose = mas / mas0 * (st.kv / ref.kv) ** 2 * (ref.d / st.d) ** 2;
    const con = Math.min(1.5, (ref.kv / st.kv) ** 1.3) * (st.g === ref.g ? 1 : st.g ? 1.12 : 0.55);
    const sig = E < 1 ? Math.min(.6, .085 * (1 / Math.sqrt(E) - 1)) : 0, burn = E > 3 ? Math.min(.75, (Math.log2(E) - 1.58) * .16) : 0;
    const o = out.data;
    for (let i = 0; i < W * H; i++) {
      let v = mean + (g0[i] - mean) * con; if (burn) v = (v - burn) / (1 - burn * .75); if (sig) v += nz[i] * sig * 1.6;
      const c = v <= 0 ? 0 : v >= 1 ? 255 : v * 255; o[i * 4] = o[i * 4 + 1] = o[i * 4 + 2] = c; o[i * 4 + 3] = 255;
    }
    cx.putImageData(out, 0, 0);
    $('#kv').value = st.kv; $('#mas').value = st.m; $('#d').value = st.d; $('#lkv').textContent = st.kv; $('#lmas').textContent = num(mas, mas < 10 ? 1 : 0); $('#ld').textContent = st.d + ' cm';
    $('#g').classList.toggle('on', !!st.g); $('#g').textContent = st.g ? 'Con parrilla' : 'Sin parrilla';
    const lvl = Math.abs(di) <= 1 ? 'ok' : Math.abs(di) <= 3 ? 'amber' : 'bad';
    const b = $('#sdi'); b.className = 'badge ' + lvl; b.textContent = `ID ${di > 0 ? '+' : ''}${num(di)}`;
    $('#so1').textContent = lvl === 'ok' ? 'Exposición correcta' : di < 0 ? (lvl === 'bad' ? 'Muy subexpuesta: se repite' : 'Subexpuesta: aparece ruido') : (lvl === 'bad' ? 'Muy sobreexpuesta' : 'Sobreexpuesta: dosis de más');
    const extra = st.g !== ref.g ? (st.g ? ' Con parrilla hay que subir el mAs unas 4 veces.' : ' Sin parrilla la radiación dispersa lava el contraste.') : di > 1 ? ' La imagen se ve bien igual: por eso hay que mirar el indicador.' : st.kv > ref.kv * 1.12 ? ' Más kV: menos contraste y menos dosis a igual exposición.' : st.kv < ref.kv * .9 ? ' Menos kV: más contraste, pero más dosis para llegar a la misma exposición.' : '';
    $('#so2').textContent = `Dosis al paciente × ${num(dose, 2)} respecto de la referencia (${ref.kv} kV · ${num(ref.mas)} mAs · ${ref.d} cm).${extra}`;
  };
  $('#kv').oninput = e => { st.kv = +e.target.value; draw(); };
  $('#mas').oninput = e => { st.m = +e.target.value; draw(); };
  $('#d').oninput = e => { st.d = +e.target.value; draw(); };
  $('#g').onclick = () => { st.g = st.g ? 0 : 1; draw(); };
  $('#rst').onclick = () => { Object.assign(st, ref, { m: m0 }); draw(); };
  $('#r15').onclick = () => { st.kv = Math.min(140, Math.round(st.kv * 1.15)); st.m = Math.max(-10, st.m - 4); draw(); toast('+15 % de kV y la mitad de mAs'); };
  $$('[data-chip]').forEach(c => c.onclick = () => simulador({ setTop, page, head }, c.dataset.chip));
  draw();
}

// ===================== BUSCADOR
let INDEX = null;
async function buildIndex() {
  if (INDEX) return INDEX;
  const [rx, tc, rm, mamo, gl, cs, secs, names] = await Promise.all(['rx', 'tc', 'rm', 'mamo', 'glossary', 'cases', 'sections', 'names_es'].map(data));
  const I = []; const add = (g, t, s, h, extra = '') => I.push({ g, t, s, h, k: norm(t + ' ' + extra) });
  for (const x of rx?.projections || []) add('Incidencias', x.name, x.centralRay, '#/estudio/rx/' + x.id, x.aka || '');
  for (const x of tc?.protocols || []) add('Tomografía', x.name, (x.indications || []).join(' · '), '#/estudio/tc/p/' + x.id);
  for (const x of rm?.protocols || []) add('Resonancia', x.name, (x.indications || []).join(' · '), '#/estudio/rm/p/' + x.id);
  for (const x of mamo?.projections || []) add('Mamografía', `${x.abbr ? x.abbr + ' · ' : ''}${x.name}`, x.purpose, '#/estudio/mamografia/p/' + x.id);
  for (const s of secs?.sections || []) {
    add('Secciones', s.title, s.sub || '', '#/estudio/s/' + s.id);
    const d = await data('sec_' + s.id);
    for (const t of d?.tabs || []) if (t.type === 'studies') for (const x of t.items || []) add(s.title, x.name, x.aka || x.purpose || '', `#/estudio/s/${s.id}/e/${x.id}`, x.aka || '');
  }
  for (const x of cs?.cases || []) add('Casos prácticos', x.title, x.context, '#/practica/caso/' + x.id);
  for (const x of toolList()) add('Herramientas', x.name, x.sub, x.href);
  for (const x of gl?.terms || []) add('Glosario', x.term, x.def, '');
  for (const [id, n] of Object.entries(names || {})) add('Atlas 3D', n, 'Ver la estructura en el modelo', '#/atlas?s=' + id);
  return (INDEX = I);
}
let lastQ = '';
export async function buscar({ setTop, page, head }) {
  setTop('Buscar', true);
  page(`<label class="search">${ic('search')}<input id="bq" type="search" placeholder="Incidencia, protocolo, término, estructura…" value="${esc(lastQ)}" autocomplete="off"></label><div id="br" style="margin-top:6px"></div>`);
  const I = await buildIndex(); const box = $('#br'); if (!box) return;
  const draw = q => {
    lastQ = q; const w = norm(q).split(/\s+/).filter(Boolean);
    if (!w.length || norm(q).length < 2) { box.innerHTML = `<p class="empty">Buscá en toda la app: ${I.length} fichas, casos, términos y estructuras.</p>`; return; }
    const by = {}; let n = 0;
    for (const x of I) if (w.every(t => x.k.includes(t))) { (by[x.g] ||= []).push(x); n++; }
    box.innerHTML = n ? Object.entries(by).map(([g, l]) => `<p class="eyebrow" style="margin:16px 0 8px">${esc(g)} · ${l.length}</p><div class="rows">${l.slice(0, 12).map(x => x.h ? row(x.h, x.t, x.s) : `<div class="row" style="display:block"><b style="font-size:0.9062rem;font-weight:700">${esc(x.t)}</b><p class="small muted" style="margin-top:2px">${esc(x.s)}</p></div>`).join('')}</div>`).join('') : '<p class="empty">Sin resultados. Probá con otra palabra.</p>';
  };
  const inp = $('#bq'); inp.oninput = () => draw(inp.value); draw(lastQ); if (!lastQ) inp.focus();
}
