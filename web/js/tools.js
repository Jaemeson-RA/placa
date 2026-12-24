// Calculadoras de técnica
import { esc, ic, $, $$, data } from './core.js';
import { LOCALE } from './i18n.js';

const fmt = (n, d = 1) => Number.isFinite(n) ? n.toLocaleString(LOCALE, { maximumFractionDigits: d, minimumFractionDigits: 0 }) : '—';
const f = (id, label, val, attrs = '') => `<label class="field"><span>${esc(label)}</span><input id="${id}" type="number" inputmode="decimal" value="${val}" ${attrs}></label>`;
const v = id => parseFloat(String($('#' + id).value).replace(',', '.'));

const TOOLS = {
  inverso: {
    name: 'Inverso del cuadrado', sub: 'Intensidad o dosis al cambiar la distancia', icon: 'ruler',
    intro: 'La intensidad del haz es inversamente proporcional al cuadrado de la distancia a la fuente: al duplicar la distancia, la intensidad cae a la cuarta parte.',
    form: () => `<div class="f2">${f('i1', 'Intensidad inicial (I₁)', 100)}${f('d1', 'Distancia inicial (cm)', 100)}</div>${f('d2', 'Distancia nueva (cm)', 200)}`,
    calc: () => { const r = v('i1') * (v('d1') / v('d2')) ** 2; return [`I₂ = ${fmt(r, 2)}`, `${fmt(r / v('i1') * 100, 1)} % de la intensidad inicial · I₂ = I₁ × (d₁/d₂)²`]; },
  },
  masdist: {
    name: 'mAs según la DFP', sub: 'Mantener la exposición al cambiar la distancia', icon: 'move-3d',
    intro: 'Para conservar la misma exposición en el receptor cuando cambia la distancia foco-película, el mAs se ajusta con el cuadrado de la relación de distancias.',
    form: () => `${f('m1', 'mAs original', 10)}<div class="f2">${f('d1', 'DFP original (cm)', 100)}${f('d2', 'DFP nueva (cm)', 180)}</div>`,
    calc: () => { const r = v('m1') * (v('d2') / v('d1')) ** 2; return [`${fmt(r, 1)} mAs`, 'mAs₂ = mAs₁ × (d₂/d₁)²']; },
  },
  kv15: {
    name: 'Regla del 15 %', sub: 'Compensar kV y mAs', icon: 'zap',
    intro: 'Aumentar el kV un 15 % duplica aproximadamente la exposición en el receptor: para mantenerla, se baja el mAs a la mitad. Sirve para reducir dosis o tiempo de exposición; el contraste de la imagen disminuye al subir el kV.',
    form: () => `<div class="f2">${f('kv', 'kV actual', 70)}${f('ms', 'mAs actual', 20)}</div><label class="field"><span>Cambio</span><select id="dir"><option value="1">Subir kV 15 % y bajar mAs a la mitad</option><option value="-1">Bajar kV 15 % y duplicar mAs</option></select></label>`,
    calc: () => { const up = $('#dir').value === '1'; return [`${fmt(v('kv') * (up ? 1.15 : 0.85), 0)} kV · ${fmt(v('ms') * (up ? 0.5 : 2), 1)} mAs`, up ? 'Menos dosis al paciente y menos contraste' : 'Más contraste y más dosis al paciente']; },
  },
  mas: {
    name: 'mA × tiempo', sub: 'mAs, mA y tiempo de exposición', icon: 'timer',
    intro: 'El mAs es el producto de la corriente del tubo por el tiempo. A igual mAs, un tiempo más corto reduce la borrosidad por movimiento.',
    form: () => `<div class="f2">${f('ma', 'mA', 200)}${f('t', 'Tiempo (ms)', 50)}</div>${f('target', 'mAs deseado (opcional)', '')}`,
    calc: () => { const m = v('ma') * v('t') / 1000; const tg = v('target'); return [`${fmt(m, 2)} mAs`, Number.isFinite(tg) && tg > 0 ? `Para ${fmt(tg, 1)} mAs con ${fmt(v('ma'), 0)} mA: ${fmt(tg / v('ma') * 1000, 0)} ms` : 'mAs = mA × s']; },
  },
  magn: {
    name: 'Magnificación', sub: 'Factor de aumento y tamaño real', icon: 'maximize',
    intro: 'El factor de magnificación es la distancia foco-película dividida por la distancia foco-objeto. Se reduce alejando el tubo o acercando la zona de interés al receptor.',
    form: () => `<div class="f2">${f('dfp', 'DFP (cm)', 100)}${f('dop', 'Distancia objeto-receptor (cm)', 15)}</div>${f('med', 'Tamaño medido en la imagen (mm, opcional)', '')}`,
    calc: () => { const m = v('dfp') / (v('dfp') - v('dop')); const md = v('med'); return [`× ${fmt(m, 2)}`, Number.isFinite(md) && md > 0 ? `Tamaño real ≈ ${fmt(md / m, 1)} mm` : `La imagen se ve un ${fmt((m - 1) * 100, 0)} % más grande que el objeto`]; },
  },
  tfg: {
    name: 'TFGe (CKD-EPI 2021)', sub: 'Función renal antes del contraste', icon: 'droplet',
    intro: 'Tasa de filtrado glomerular estimada a partir de la creatinina sérica, la edad y el sexo (ecuación CKD-EPI 2021, sin coeficiente de raza). La decisión de inyectar es siempre médica.',
    form: () => `<div class="f2">${f('cr', 'Creatinina (mg/dl)', 0.9, 'step="0.01"')}${f('age', 'Edad (años)', 50)}</div><label class="field"><span>Sexo</span><select id="sex"><option value="f">Mujer</option><option value="m">Varón</option></select></label>`,
    calc: () => {
      const fem = $('#sex').value === 'f', k = fem ? 0.7 : 0.9, a = fem ? -0.241 : -0.302, r = v('cr') / k;
      const g = 142 * Math.min(r, 1) ** a * Math.max(r, 1) ** -1.2 * 0.9938 ** v('age') * (fem ? 1.012 : 1);
      const msg = g >= 45 ? 'Sin riesgo aumentado por función renal en la mayoría de las guías' : g >= 30 ? 'Zona de precaución: avisar al médico antes de inyectar' : 'Riesgo aumentado: no inyectar sin indicación médica expresa';
      return [`${fmt(g, 0)} ml/min/1,73 m²`, msg];
    },
  },
  contraste: {
    name: 'Dosis de contraste', sub: 'Volumen por peso y tiempo de inyección', icon: 'syringe',
    intro: 'Cálculo orientativo del volumen según el peso. Respetá siempre el protocolo del servicio, la concentración del producto y la indicación médica.',
    form: () => `${f('kg', 'Peso (kg)', 70)}<label class="field"><span>Contraste</span><select id="tipo"><option value="1.5">Yodado · 1,5 ml/kg</option><option value="1.2">Yodado · 1,2 ml/kg</option><option value="2">Yodado · 2 ml/kg</option><option value="0.2">Gadolinio 0,5 M · 0,2 ml/kg</option><option value="0.1">Gadobutrol 1 M · 0,1 ml/kg</option></select></label><div class="f2">${f('max', 'Tope (ml)', 150)}${f('rate', 'Caudal (ml/s)', 3, 'step="0.1"')}</div>`,
    calc: () => { const raw = v('kg') * parseFloat($('#tipo').value); const mx = v('max'); const vol = Number.isFinite(mx) && mx > 0 ? Math.min(raw, mx) : raw; return [`${fmt(vol, 1)} ml`, `Inyección en ≈ ${fmt(vol / v('rate'), 0)} s a ${fmt(v('rate'), 1)} ml/s${vol < raw ? ' · limitado por el tope' : ''}`]; },
  },
  ventana: { name: 'Ventana de TC', sub: 'Nivel y ancho sobre la escala Hounsfield', icon: 'contrast', custom: true },
};
const ORDER = ['kv15', 'masdist', 'inverso', 'mas', 'magn', 'ventana', 'tfg', 'contraste'];

