// Casos prácticos, quiz y control de calidad
import { esc, ic, $, data, images, S, save, touchDay, shuffle, figure, imgSync, row, acc } from './core.js';

const CATS = { lectura: 'Lectura de imagen', tecnica: 'Técnica y calidad', seguridad: 'Seguridad', contraste: 'Contraste', paciente: 'Paciente' };
const MOD = { rx: 'Rx', tc: 'TC', rm: 'RM', mamo: 'Mamografía', fluoro: 'Quirófano', est: 'Contrastados', dmo: 'Densitometría', dental: 'Dental', ped: 'Pediatría', angio: 'Angiografía', mn: 'Medicina nuclear', rt: 'Radioterapia', general: 'General' };
const L = 'ABCDE';

// ---------- repaso espaciado de preguntas: un error vuelve al día siguiente; cada acierto la aleja más
const GAPQ = [0, 1, 3, 7, 16, 35], HOY = 12;
const mark = (q, good) => { const s = S.q[q.id] || { n: 0 }; S.q[q.id] = { ok: good, n: s.n + 1, d: Date.now(), b: good ? Math.min((s.b ?? (s.ok ? 3 : 0)) + 1, 5) : 0 }; };
const dueQ = q => { const s = S.q[q.id]; return !!s && s.d < new Date().setHours(0, 0, 0, 0) - (GAPQ[s.ok ? (s.b ?? 3) : 1] - 1) * 864e5; };
const todaySet = qs => {
  const dq = qs.filter(dueQ).sort((a, b) => (S.q[a.id].ok - S.q[b.id].ok) || (S.q[a.id].d - S.q[b.id].d));
  const fresh = shuffle(qs.filter(q => !S.q[q.id]));
  const nd = Math.min(dq.length, Math.max(8, HOY - fresh.length));
  return [...dq.slice(0, nd), ...fresh.slice(0, HOY - nd)];
};
// cuántas preguntas trae el repaso de hoy y cuántas de ellas son repaso (no nuevas)
export const reviewToday = qs => { const l = todaySet(qs || []); return { n: l.length, due: l.filter(q => S.q[q.id]).length }; };

