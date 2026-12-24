// Entrenamientos generados: reconocer incidencias (a partir de las fichas de Rx) y cálculo de técnica
import { esc, ic, $, data, images, S, save, touchDay, shuffle, imgSync } from './core.js';
import { optionsHtml, lock, explain } from './practice.js';
import { t, LOCALE } from './i18n.js';

S.drill ||= {};
const N = 10;
const num = (x, d = 1) => (Math.round(x * 10 ** d) / 10 ** d).toLocaleString(LOCALE, { maximumFractionDigits: d });
const pick = a => a[Math.floor(Math.random() * a.length)];

// Ronda de preguntas con corrección inmediata. Cada pregunta: { q, options, answer, explain, image?, href? }
// Todos los textos pasan por esc() y salen del contenido propio de la app.
function run(kind, title, make, { setTop, page }) {
  setTop(title, true);
  const set = make(); let k = 0, ok = 0; const marks = [];
  if (!set.length) return page('<p class="empty">Este entrenamiento todavía no está disponible.</p>');
  const draw = () => {
    const q = set[k];
    page(`<div class="prog">${set.map((_, i) => `<i class="${marks[i] === true ? 'r' : marks[i] === false ? 'w' : i === k ? 'd' : ''}"></i>`).join('')}</div>
      <p class="tiny muted">Pregunta ${k + 1} de ${set.length}</p>
      <h2 class="h-lg" style="margin:6px 0 6px;line-height:1.35">${esc(q.q)}</h2>
      ${q.sub ? `<p class="lead" style="margin-bottom:6px">${esc(q.sub)}</p>` : ''}
      ${q.image && imgSync(q.image) ? `<div class="block"><button class="figure" data-view="${esc(q.image)}" data-blind="1" aria-label="Ampliar imagen"><img src="${esc(imgSync(q.image).file)}" alt="Imagen de la pregunta" style="max-height:300px"><span class="zoom">${ic('maximize')}</span></button></div>` : ''}
      <div id="opts">${optionsHtml(q.options)}</div><div id="fb"></div>`);
    $('#opts').onclick = e => {
      const b = e.target.closest('.q-opt'); if (!b || $('#opts').classList.contains('locked')) return;
      const good = +b.dataset.i === q.answer; marks[k] = good; if (good) ok++;
      const s = S.drill[kind] ||= { ok: 0, n: 0 }; s.n++; if (good) s.ok++; save(); touchDay();
      lock($('#opts'), +b.dataset.i, q.answer);
      $('#fb').insertAdjacentHTML('beforeend', explain(good, q.explain) + (q.href ? `<p style="margin-top:10px"><a class="chip" href="${esc(q.href)}">Abrir la ficha</a></p>` : '') + `<div class="sticky-b"><button class="btn block" id="nx">${k + 1 < set.length ? 'Siguiente' : 'Ver resultado'} ${ic('arrow-right')}</button></div>`);
      $('#nx').onclick = () => { k++; k < set.length ? draw() : end(); $('#view').scrollTop = 0; };
      $('#nx').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    };
  };
  const end = () => {
    const p = Math.round(ok / set.length * 100);
    page(`<div class="result"><div class="ring" style="--p:${p}"><div>${p}%</div></div><h2 class="h-lg">${ok} de ${set.length} correctas</h2><p class="lead" style="margin-top:4px">${p >= 90 ? 'Excelente. Esto ya lo tenés.' : p >= 70 ? 'Muy bien. Repasá las que fallaste.' : 'A repasar: probá otra ronda.'}</p></div>
      <div class="grid" style="grid-template-columns:1fr 1fr;margin-top:16px"><a class="btn ghost" href="#/practica">Volver</a><button class="btn" id="again">Otra ronda</button></div>`);
    $('#again').onclick = () => run(kind, title, make, { setTop, page });
  };
  draw();
}

// ---------- incidencias: reconocer la placa y ubicar el rayo central
export async function incidenciasQuiz(ctx) {
  const [rx] = await Promise.all([data('rx'), images()]);
  const pr = rx?.projections || [];
  const others = (p, key) => {
    const seen = new Set([p[key]]); const out = [];
    for (const x of [...shuffle(pr.filter(o => o.region === p.region)), ...shuffle(pr)]) { if (x[key] && !seen.has(x[key])) { seen.add(x[key]); out.push(x[key]); } if (out.length === 3) break; }
    return out;
  };
  const build = (p, key, q, extra) => { const opts = shuffle([p[key], ...others(p, key)]); return { q, ...extra, options: opts, answer: opts.indexOf(p[key]), explain: `${p.name}: ${p.centralRay || ''}`, href: '#/estudio/rx/' + p.id }; };
  const make = () => {
    const withImg = shuffle(pr.filter(p => p.image && imgSync(p.image))).slice(0, 5);
    const ray = shuffle(pr.filter(p => p.centralRay && !withImg.includes(p))).slice(0, N - withImg.length);
    return shuffle([...withImg.map(p => build(p, 'name', t('¿Qué incidencia es esta?'), { image: p.image })), ...ray.map(p => build(p, 'centralRay', t('¿Dónde va el rayo central?'), { sub: p.name }))]);
  };
  run('inc', 'Incidencias', make, ctx);
}