export const toolList = () => [...ORDER.map(k => ({ name: TOOLS[k].name, sub: TOOLS[k].sub, href: '#/mas/tool/' + k })), { name: 'Simulador de exposición', sub: 'kV, mAs, distancia y parrilla', href: '#/mas/simulador' }];
export const toolsHub = () => `<div class="grid c2">${ORDER.map(k => `<a class="tile" href="#/mas/tool/${k}"><span class="tic">${ic(TOOLS[k].icon)}</span><b>${esc(TOOLS[k].name)}</b><span>${esc(TOOLS[k].sub)}</span></a>`).join('')}</div>`;

export async function toolView(id, { setTop, page, head }) {
  const t = TOOLS[id]; setTop(t ? t.name : 'Herramientas', true);
  if (!t) return page('<p class="empty">Herramienta no encontrada.</p>');
  if (t.custom) return ventana(page, head);
  page(`${head('Herramienta', t.name)}<p class="lead" style="margin-top:8px">${esc(t.intro)}</p>
    <section class="sec"><div class="card">${t.form()}<div class="out"><b id="o1">—</b><span id="o2"></span></div></div></section>
    <p class="tiny muted" style="margin-top:12px">Cálculo de apoyo para el estudio. Verificá siempre con el protocolo de tu servicio.</p>`);
  const run = () => { try { const [a, b] = t.calc(); $('#o1').textContent = /NaN|—|Infinity/.test(a) ? '—' : a; $('#o2').textContent = b; } catch { $('#o1').textContent = '—'; } };
  $$('#view input,#view select').forEach(e => e.addEventListener('input', run)); run();
}

