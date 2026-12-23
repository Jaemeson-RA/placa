// Casos prácticos y quiz
import { esc, ic, $, data, S, save, touchDay, shuffle, figure, imgSync, row } from './core.js';

const CATS = { lectura: 'Lectura de imagen', tecnica: 'Técnica y calidad', seguridad: 'Seguridad', contraste: 'Contraste', paciente: 'Paciente' };
const MOD = { rx: 'Rx', tc: 'TC', rm: 'RM', mamo: 'Mamografía', fluoro: 'Quirófano', est: 'Contrastados', dmo: 'Densitometría', dental: 'Dental', ped: 'Pediatría', angio: 'Angiografía', mn: 'Medicina nuclear', rt: 'Radioterapia', general: 'General' };
const L = 'ABCDE';

export async function practiceHub(view, page, head, cat = 'todos') {
  const [cs, qz] = await Promise.all([data('cases'), data('quiz')]);
  const cases = cs?.cases || [], qs = qz?.questions || [], topics = qz?.topics || [];
  const list = cases.filter(c => cat === 'todos' || c.cat === cat);
  const done = cases.filter(c => S.cases[c.id]).length;
  page(`${head('Entrenamiento', 'Práctica', 'Casos paso a paso, lectura de imágenes reales y preguntas por tema. Todo queda guardado en tu teléfono.')}
    <section class="sec"><div class="grid c2">
      <a class="tile" href="#/practica/quiz/todo"><span class="tic">${ic('shuffle')}</span><b>Quiz mixto</b><span>10 preguntas, prioriza las que fallaste</span></a>
      <a class="tile amber" href="#/practica/examen"><span class="tic">${ic('timer')}</span><b>Simulacro de examen</b><span>Con tiempo, nota final y repaso</span></a>
      <a class="tile violet" href="#/practica/3d"><span class="tic">${ic('target')}</span><b>Quiz 3D</b><span>Reconocé estructuras en el modelo</span></a>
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

function optionsHtml(opts) { return opts.map((o, i) => `<button class="q-opt" data-i="${i}"><i>${L[i]}</i><span>${esc(o)}</span></button>`).join(''); }
function lock(box, picked, answer) {
  box.classList.add('locked');
  box.querySelectorAll('.q-opt').forEach(b => { const i = +b.dataset.i; if (i === answer) b.classList.add('right'); else if (i === picked) b.classList.add('wrong'); else b.classList.add('dim'); });
}
const explain = (good, text) => `<div class="explain ${good ? 'ok' : 'bad'}"><b class="t">${ic(good ? 'circle-check' : 'circle-x')}${good ? 'Correcto' : 'No es esa'}</b>${esc(text || '')}</div>`;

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
  setTop(t ? t.name : 'Quiz mixto', true);
  if (!qz) return page('<p class="empty">Las preguntas todavía no están disponibles.</p>');
  const pool = qz.questions.filter(q => topic === 'todo' || !topic || q.topic === topic);
  // prioridad: falladas, luego nunca vistas, luego las dominadas hace más tiempo
  const score = q => { const s = S.q[q.id]; return !s ? 1 : s.ok ? 2 + (s.d || 0) / 1e13 : 0; };
  const set = shuffle(pool).sort((a, b) => score(a) - score(b)).slice(0, 10).map(q => { const order = shuffle(q.options.map((_, i) => i)); return { ...q, options: order.map(i => q.options[i]), answer: order.indexOf(q.answer) }; });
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
      const s = S.q[q.id] || { n: 0 }; S.q[q.id] = { ok: good, n: s.n + 1, d: Date.now() }; save(); touchDay();
      lock($('#opts'), +b.dataset.i, q.answer);
      $('#fb').innerHTML = explain(good, q.explain) + `<div class="sticky-b"><button class="btn block" id="nx">${k + 1 < set.length ? 'Siguiente' : 'Ver resultado'} ${ic('arrow-right')}</button></div>`;
      $('#nx').onclick = () => { k++; k < set.length ? draw() : end(); $('#view').scrollTop = 0; };
      $('#nx').scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    };
  };
  const end = () => {
    const p = Math.round(ok / set.length * 100);
    page(`<div class="result"><div class="ring" style="--p:${p}"><div>${p}%</div></div><h2 class="h-lg">${ok} de ${set.length} correctas</h2><p class="lead" style="margin-top:4px">${p >= 90 ? 'Excelente. Esto ya lo tenés.' : p >= 70 ? 'Muy bien. Repasá las que fallaste.' : 'A repasar: las vas a volver a ver primero.'}</p></div>
      ${wrong.length ? `<p class="eyebrow" style="margin-bottom:8px">Para repasar</p><div class="rows">${wrong.map(q => `<div class="row" style="display:block"><b style="font-size:14px;font-weight:600">${esc(q.q)}</b><p class="small" style="color:var(--ok);margin-top:4px">${esc(q.options[q.answer])}</p><p class="small muted" style="margin-top:2px">${esc(q.explain || '')}</p></div>`).join('')}</div>` : ''}
      <div class="grid" style="grid-template-columns:1fr 1fr;margin-top:16px"><a class="btn ghost" href="#/practica">Volver</a><button class="btn" id="again">Otra ronda</button></div>`);
    $('#again').onclick = () => quizView(topic, { setTop, page });
  };
  if (!set.length) return page('<p class="empty">No hay preguntas en este tema.</p>');
  draw();
}

// ---------- simulacro de examen: con tiempo, sin corrección hasta el final
let examTimer = 0;
export async function examView({ setTop, page, head }) {
  clearInterval(examTimer);
  const qz = await data('quiz'); setTop('Simulacro de examen', true);
  if (!qz) return page('<p class="empty">Las preguntas todavía no están disponibles.</p>');
  const topics = qz.topics.filter(t => qz.questions.some(q => q.topic === t.id));
  const cfg = { n: 30, topics: new Set(topics.map(t => t.id)), timed: true };
  const fmt = s => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
  const setup = () => {
    const hist = (S.exams || []).slice(-5).reverse();
    const avail = qz.questions.filter(q => cfg.topics.has(q.topic)).length;
    page(`${head('Práctica', 'Simulacro de examen', 'Respondés todo sin ver las correcciones. Al final tenés la nota, el detalle por tema y el repaso de los errores.')}
      <section class="sec"><p class="eyebrow" style="margin-bottom:8px">Cantidad de preguntas</p>
        <div class="chips">${[20, 30, 40, 60].map(n => `<button class="chip ${cfg.n === n ? 'on' : ''}" data-n="${n}">${n}</button>`).join('')}</div></section>
      <section class="sec"><p class="eyebrow" style="margin-bottom:8px">Tiempo</p>
        <div class="chips"><button class="chip ${cfg.timed ? 'on' : ''}" data-t="1">1 minuto por pregunta</button><button class="chip ${cfg.timed ? '' : 'on'}" data-t="0">Sin límite</button></div></section>
      <section class="sec"><div class="sec-h"><p class="eyebrow">Temas</p><button class="chip" data-all="1">${cfg.topics.size === topics.length ? 'Quitar todos' : 'Marcar todos'}</button></div>
        <div class="chips" style="flex-wrap:wrap;overflow:visible;margin-top:8px">${topics.map(t => `<button class="chip ${cfg.topics.has(t.id) ? 'on' : ''}" data-tp="${esc(t.id)}">${esc(t.name)}</button>`).join('')}</div>
        <p class="tiny muted" style="margin-top:8px">${avail} preguntas disponibles en los temas elegidos.</p></section>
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
        if (ans[i] !== null) { const s = S.q[q.id] || { n: 0 }; S.q[q.id] = { ok: good, n: s.n + 1, d: Date.now() }; } });
      S.exams = [...(S.exams || []), { d: Date.now(), n: set.length, ok, s: secs }].slice(-20); save(); touchDay();
      const p = Math.round(ok / set.length * 100); const wrong = set.map((q, i) => ({ q, a: ans[i] })).filter(x => x.a !== x.q.answer);
      page(`<div class="result"><div class="ring" style="--p:${p}"><div>${p}%</div></div><h2 class="h-lg">${ok} de ${set.length} correctas</h2>
          <p class="lead" style="margin-top:4px">Nota ${(ok / set.length * 10).toFixed(1)} sobre 10 · ${fmt(secs)} min. ${p >= 80 ? 'Muy buen nivel.' : p >= 60 ? 'Aprobado. Mirá los temas más flojos.' : 'Todavía falta. Empezá por los temas más flojos.'}</p></div>
        <p class="eyebrow" style="margin:6px 0 8px">Por tema</p>
        <div class="rows">${Object.entries(per).sort((a, b) => a[1].ok / a[1].n - b[1].ok / b[1].n).map(([id, t]) => `<a class="row" href="#/practica/quiz/${esc(id)}"><span class="rt"><b>${esc(qz.topics.find(x => x.id === id)?.name || id)}</b><span>${t.ok} de ${t.n}</span><span class="bar" style="margin-top:6px"><i style="width:${t.ok / t.n * 100}%"></i></span></span>${ic('chevron-right', 'chev')}</a>`).join('')}</div>
        ${wrong.length ? `<p class="eyebrow" style="margin:18px 0 8px">Para repasar (${wrong.length})</p><div class="rows">${wrong.map(({ q, a }) => `<div class="row" style="display:block"><b style="font-size:14px;font-weight:600">${esc(q.q)}</b>${a !== null ? `<p class="small" style="color:var(--bad, #e5484d);margin-top:4px">Tu respuesta: ${esc(q.options[a])}</p>` : '<p class="small muted" style="margin-top:4px">Sin responder</p>'}<p class="small" style="color:var(--ok);margin-top:4px">${esc(q.options[q.answer])}</p><p class="small muted" style="margin-top:2px">${esc(q.explain || '')}</p></div>`).join('')}</div>` : ''}
        <div class="grid" style="grid-template-columns:1fr 1fr;margin-top:16px"><a class="btn ghost" href="#/practica">Volver</a><button class="btn" id="again">Otro simulacro</button></div>`);
      $('#again').onclick = () => { setup(); $('#view').scrollTop = 0; };
      $('#view').scrollTop = 0;
    };
    if (limit) examTimer = setInterval(() => { const c = $('#clock'); if (!c) return clearInterval(examTimer); const l = left(); c.textContent = fmt(Math.max(0, l)); if (l <= 60) c.classList.add('acc'); if (l <= 0) end(); }, 1000);
    draw();
  };
  setup();
}