// ---------- cálculo de técnica: las mismas reglas que las calculadoras, con números al azar
const GEN = [
  () => { const kv = pick([60, 70, 80, 90, 100]), m = pick([8, 10, 16, 20, 32, 40]); const a = (k, x) => `${num(k, 0)} kV · ${num(x)} mAs`;
    return { q: t('Técnica de {0} kV y {1} mAs. Subís el kV un 15 % y querés mantener la exposición del receptor. ¿Qué técnica queda?', kv, m), ok: a(kv * 1.15, m / 2), bad: [a(kv * 1.15, m * 2), a(kv + 15, m / 2), a(kv * 1.15, m), a(kv * 0.85, m / 2)], explain: t('Un 15 % más de kV equivale a duplicar la exposición: para mantenerla, el mAs baja a la mitad. El kV nuevo es {0} × 1,15.', kv), href: '#/mas/tool/kv15' }; },
  () => { const kv = pick([70, 80, 90, 100, 110]), m = pick([4, 5, 8, 10, 16, 20]); const a = (k, x) => `${num(k, 0)} kV · ${num(x)} mAs`;
    return { q: t('Técnica de {0} kV y {1} mAs. Bajás el kV un 15 % para ganar contraste y querés mantener la exposición del receptor. ¿Qué técnica queda?', kv, m), ok: a(kv * 0.85, m * 2), bad: [a(kv * 0.85, m / 2), a(kv - 15, m * 2), a(kv * 0.85, m), a(kv * 1.15, m * 2)], explain: t('Un 15 % menos de kV reduce la exposición a la mitad: para mantenerla, el mAs se duplica. El kV nuevo es {0} × 0,85.', kv), href: '#/mas/tool/kv15' }; },
  () => { const m = pick([5, 10, 20, 40]), [d1, d2] = pick([[100, 180], [100, 200], [180, 100], [100, 150], [200, 100], [100, 120]]); const a = x => `${num(x)} mAs`; const r = (d2 / d1) ** 2;
    return { q: t('Con {0} mAs a {1} cm la placa sale bien. Tenés que hacerla a {2} cm. ¿Qué mAs mantiene la misma exposición?', m, d1, d2), ok: a(m * r), bad: [a(m * d2 / d1), a(m / r), a(m * d1 / d2), a(m * r * 2)], explain: t('El mAs cambia con el cuadrado de la relación de distancias: mAs₂ = mAs₁ × (d₂/d₁)². El factor acá es {0}.', num(r, 2)), href: '#/mas/tool/masdist' }; },
  () => { const i = pick([80, 100, 200, 400]), d = pick([2, 3, 4, 0.5]); const a = x => `${num(x, 2)} µSv/h`;
    return { q: t('A 1 m de la fuente la tasa de dosis es de {0} µSv/h. ¿Cuánto es a {1} m?', i, num(d)), ok: a(i / d ** 2), bad: [a(i / d), a(i * d ** 2), a(i * d), a(i / d ** 3)], explain: t('La intensidad cae con el cuadrado de la distancia: I₂ = I₁ × (d₁/d₂)². El factor acá es {0}.', num(1 / d ** 2, 3)), href: '#/mas/tool/inverso' }; },
  () => { const ma = pick([100, 200, 320, 400, 500]), ms = pick([10, 20, 50, 100, 200]); const a = x => `${num(x, 2)} mAs`; const r = ma * ms / 1000;
    return { q: t('Exponés con {0} mA durante {1} ms. ¿Cuántos mAs son?', ma, ms), ok: a(r), bad: [a(r * 10), a(r / 10), a(r * 2), a(r / 2)], explain: t('mAs = mA × tiempo en segundos. Acá el tiempo es de {0} s.', num(ms / 1000, 3)), href: '#/mas/tool/mas' }; },
  () => { const ma = pick([100, 200, 400, 500]), m = pick([5, 10, 20, 40]); const a = x => `${num(x, 0)} ms`; const r = m / ma * 1000;
    return { q: t('Necesitás {0} mAs y elegís {1} mA. ¿Qué tiempo de exposición corresponde?', m, ma), ok: a(r), bad: [a(r * 10), a(r / 10), a(r * 2), a(r / 2)], explain: t('Tiempo = mAs ÷ mA. El resultado sale en segundos: multiplicalo por 1000 para pasarlo a milisegundos.'), href: '#/mas/tool/mas' }; },
  () => { const [dfp, dor] = pick([[100, 20], [100, 50], [180, 30], [120, 20], [100, 10], [150, 30]]); const a = x => `× ${num(x, 2)}`; const r = dfp / (dfp - dor);
    return { q: t('DFP de {0} cm y el objeto está a {1} cm del receptor. ¿Cuál es el factor de magnificación?', dfp, dor), ok: a(r), bad: [a(dfp / dor), a((dfp - dor) / dfp), a(r + 0.3), a(r + 0.6)], explain: t('Magnificación = DFP ÷ distancia foco-objeto. La distancia foco-objeto es la DFP menos la distancia objeto-receptor: acá, {0} cm.', dfp - dor), href: '#/mas/tool/magn' }; },
];
export async function calculoQuiz(ctx) {
  const make = () => shuffle([...GEN, ...shuffle(GEN).slice(0, N - GEN.length)]).map(g => {
    const x = g(); const bad = [...new Set(x.bad)].filter(b => b !== x.ok).slice(0, 3); const options = shuffle([x.ok, ...bad]);
    return { q: x.q, options, answer: options.indexOf(x.ok), explain: x.explain, href: x.href };
  });
  run('calc', 'Cálculo de técnica', make, ctx);
}