async function ventana(page, head) {
  const tc = await data('tc');
  const wins = tc?.windows || [{ name: 'Cerebro', wl: 40, ww: 80 }, { name: 'Pulmón', wl: -600, ww: 1500 }, { name: 'Mediastino', wl: 40, ww: 400 }, { name: 'Hueso', wl: 500, ww: 2000 }];
  const MIN = -1100, MAX = 1600, pos = h => (Math.max(MIN, Math.min(MAX, h)) - MIN) / (MAX - MIN) * 100;
  const T = [['Aire', -1000], ['Pulmón', -800], ['Grasa', -100], ['Agua', 0], ['Partes blandas', 45], ['Sangre aguda', 70], ['Hueso esponjoso', 400], ['Hueso cortical', 1200]];
  page(`${head('Herramienta', 'Ventana de TC')}<p class="lead" style="margin-top:8px">El nivel (WL) es el centro de la ventana y el ancho (WW) el rango de unidades Hounsfield repartido entre negro y blanco. Todo lo que queda por debajo se ve negro; por encima, blanco.</p>
    <section class="sec"><div class="chips">${wins.map((w, i) => `<button class="chip ${i ? '' : 'on'}" data-w="${i}">${esc(w.name)}</button>`).join('')}</div>
    <div class="card"><div class="hu" id="hu"><div class="win" id="win"></div>${[-1000, -500, 0, 500, 1000, 1500].map(h => `<span class="tk" style="left:${pos(h)}%">${h}</span>`).join('')}</div>
      <label class="field"><span>Nivel (WL): <b id="lwl"></b> UH</span><input id="wl" type="range" min="-1000" max="1000" step="5"></label>
      <label class="field"><span>Ancho (WW): <b id="lww"></b> UH</span><input id="ww" type="range" min="20" max="3000" step="10"></label>
      <div class="out"><b id="o1"></b><span id="o2"></span></div>
      <div style="margin-top:12px" id="tis"></div></div></section>`);
  const draw = () => {
    const wl = +$('#wl').value, ww = +$('#ww').value, lo = wl - ww / 2, hi = wl + ww / 2;
    $('#lwl').textContent = wl; $('#lww').textContent = ww;
    $('#win').style.left = pos(lo) + '%'; $('#win').style.width = (pos(hi) - pos(lo)) + '%';
    $('#o1').textContent = `${Math.round(lo)} a ${Math.round(hi)} UH`;
    $('#o2').textContent = ww <= 150 ? 'Ventana estrecha: mucho contraste entre tejidos de densidad parecida' : ww >= 1200 ? 'Ventana ancha: se ven estructuras de densidades muy distintas, con menos contraste entre ellas' : 'Ventana intermedia';
    $('#tis').innerHTML = `<table class="table"><thead><tr><th>Tejido</th><th>UH</th><th>Se ve</th></tr></thead><tbody>${T.map(([n, h]) => { const g = Math.round(Math.max(0, Math.min(1, (h - lo) / (hi - lo))) * 255); return `<tr><td>${n}</td><td class="num">${h}</td><td><span style="display:inline-block;width:42px;height:18px;border-radius:5px;border:1px solid var(--line);background:rgb(${g},${g},${g});vertical-align:middle"></span> ${g === 0 ? 'negro' : g === 255 ? 'blanco' : 'gris'}</td></tr>`; }).join('')}</tbody></table>`;
  };
  const set = i => { $('#wl').value = wins[i].wl; $('#ww').value = wins[i].ww; $$('[data-w]').forEach(b => b.classList.toggle('on', +b.dataset.w === i)); draw(); };
  $('#view').onclick = e => { const b = e.target.closest('[data-w]'); if (b) set(+b.dataset.w); };
  $('#wl').oninput = $('#ww').oninput = () => { $$('[data-w]').forEach(b => b.classList.remove('on')); draw(); };
  set(0);
}