export async function practiceHub(view, page, head, cat = 'todos') {
  const [cs, qz] = await Promise.all([data('cases'), data('quiz')]);
  const cases = cs?.cases || [], qs = qz?.questions || [], topics = qz?.topics || [];
  const list = cases.filter(c => cat === 'todos' || c.cat === cat);
  const done = cases.filter(c => S.cases[c.id]).length, rv = reviewToday(qs);
  page(`${head('Entrenamiento', 'Práctica', 'Casos paso a paso, lectura de imágenes reales y preguntas por tema. Todo queda guardado en tu teléfono.')}
    <section class="sec"><div class="rows">
      <a class="row" href="#/practica/hoy"><span class="tic" style="width:44px;height:44px;border-radius:8px;display:grid;place-items:center;background:var(--accent-soft);color:var(--accent)">${ic('calendar')}</span><span class="rt"><b>Repaso de hoy</b><span>${rv.n ? (rv.due ? `${rv.n} preguntas: ${rv.due} para repasar y ${rv.n - rv.due} nuevas` : `${rv.n} preguntas nuevas`) : 'Estás al día. Volvé mañana.'}</span></span>${ic('chevron-right', 'chev')}</a>
      <a class="row" href="#/practica/tarjetas"><span class="tic" style="width:44px;height:44px;border-radius:8px;display:grid;place-items:center;background:var(--accent-soft);color:var(--accent)">${ic('cards')}</span><span class="rt"><b>Tarjetas</b><span>Repaso espaciado, cinco minutos por día</span></span>${ic('chevron-right', 'chev')}</a>
    </div></section>
    <section class="sec"><div class="sec-h"><h3 class="h-md">Entrenamientos</h3></div><div class="grid c2">
      <a class="tile" href="#/practica/examen"><span class="tic">${ic('timer')}</span><b>Simulacro de examen</b><span>Con tiempo, nota final y repaso</span></a>
      <a class="tile" href="#/practica/calidad"><span class="tic">${ic('circle-check')}</span><b>Control de calidad</b><span>¿La aceptás o la repetís?</span></a>
      <a class="tile" href="#/practica/incidencias"><span class="tic">${ic('crosshair')}</span><b>Incidencias</b><span>Reconocé la placa y ubicá el rayo central</span></a>
      <a class="tile" href="#/practica/calculo"><span class="tic">${ic('calculator')}</span><b>Cálculo de técnica</b><span>kV, mAs, distancia y magnificación</span></a>
      <a class="tile" href="#/practica/3d"><span class="tic">${ic('target')}</span><b>Quiz 3D</b><span>Reconocé estructuras en el modelo</span></a>
      <a class="tile" href="#/practica/quiz/todo"><span class="tic">${ic('shuffle')}</span><b>Quiz mixto</b><span>10 preguntas de todos los temas</span></a>
    </div></section>
    <section class="sec"><div class="sec-h"><h3 class="h-md">Casos prácticos</h3><span class="tiny muted">${done}/${cases.length} resueltos</span></div>
      <div class="chips">${[['todos', 'Todos'], ...Object.entries(CATS)].map(([k, l]) => `<button class="chip ${k === cat ? 'on' : ''}" data-chip="${k}">${l}</button>`).join('')}</div>
      <div class="rows">${list.map(c => { const d = S.cases[c.id]; const i = imgSync(c.image);
        return `<a class="row" href="#/practica/caso/${c.id}">${i ? `<img class="thumb" src="${esc(i.file)}" alt="" style="filter:blur(${d ? 0 : 1.5}px)">` : `<span class="thumb" style="display:grid;place-items:center;background:var(--surface3);color:var(--muted)">${ic('clipboard-check')}</span>`}
          <span class="rt"><b>${esc(c.title)}</b><span>${esc(MOD[c.modality] || '')} · ${esc(CATS[c.cat] || '')} · ${'●'.repeat(c.level || 1)}${'○'.repeat(3 - (c.level || 1))}</span></span>
          ${d ? `<span class="badge ${d.ok === d.n ? 'ok' : 'acc'}">${d.ok}/${d.n}</span>` : ic('chevron-right', 'chev')}</a>`; }).join('') || '<p class="empty">Sin casos en esta categoría</p>'}</div></section>
    <section class="sec"><div class="sec-h"><h3 class="h-md">Preguntas por tema</h3><span class="tiny muted">${qs.length} preguntas</span></div>
      <div class="rows">${topics.map(t => { const all = qs.filter(q => q.topic === t.id); const ok = all.filter(q => S.q[q.id]?.ok).length;
        return `<a class="row" href="#/practica/quiz/${t.id}"><span class="rt"><b>${esc(t.name)}</b><span>${ok}/${all.length} dominadas</span><span class="bar" style="margin-top:6px"><i style="width:${all.length ? ok / all.length * 100 : 0}%"></i></span></span>${ic('chevron-right', 'chev')}</a>`; }).join('')}</div></section>`);
  view.onclick = e => { const c = e.target.closest('[data-chip]'); if (c) { const y = view.scrollTop; practiceHub(view, page, head, c.dataset.chip).then(() => view.scrollTop = y); } };
}

export function optionsHtml(opts) { return opts.map((o, i) => `<button class="q-opt" data-i="${i}"><i>${L[i]}</i><span>${esc(o)}</span></button>`).join(''); }
export function lock(box, picked, answer) {
  box.classList.add('locked');
  box.querySelectorAll('.q-opt').forEach(b => { const i = +b.dataset.i; if (i === answer) b.classList.add('right'); else if (i === picked) b.classList.add('wrong'); else b.classList.add('dim'); });
}
export const explain = (good, text) => `<div class="explain ${good ? 'ok' : 'bad'}"><b class="t">${ic(good ? 'circle-check' : 'circle-x')}${good ? 'Correcto' : 'No es esa'}</b>${esc(text || '')}</div>`;

