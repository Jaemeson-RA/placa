// Casos prácticos y quiz
import { esc, ic, $, data, S, save, touchDay, shuffle, figure, imgSync, row } from './core.js';

const CATS = { lectura: 'Lectura de imagen', tecnica: 'Técnica y calidad', seguridad: 'Seguridad', contraste: 'Contraste', paciente: 'Paciente' };
const MOD = { rx: 'Rx', tc: 'TC', rm: 'RM', mamo: 'Mamografía', fluoro: 'Quirófano', general: 'General' };
const L = 'ABCDE';

export async function practiceHub(view, page, head, cat = 'todos') {
  const [cs, qz] = await Promise.all([data('cases'), data('quiz')]);
  const cases = cs?.cases || [], qs = qz?.questions || [], topics = qz?.topics || [];
  const list = cases.filter(c => cat === 'todos' || c.cat === cat);
  const done = cases.filter(c => S.cases[c.id]).length;
  page(`${head('Entrenamiento', 'Práctica', 'Casos con imágenes reales y preguntas por tema. Todo queda guardado en tu teléfono.')}
    <section class="sec"><div class="grid c2">
      <a class="tile" href="#/practica/quiz/todo"><span class="tic">${ic('shuffle')}</span><b>Quiz mixto</b><span>10 preguntas, prioriza las que fallaste</span></a>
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
      ${(c.links || []).length ? `<div class="block"><div class="rows">${c.links.map(l => row(l.href, l.label, 'Repasar la ficha')).join('')}</div></div>` : ''}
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