export async function caseView(id, { setTop, page }) {
  const cs = await data('cases'); const c = cs?.cases.find(x => x.id === id);
  setTop(c ? 'Caso práctico' : 'Placa', true);
  if (!c) return page('<p class="empty">Caso no encontrado.</p>');
  let k = 0, ok = 0; const marks = [];
  const draw = () => {
    const st = c.steps[k];
    page(`<div class="prog">${c.steps.map((_, i) => `<i class="${marks[i] === true ? 'r' : marks[i] === false ? 'w' : i === k ? 'd' : ''}"></i>`).join('')}</div>
      <p class="eyebrow">${esc(MOD[c.modality] || '')} · ${esc(CATS[c.cat] || '')}</p><h2 class="h-lg" style="margin:4px 0 10px">${esc(c.title)}</h2>
      <div class="ctx">${esc(c.context)}</div>
      ${c.image ? `<div class="block"><button class="figure" data-view="${esc(c.image)}" data-blind="1" aria-label="Ampliar imagen"><img src="${esc(imgSync(c.image)?.file || '')}" alt="Imagen del caso"><span class="zoom">${ic('maximize')}</span></button><p class="credit">Tocá la imagen para ampliarla y ajustar brillo y contraste.</p></div>` : ''}
      <div class="block"><p class="tiny muted">Pregunta ${k + 1} de ${c.steps.length}</p><h3 class="h-md" style="margin:3px 0 4px;line-height:1.4">${esc(st.q)}</h3>
      <div id="opts">${optionsHtml(st.options)}</div><div id="fb"></div></div>`);
    $('#opts').onclick = e => {
      const b = e.target.closest('.q-opt'); if (!b || $('#opts').classList.contains('locked')) return;
      const good = +b.dataset.i === st.answer; marks[k] = good; if (good) ok++;
      lock($('#opts'), +b.dataset.i, st.answer); touchDay();
      $('#fb').innerHTML = explain(good, st.explain) + `<div class="sticky-b"><button class="btn block" id="nx">${k + 1 < c.steps.length ? 'Siguiente' : 'Ver cierre del caso'} ${ic('arrow-right')}</button></div>`;
      $('#nx').onclick = () => { k++; k < c.steps.length ? draw() : end(); $('#view').scrollTop = 0; };
      $('#nx').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    };
  };
  const end = () => {
    const prev = S.cases[c.id]; if (!prev || ok >= prev.ok) S.cases[c.id] = { ok, n: c.steps.length, d: Date.now() }; save();
    const i = imgSync(c.image); const cases = cs.cases; const nxt = cases.find(x => !S.cases[x.id]) || cases[(cases.indexOf(c) + 1) % cases.length];
    page(`<div class="result"><div class="ring" style="--p:${ok / c.steps.length * 100}"><div>${ok}/${c.steps.length}</div></div><h2 class="h-lg">${esc(c.title)}</h2></div>
      ${c.takeaway ? `<div class="card" style="border-color:var(--accent)"><p class="eyebrow" style="color:var(--accent)">Para llevarte</p><p style="margin-top:4px;line-height:1.5">${esc(c.takeaway)}</p></div>` : ''}
      ${i ? `<div class="block">${figure(c.image, { caption: i.finding })}</div>` : ''}
      ${(c.links || []).length ? `<div class="block"><div class="rows">${c.links.map(l => typeof l === 'string' ? row(l, 'Repasar el tema', 'Abrir la sección de estudio') : row(l.href, l.label, 'Repasar la ficha')).join('')}</div></div>` : ''}
      <div class="grid" style="grid-template-columns:1fr 1fr;margin-top:16px"><a class="btn ghost" href="#/practica">Todos los casos</a>${nxt && nxt !== c ? `<a class="btn" href="#/practica/caso/${nxt.id}">Otro caso</a>` : ''}</div>`);
  };
  draw();
}

export async function quizView(topic, { setTop, page }) {
  const qz = await data('quiz'); const t = qz?.topics.find(x => x.id === topic);
  const hoy = topic === 'hoy'; setTop(t ? t.name : topic === 'errores' ? 'Mis errores' : hoy ? 'Repaso de hoy' : 'Quiz mixto', true);
  if (!qz) return page('<p class="empty">Las preguntas todavía no están disponibles.</p>');
  const pool = qz.questions.filter(q => topic === 'errores' ? S.q[q.id] && !S.q[q.id].ok : topic === 'todo' || hoy || !topic || q.topic === topic);
  if (!pool.length) return page('<p class="empty">No tenés preguntas falladas para repasar.</p><a class="btn ghost block" href="#/practica">Volver a Práctica</a>');
  // prioridad: falladas, luego nunca vistas, luego las dominadas hace más tiempo
  const score = q => { const s = S.q[q.id]; return !s ? 1 : s.ok ? 2 + (s.d || 0) / 1e13 : 0; };
  const base = hoy ? shuffle(todaySet(pool)) : shuffle(pool).sort((a, b) => score(a) - score(b)).slice(0, 10);
  if (hoy && !base.length) return page('<div class="result"><h2 class="h-lg">Estás al día</h2><p class="lead" style="margin-top:4px">No te queda nada para repasar hoy. Volvé mañana.</p></div><div class="grid" style="grid-template-columns:1fr 1fr;margin-top:16px"><a class="btn ghost" href="#/practica">Volver</a><a class="btn" href="#/practica/quiz/todo">Quiz mixto</a></div>');
  const set = base.map(q => { const order = shuffle(q.options.map((_, i) => i)); return { ...q, options: order.map(i => q.options[i]), answer: order.indexOf(q.answer) }; });
  let k = 0, ok = 0; const marks = [], wrong = [];
  const draw = () => {
    const q = set[k];
    page(`<div class="prog">${set.map((_, i) => `<i class="${marks[i] === true ? 'r' : marks[i] === false ? 'w' : i === k ? 'd' : ''}"></i>`).join('')}</div>
      <p class="tiny muted">Pregunta ${k + 1} de ${set.length}${qz.topics.find(x => x.id === q.topic) ? ' · ' + esc(qz.topics.find(x => x.id === q.topic).name) : ''}</p>
      <h2 class="h-lg" style="margin:6px 0 6px;line-height:1.35">${esc(q.q)}</h2>
      ${q.image && imgSync(q.image) ? `<div class="block"><button class="figure" data-view="${esc(q.image)}" data-blind="1"><img src="${esc(imgSync(q.image).file)}" alt="Imagen de la pregunta"><span class="zoom">${ic('maximize')}</span></button></div>` : ''}
      <div id="opts">${optionsHtml(q.options)}</div><div id="fb"></div>`);
    $('#opts').onclick = e => {
      const b = e.target.closest('.q-opt'); if (!b || $('#opts').classList.contains('locked')) return;
      const good = +b.dataset.i === q.answer; marks[k] = good; if (good) ok++; else wrong.push(q);
      mark(q, good); save(); touchDay();
      lock($('#opts'), +b.dataset.i, q.answer);
      $('#fb').innerHTML = explain(good, q.explain) + `<div class="sticky-b"><button class="btn block" id="nx">${k + 1 < set.length ? 'Siguiente' : 'Ver resultado'} ${ic('arrow-right')}</button></div>`;
      $('#nx').onclick = () => { k++; k < set.length ? draw() : end(); $('#view').scrollTop = 0; };
      $('#nx').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    };
  };
  const end = () => {
    const p = Math.round(ok / set.length * 100);
    page(`<div class="result"><div class="ring" style="--p:${p}"><div>${p}%</div></div><h2 class="h-lg">${ok} de ${set.length} correctas</h2><p class="lead" style="margin-top:4px">${p >= 90 ? 'Excelente. Esto ya lo tenés.' : p >= 70 ? 'Muy bien. Repasá las que fallaste.' : 'A repasar: las vas a volver a ver primero.'}</p></div>
      ${wrong.length ? `<p class="eyebrow" style="margin-bottom:8px">Para repasar</p><div class="rows">${wrong.map(q => `<div class="row" style="display:block"><b style="font-size:0.875rem;font-weight:600">${esc(q.q)}</b><p class="small" style="color:var(--ok);margin-top:4px">${esc(q.options[q.answer])}</p><p class="small muted" style="margin-top:2px">${esc(q.explain || '')}</p></div>`).join('')}</div>` : ''}
      <div class="grid" style="grid-template-columns:1fr 1fr;margin-top:16px"><a class="btn ghost" href="#/practica">Volver</a>${hoy && wrong.length ? '<a class="btn" href="#/practica/quiz/errores">Reintentar errores</a>' : '<button class="btn" id="again">Otra ronda</button>'}</div>`);
    if ($('#again')) $('#again').onclick = () => quizView(topic, { setTop, page });
  };
  if (!set.length) return page('<p class="empty">No hay preguntas en este tema.</p>');
  draw();
}

// ---------- simulacro de examen: con tiempo, sin corrección hasta el final
let examTimer = 0;
export async function examView({ setTop, page, head }, preset) {
  clearInterval(examTimer);
  const qz = await data('quiz'); const mamo = preset === 'mamografia'; const title = mamo ? 'Simulacro de mamografía' : 'Simulacro de examen'; setTop(title, true);
  if (!qz) return page('<p class="empty">Las preguntas todavía no están disponibles.</p>');
  const topics = qz.topics.filter(t => qz.questions.some(q => q.topic === t.id));
  const cfg = mamo ? { n: 40, topics: new Set(['mamografia']), timed: true } : { n: 30, topics: new Set(topics.map(t => t.id)), timed: true };
  const fmt = s => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
  const setup = () => {
    const hist = (S.exams || []).slice(-5).reverse();
    const avail = qz.questions.filter(q => cfg.topics.has(q.topic)).length;
    page(`${head('Práctica', title, 'Respondés todo sin ver las correcciones. Al final tenés la nota, el detalle por tema y el repaso de los errores.')}
      <section class="sec"><p class="eyebrow" style="margin-bottom:8px">Cantidad de preguntas</p>
        <div class="chips">${(mamo ? [20, 30, 40] : [20, 30, 40, 60]).map(n => `<button class="chip ${cfg.n === n ? 'on' : ''}" data-n="${n}">${n}</button>`).join('')}</div></section>
      <section class="sec"><p class="eyebrow" style="margin-bottom:8px">Tiempo</p>
        <div class="chips"><button class="chip ${cfg.timed ? 'on' : ''}" data-t="1">1 minuto por pregunta</button><button class="chip ${cfg.timed ? '' : 'on'}" data-t="0">Sin límite</button></div></section>
      ${mamo ? '' : `<section class="sec"><div class="sec-h"><p class="eyebrow">Temas</p><button class="chip" data-all="1">${cfg.topics.size === topics.length ? 'Quitar todos' : 'Marcar todos'}</button></div>
        <div class="chips" style="flex-wrap:wrap;overflow:visible;margin-top:8px">${topics.map(t => `<button class="chip ${cfg.topics.has(t.id) ? 'on' : ''}" data-tp="${esc(t.id)}">${esc(t.name)}</button>`).join('')}</div>
        <p class="tiny muted" style="margin-top:8px">${avail} preguntas disponibles en los temas elegidos.</p></section>`}
      <div class="sticky-b"><button class="btn block" id="go" ${avail ? '' : 'disabled'}>Empezar ${ic('arrow-right')}</button></div>
      ${hist.length ? `<section class="sec"><p class="eyebrow" style="margin-bottom:8px">Últimos simulacros</p><div class="rows">${hist.map(h => `<div class="row"><span class="rt"><b>${h.ok} de ${h.n} · ${Math.round(h.ok / h.n * 100)}%</b><span>${new Date(h.d).toLocaleDateString('es-AR')} · ${fmt(h.s || 0)} min</span></span><span class="badge ${h.ok / h.n >= 0.6 ? 'ok' : 'acc'}">${(h.ok / h.n * 10).toFixed(1)}</span></div>`).join('')}</div></section>` : ''}`);
    const v = $('#view');
    v.onclick = e => {
      const b = e.target.closest('button'); if (!b) return;
      if (b.dataset.n) cfg.n = +b.dataset.n; else if (b.dataset.t) cfg.timed = b.dataset.t === '1';
      else if (b.dataset.all) { if (cfg.topics.size === topics.length) cfg.topics.clear(); else topics.forEach(t => cfg.topics.add(t.id)); }
      else if (b.dataset.tp) { cfg.topics.has(b.dataset.tp) ? cfg.topics.delete(b.dataset.tp) : cfg.topics.add(b.dataset.tp); }
      else if (b.id === 'go') return run();
      else return;
      const y = v.scrollTop; setup(); v.scrollTop = y;
    };
  };
  const run = () => {
    $('#view').onclick = null;
    // reparto parejo entre los temas elegidos
    const by = {}; shuffle(qz.questions.filter(q => cfg.topics.has(q.topic))).forEach(q => (by[q.topic] ||= []).push(q));
    const lists = shuffle(Object.values(by)); const pick = [];
    for (let i = 0; pick.length < cfg.n && lists.some(l => l[i]); i++) for (const l of lists) if (l[i] && pick.length < cfg.n) pick.push(l[i]);
    const set = shuffle(pick).map(q => { const order = shuffle(q.options.map((_, i) => i)); return { ...q, options: order.map(i => q.options[i]), answer: order.indexOf(q.answer) }; });
    const ans = new Array(set.length).fill(null); let k = 0; const t0 = Date.now(); const limit = cfg.timed ? set.length * 60 : 0;
    const left = () => limit - Math.floor((Date.now() - t0) / 1000);
    const draw = () => {
      const q = set[k];
      page(`<div class="sec-h" style="margin-bottom:10px"><p class="tiny muted">Pregunta ${k + 1} de ${set.length}</p><span class="badge" id="clock">${limit ? fmt(Math.max(0, left())) : 'Sin límite'}</span></div>
        <div class="bar"><i style="width:${ans.filter(a => a !== null).length / set.length * 100}%"></i></div>
        <h2 class="h-lg" style="margin:14px 0 6px;line-height:1.35">${esc(q.q)}</h2>
        ${q.image && imgSync(q.image) ? `<div class="block"><button class="figure" data-view="${esc(q.image)}" data-blind="1"><img src="${esc(imgSync(q.image).file)}" alt="Imagen de la pregunta"><span class="zoom">${ic('maximize')}</span></button></div>` : ''}
        <div id="opts">${q.options.map((o, i) => `<button class="q-opt ${ans[k] === i ? 'picked' : ''}" data-i="${i}"><i>${L[i]}</i><span>${esc(o)}</span></button>`).join('')}</div>
        <div class="grid" style="grid-template-columns:1fr 1fr;margin-top:16px"><button class="btn ghost" id="pv" ${k ? '' : 'disabled'}>${ic('chevron-left')}Anterior</button>${k + 1 < set.length ? `<button class="btn" id="nx">Siguiente ${ic('arrow-right')}</button>` : `<button class="btn" id="fin">Entregar</button>`}</div>
        ${k + 1 < set.length ? `<p style="text-align:center;margin-top:14px"><button class="chip" id="fin">Entregar ahora</button></p>` : ''}`);
      $('#opts').onclick = e => { const b = e.target.closest('.q-opt'); if (!b) return; ans[k] = +b.dataset.i; $('#opts').querySelectorAll('.q-opt').forEach(x => x.classList.toggle('picked', x === b)); };
      $('#pv').onclick = () => { k--; draw(); $('#view').scrollTop = 0; };
      if ($('#nx')) $('#nx').onclick = () => { k++; draw(); $('#view').scrollTop = 0; };
      $('#fin').onclick = () => { const miss = ans.filter(a => a === null).length; if (!miss || confirm(`Te quedan ${miss} sin responder. ¿Entregar igual?`)) end(); };
    };
    const end = () => {
      clearInterval(examTimer);
      const secs = Math.floor((Date.now() - t0) / 1000); let ok = 0; const per = {};
      set.forEach((q, i) => { const good = ans[i] === q.answer; if (good) ok++; const t = per[q.topic] ||= { ok: 0, n: 0 }; t.n++; if (good) t.ok++;
        if (ans[i] !== null) mark(q, good); });
      S.exams = [...(S.exams || []), { d: Date.now(), n: set.length, ok, s: secs }].slice(-20); save(); touchDay();
      const p = Math.round(ok / set.length * 100); const wrong = set.map((q, i) => ({ q, a: ans[i] })).filter(x => x.a !== x.q.answer);
      page(`<div class="result"><div class="ring" style="--p:${p}"><div>${p}%</div></div><h2 class="h-lg">${ok} de ${set.length} correctas</h2>
          <p class="lead" style="margin-top:4px">Nota ${(ok / set.length * 10).toFixed(1)} sobre 10 · ${fmt(secs)} min. ${p >= 80 ? 'Muy buen nivel.' : p >= 60 ? 'Aprobado. Mirá los temas más flojos.' : 'Todavía falta. Empezá por los temas más flojos.'}</p></div>
        <p class="eyebrow" style="margin:6px 0 8px">Por tema</p>
        <div class="rows">${Object.entries(per).sort((a, b) => a[1].ok / a[1].n - b[1].ok / b[1].n).map(([id, t]) => `<a class="row" href="#/practica/quiz/${esc(id)}"><span class="rt"><b>${esc(qz.topics.find(x => x.id === id)?.name || id)}</b><span>${t.ok} de ${t.n}</span><span class="bar" style="margin-top:6px"><i style="width:${t.ok / t.n * 100}%"></i></span></span>${ic('chevron-right', 'chev')}</a>`).join('')}</div>
        ${wrong.length ? `<p class="eyebrow" style="margin:18px 0 8px">Para repasar (${wrong.length})</p><div class="rows">${wrong.map(({ q, a }) => `<div class="row" style="display:block"><b style="font-size:0.875rem;font-weight:600">${esc(q.q)}</b>${a !== null ? `<p class="small" style="color:var(--bad, #e5484d);margin-top:4px">Tu respuesta: ${esc(q.options[a])}</p>` : '<p class="small muted" style="margin-top:4px">Sin responder</p>'}<p class="small" style="color:var(--ok);margin-top:4px">${esc(q.options[q.answer])}</p><p class="small muted" style="margin-top:2px">${esc(q.explain || '')}</p></div>`).join('')}</div>` : ''}
        <div class="grid" style="grid-template-columns:1fr 1fr;margin-top:16px"><a class="btn ghost" href="#/practica">Volver</a><button class="btn" id="again">Otro simulacro</button></div>`);
      $('#again').onclick = () => { setup(); $('#view').scrollTop = 0; };
      $('#view').scrollTop = 0;
    };
    if (limit) examTimer = setInterval(() => { const c = $('#clock'); if (!c) return clearInterval(examTimer); const l = left(); c.textContent = fmt(Math.max(0, l)); if (l <= 60) c.classList.add('acc'); if (l <= 0) end(); }, 1000);
    draw();
  };
  setup();
}

// ---------- control de calidad: radiografías bien hechas y con defectos
const pic = (id, label, blind) => { const i = imgSync(id); return i ? `<div><button class="figure" data-view="${esc(id)}"${blind ? ' data-blind="1"' : ''} aria-label="Ampliar imagen"><img src="${esc(i.file)}" alt="${esc(label || 'Radiografía')}" loading="lazy" style="max-height:${label ? 190 : 330}px"><span class="zoom">${ic('maximize')}</span></button>${label ? `<p class="credit" style="text-align:center;font-weight:600">${esc(label)}</p>` : ''}</div>` : ''; };

export async function qualityHub({ setTop, page, head }) {
  setTop('Control de calidad', true);
  const [d] = await Promise.all([data('calidad'), images()]);
  if (!d) return page('<p class="empty">Este entrenamiento todavía no está disponible.</p>');
  const qi = d.items.filter(i => i.quiz !== false), seen = qi.filter(i => i.id in S.cal).length, ok = qi.filter(i => S.cal[i.id]).length;
  page(`${head('Entrenamiento', 'Control de calidad', 'Antes de enviar una radiografía hay que decidir si sirve. Mirá los ejemplos y después practicá: ¿la aceptás o la repetís?')}
    <section class="sec"><a class="btn block" href="#/practica/calidad/quiz">Empezar: 10 radiografías ${ic('arrow-right')}</a>
      <p class="tiny muted" style="margin-top:8px;text-align:center">${seen ? `${ok} de ${qi.length} radiografías bien evaluadas` : `${qi.length} radiografías: ${qi.filter(i => i.ok).length} bien hechas y ${qi.filter(i => !i.ok).length} con defecto`}</p></section>
    <section class="sec"><div class="sec-h"><h3 class="h-md">Ejemplos: bien y mal</h3><span class="tiny muted">${d.defects.length} defectos</span></div>
      ${d.defects.map((f, n) => { const l = d.items.filter(i => i.defect === f.id).sort((a, b) => (b.real ? 1 : 0) - (a.real ? 1 : 0)); const e = l[0];
        return acc(f.name, `<div class="grid c2">${pic(e.base, 'Bien hecha')}${pic(e.id, e.real ? 'Con defecto (real)' : 'Con defecto')}</div>
          <p class="small" style="margin-top:10px;line-height:1.5">${esc(f.what)}</p>
          <p class="small" style="margin-top:8px;line-height:1.5"><b>Cómo se corrige.</b> ${esc(f.fix)}</p>
          ${l.length > 1 ? `<p class="eyebrow" style="margin:12px 0 6px">Más ejemplos</p><div class="grid" style="grid-template-columns:repeat(3,1fr)">${l.slice(1, 13).map(i => pic(i.id, i.part + (i.real ? ' (real)' : ''))).join('')}</div>` : ''}`, n === 0); }).join('')}
    </section>
    <section class="sec"><p class="small muted" style="line-height:1.5">Los ejemplos marcados como reales son radiografías auténticas de Wikimedia Commons: todos los de objetos olvidados y algunos de sobreexposición, rotación e inspiración insuficiente. En los demás, el defecto está simulado digitalmente sobre una radiografía real normal. Los autores figuran en <a href="#/mas/creditos">Créditos</a>.</p></section>`);
}

export async function qualityQuiz({ setTop, page }) {
  setTop('Control de calidad', true);
  const [d] = await Promise.all([data('calidad'), images()]);
  if (!d) return page('<p class="empty">Este entrenamiento todavía no está disponible.</p>');
  const def = Object.fromEntries(d.defects.map(f => [f.id, f]));
  // primero las que nunca vio o falló; 4 bien hechas y 6 con defecto
  const pick = (ok, n) => shuffle(d.items.filter(i => i.ok === ok && i.quiz !== false)).sort((a, b) => (S.cal[a.id] ? 1 : 0) - (S.cal[b.id] ? 1 : 0)).slice(0, n);
  const set = shuffle([...pick(true, 4), ...pick(false, 6)]);
  let k = 0, okN = 0; const marks = [];
  const finish = (it, good, html, box = '#fb') => {
    marks[k] = good; if (good) okN++; S.cal[it.id] = good ? 1 : 0; touchDay(); save();
    $(box).innerHTML = html + `<div class="sticky-b"><button class="btn block" id="nx">${k + 1 < set.length ? 'Siguiente' : 'Ver resultado'} ${ic('arrow-right')}</button></div>`;
    $('#nx').onclick = () => { k++; k < set.length ? draw() : end(); $('#view').scrollTop = 0; };
    $('#nx').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  };
  const detail = it => { const f = def[it.defect];
    return `<div class="card" style="margin-top:10px"><p class="eyebrow">${esc(f.name)}</p><p class="small" style="margin-top:6px;line-height:1.5">${esc(f.what)}</p><p class="small" style="margin-top:8px;line-height:1.5"><b>Cómo se corrige.</b> ${esc(f.fix)}</p>
      ${it.base ? `<div style="max-width:170px;margin:12px auto 0">${pic(it.base, 'Así se ve bien hecha')}</div>` : ''}</div>`; };
  const draw = () => {
    const it = set[k];
    page(`<div class="prog">${set.map((_, i) => `<i class="${marks[i] === true ? 'r' : marks[i] === false ? 'w' : i === k ? 'd' : ''}"></i>`).join('')}</div>
      <p class="eyebrow">Radiografía ${k + 1} de ${set.length}</p><h2 class="h-lg" style="margin:4px 0 10px">${esc(it.part)}</h2>
      ${pic(it.id, '', true)}<p class="credit">Tocá la imagen para ampliarla antes de decidir.</p>
      <div class="block"><h3 class="h-md" style="line-height:1.4">¿Qué hacés con esta radiografía?</h3>
        <div id="opts"><button class="q-opt" data-i="0"><i>A</i><span>La acepto: sirve para informar</span></button><button class="q-opt" data-i="1"><i>B</i><span>La repito: tiene un defecto</span></button></div><div id="fb"></div></div>`);
    $('#opts').onclick = e => {
      const b = e.target.closest('.q-opt'); if (!b || $('#opts').classList.contains('locked')) return;
      const said = +b.dataset.i; lock($('#opts'), said, it.ok ? 0 : 1);
      if (it.ok) return finish(it, said === 0, explain(said === 0, said === 0 ? it.text : `Esta estaba bien hecha. ${it.text} Repetir una placa correcta es dosis de más para el paciente.`));
      if (said === 0) return finish(it, false, explain(false, `Había que repetirla. ${it.text}`) + detail(it));
      const no = def[it.defect].avoid || []; // defectos que se confunden con el correcto: no se ofrecen como opción
      const opts = shuffle([def[it.defect], ...shuffle(d.defects.filter(f => f.id !== it.defect && !no.includes(f.id))).slice(0, 3)]);
      $('#fb').innerHTML = `<h3 class="h-md" style="margin-top:16px;line-height:1.4">Bien, hay que repetirla. ¿Cuál es el defecto?</h3><div id="why">${optionsHtml(opts.map(f => f.name))}</div><div id="fb2"></div>`;
      $('#why').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
      $('#why').onclick = ev => {
        const c = ev.target.closest('.q-opt'); if (!c || $('#why').classList.contains('locked')) return;
        const right = opts.indexOf(def[it.defect]), good = +c.dataset.i === right; lock($('#why'), +c.dataset.i, right);
        const html = explain(good, good ? it.text : `Repetirla era lo correcto, pero el motivo es otro. ${it.text}`) + detail(it);
        finish(it, good, html, '#fb2');
      };
    };
  };
  const end = () => {
    const p = Math.round(okN / set.length * 100), wrong = set.filter((_, i) => !marks[i]);
    page(`<div class="result"><div class="ring" style="--p:${p}"><div>${p}%</div></div><h2 class="h-lg">${okN} de ${set.length} bien evaluadas</h2><p class="lead" style="margin-top:4px">${p >= 90 ? 'Excelente ojo para la calidad.' : p >= 70 ? 'Muy bien. Mirá las que se te escaparon.' : 'A repasar los ejemplos: las vas a volver a ver primero.'}</p></div>
      ${wrong.length ? `<p class="eyebrow" style="margin-bottom:8px">Para repasar</p><div class="rows">${wrong.map(i => `<div class="row" style="display:block"><b style="font-size:0.875rem;font-weight:600">${esc(i.part)}: ${i.ok ? 'era aceptable' : esc(def[i.defect].name.toLowerCase())}</b><p class="small muted" style="margin-top:3px">${esc(i.text)}</p></div>`).join('')}</div>` : ''}
      <div class="grid" style="grid-template-columns:1fr 1fr;margin-top:16px"><a class="btn ghost" href="#/practica/calidad">Ver ejemplos</a><button class="btn" id="again">Otra ronda</button></div>`);
    $('#again').onclick = () => qualityQuiz({ setTop, page });
  };
  draw();
}
