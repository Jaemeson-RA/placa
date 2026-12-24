import { esc, ic, $, $$, norm, S, save, streak, data, images, imgSync, figure, bul, steps, prose, block, kv, row, acc, table, basicsCard, toast, today, TEXT, textSize, setText } from './core.js';
import { openViewer } from './viewer.js';
import { mountAtlas } from './atlasview.js';
import { slicesList, slicesView } from './slices.js';
import { practiceHub, caseView, quizView, examView, qualityHub, qualityQuiz } from './practice.js';
import { toolsHub, toolView } from './tools.js';
import { LANG, LANGS, setLang, ready, locJson, t } from './i18n.js';
import { cardsHub, cardsSession, cardsDue, noteBlock, bindNote, cuaderno, backup, simulador, buscar } from './extras.js';

const view = $('#view'), top = $('#top'), nav = $('#nav');
const NAV = [['', 'Inicio', 'house'], ['atlas', 'Atlas 3D', 'bone'], ['estudio', 'Estudio', 'book-open'], ['practica', 'Práctica', 'clipboard-check'], ['mas', 'Más', 'ellipsis']];
const scrolls = {};
let cur = '';

document.documentElement.dataset.theme = S.theme;
function setTop(title, back) {
  top.innerHTML = `<div class="topbar">${back ? `<button class="iconbtn" data-back aria-label="Volver">${ic('chevron-left')}</button><h1>${esc(title)}</h1>` : `<div class="brand"><i>${ic('bone')}</i><b>${esc(title)}</b></div>`}
    <button class="iconbtn" data-theme-t aria-label="Cambiar tema">${ic(S.theme === 'dark' ? 'sun' : 'moon')}</button></div>`;
}
top.addEventListener('click', e => {
  if (e.target.closest('[data-back]')) { if (history.length > 1) history.back(); else location.hash = '#/'; }
  if (e.target.closest('[data-theme-t]')) { S.theme = S.theme === 'dark' ? 'light' : 'dark'; save(); document.documentElement.dataset.theme = S.theme; $('[data-theme-t]', top).innerHTML = ic(S.theme === 'dark' ? 'sun' : 'moon'); document.querySelector('meta[name=theme-color]').content = S.theme === 'dark' ? '#0b0f14' : '#f3f5f8'; }
});
document.addEventListener('click', e => {
  if (e.target.closest('[data-inst-x]')) { S.instHide = 1; save(); document.getElementById('inst-tip')?.remove(); return; }
  const f = e.target.closest('[data-view]');
  if (f) { e.preventDefault(); openViewer(f.dataset.view, { title: f.dataset.title || '', hideFinding: f.dataset.blind === '1' }); }
});

let entering = false;
const page = html => { view.classList.remove('flush'); view.innerHTML = `<div class="page${entering ? ' enter' : ''}">${html}</div>`; entering = false; };
const head = (eyebrow, title, lead) => `<p class="eyebrow">${esc(eyebrow)}</p><h2 class="h-xl" style="margin:4px 0 6px">${esc(title)}</h2>${lead ? `<p class="lead">${esc(lead)}</p>` : ''}`;
const chips = (items, on) => `<div class="chips">${items.map(([k, l]) => `<button class="chip ${k === on ? 'on' : ''}" data-chip="${esc(k)}">${esc(l)}</button>`).join('')}</div>`;
const thumb = id => { const i = imgSync(id); return i ? `<img class="thumb" src="${esc(i.file)}" alt="" loading="lazy">` : ''; };
const REG = { cabeza: 'Cabeza', cuello: 'Cuello', torax: 'Tórax', abdomen: 'Abdomen', columna: 'Columna', msk: 'Musculoesquelético', vascular: 'Vascular', pelvis: 'Pelvis', mama: 'Mama' };

// ===================== INICIO
const examLine = () => {
  if (!S.exam) return '';
  const n = Math.round((new Date(S.exam + 'T00:00') - new Date(today() + 'T00:00')) / 864e5);
  if (!(n >= 0)) return '';
  return `<p class="hero-ex">${ic('calendar')}<span>${n === 0 ? 'Tu examen es hoy' : n === 1 ? 'Falta 1 día para tu examen' : `Faltan ${n} días para tu examen`}</span></p>`;
};
const standalone = () => matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
const installCard = () => standalone() || S.instHide ? '' : `<div class="tip" id="inst-tip">${ic('share')}<span><b>Instalá Placa en tu teléfono</b><span>En Safari: Compartir → Agregar a inicio. Después funciona sin conexión.</span></span><button class="iconbtn" data-inst-x aria-label="Cerrar">${ic('x')}</button></div>`;
const sharePlaca = async () => {
  const url = location.origin + location.pathname;
  try {
    if (navigator.share) await navigator.share({ title: 'Placa', text: t('Placa: atlas 3D, técnica radiológica y casos para practicar.'), url });
    else { await navigator.clipboard.writeText(url); toast('Enlace copiado'); }
  } catch { /* cancelado */ }
};
async function home() {
  setTop('Placa');
  const [rx, cases, quiz] = await Promise.all([data('rx'), data('cases'), data('quiz')]);
  const qd = Object.keys(S.q).length, qok = Object.values(S.q).filter(x => x.ok).length;
  const cd = Object.keys(S.cases).length, ct = cases?.cases.length || 0;
  const todo = cases?.cases.find(c => !S.cases[c.id]);
  const fcd = await cardsDue();
  const pr = rx?.projections; const day = pr ? pr[Math.floor(Date.now() / 864e5) % pr.length] : null;
  page(`<section class="hero"><p class="eyebrow">Radiología · estudio y práctica</p>
      <h2 class="h-xl" style="margin-top:6px">${S.name ? `Hola, ${esc(S.name)}. ¿Qué repasamos hoy?` : 'Hola. ¿Qué repasamos hoy?'}</h2>${examLine()}
      <div class="stats"><div class="stat"><b>${streak()}</b><span>días seguidos</span></div><div class="stat"><b>${qd}</b><span>preguntas${qd ? ` · ${Math.round(qok / qd * 100)}%` : ''}</span></div><div class="stat"><b>${cd}/${ct}</b><span>casos resueltos</span></div></div></section>
    <a class="search go" href="#/buscar">${ic('search')}<span>Buscar en toda la app…</span></a>
    ${installCard()}
    ${day || todo ? `<section class="sec"><div class="sec-h"><h3 class="h-md">Para hoy</h3></div><div class="rows">
      ${day ? row(`#/estudio/rx/${day.id}`, `Incidencia del día: ${day.name}`, day.centralRay, thumb(day.image) || `<span class="tic" style="width:44px;height:44px;border-radius:8px;display:grid;place-items:center;background:var(--accent-soft);color:var(--accent)">${ic('scan')}</span>`) : ''}
      ${todo ? row(`#/practica/caso/${todo.id}`, `Caso pendiente: ${todo.title}`, todo.context, thumb(todo.image) || '') : ''}
      ${row('#/practica/tarjetas', fcd ? `Tarjetas para hoy: ${fcd}` : 'Tarjetas de repaso', 'Rayo central, técnica y criterios, un poco cada día', `<span class="tic" style="width:44px;height:44px;border-radius:8px;display:grid;place-items:center;background:var(--accent-soft);color:var(--accent)">${ic('cards')}</span>`)}
      ${row('#/practica/3d', 'Identificá estructuras en 3D', `${S.atlas3d.ok}/${S.atlas3d.n} aciertos hasta ahora`, `<span class="tic" style="width:44px;height:44px;border-radius:8px;display:grid;place-items:center;background:var(--accent-soft);color:var(--accent)">${ic('target')}</span>`)}
    </div></section>` : ''}
    <section class="sec"><div class="grid c2">
      <a class="tile" href="#/atlas"><span class="tic">${ic('bone')}</span><b>Atlas 3D</b><span>Cuerpo por capas, rayos X y cortes</span></a>
      <a class="tile" href="#/estudio/rx"><span class="tic">${ic('scan')}</span><b>Posiciones Rx</b><span>${pr ? pr.length : ''} incidencias con criterios</span></a>
      <a class="tile" href="#/estudio/tc"><span class="tic">${ic('rotate-3d')}</span><b>Tomografía</b><span>Protocolos, ventanas y contraste</span></a>
      <a class="tile" href="#/estudio/rm"><span class="tic">${ic('magnet')}</span><b>Resonancia</b><span>Secuencias, protocolos y seguridad</span></a>
      <a class="tile" href="#/practica"><span class="tic">${ic('stethoscope')}</span><b>Casos prácticos</b><span>${ct} casos resueltos paso a paso</span></a>
      <a class="tile" href="#/practica/quiz/todo"><span class="tic">${ic('graduation-cap')}</span><b>Quiz rápido</b><span>10 preguntas al azar${quiz ? ` de ${quiz.questions.length}` : ''}</span></a>
    </div></section>
    <section class="sec"><div class="grid c2">
      <a class="tile" href="#/estudio/mamografia"><span class="tic">${ic('scan-line')}</span><b>Mamografía</b><span>Proyecciones, calidad y BI-RADS</span></a>
      <a class="tile" href="#/estudio/cortes"><span class="tic">${ic('layers')}</span><b>Visor de cortes</b><span>TC y RM reales en tres planos</span></a>
      <a class="tile" href="#/estudio/modalidades"><span class="tic">${ic('monitor')}</span><b>Modalidades</b><span>Cómo se forma cada imagen</span></a>
      <a class="tile" href="#/estudio/proteccion"><span class="tic">${ic('shield')}</span><b>Radioprotección</b><span>ALARA, límites y dosis</span></a>
      <a class="tile" href="#/estudio/contraste"><span class="tic">${ic('syringe')}</span><b>Contraste</b><span>Yodado, gadolinio, reacciones</span></a>
      <a class="tile" href="#/mas"><span class="tic">${ic('calculator')}</span><b>Herramientas</b><span>Calculadoras de técnica</span></a>
    </div></section>`);
}

// ===================== ESTUDIO
async function estudio() {
  const secs = (await data('sections'))?.sections || [];
  setTop('Estudio');
  page(`${head('Biblioteca', 'Estudio', 'Fichas de consulta rápida, pensadas para repasar antes de un estudio o de un examen.')}
    <section class="sec"><p class="eyebrow" style="margin-bottom:8px">Por modalidad</p><div class="rows">
      ${row('#/estudio/modalidades', 'Modalidades de imagen', 'Cómo se forma cada imagen: panorama general')}
      ${row('#/estudio/rx', 'Radiología convencional', 'Incidencias: posición, rayo central y criterios de calidad')}
      ${row('#/estudio/tc', 'Tomografía computada', 'Protocolos, ventanas, fases de contraste, artefactos')}
      ${row('#/estudio/rm', 'Resonancia magnética', 'Secuencias, protocolos, seguridad y artefactos')}
      ${row('#/estudio/mamografia', 'Mamografía', 'Proyecciones, compresión, calidad, BI-RADS y control de calidad')}
      ${secs.map(x => row('#/estudio/s/' + x.id, x.title, x.sub || x.lead)).join('')}
    </div></section>
    <section class="sec"><p class="eyebrow" style="margin-bottom:8px">Para todas las áreas</p><div class="rows">
      ${row('#/estudio/cortes', 'Visor de cortes', 'Estudios reales de TC y RM en los tres planos, con ventanas')}
      ${row('#/estudio/proteccion', 'Radioprotección', 'Principios, límites de dosis y dosis típicas')}
      ${row('#/estudio/contraste', 'Medios de contraste', 'Yodado, gadolinio, bario, reacciones y extravasación')}
      ${row('#/estudio/paciente', 'Atención al paciente', 'Identificación, movilización, pediatría, hallazgos críticos')}
      ${row('#/estudio/glosario', 'Glosario', 'Términos y abreviaturas de uso diario')}
    </div></section>`);
}

async function modalidades(id) {
  const d = await data('modalities'); if (!d) return missing();
  if (!id) {
    setTop('Modalidades', true);
    const eq = { rx: 'equipo-rx', tc: 'equipo-tc', rm: 'equipo-rm', fluoro: 'equipo-arco-c', mamo: 'equipo-mamografo', eco: 'equipo-ecografo', dexa: 'dexa-densitometria', mn: 'pet-tc', angio: 'angiografia-dsa' };
    return page(`${head('Estudio', 'Modalidades de imagen', 'Qué energía usa cada una, cómo se forma la imagen y cuál es tu rol.')}
      <section class="sec"><div class="rows">${d.modalities.map(m => row(`#/estudio/modalidades/${m.id}`, m.name, m.tagline, thumb(eq[m.id]) + '')).join('')}</div></section>`);
  }
  const m = d.modalities.find(x => x.id === id); if (!m) return missing();
  setTop(m.short || m.name, true);
  const eq = { rx: ['equipo-rx', 'rx-torax-pa-normal'], tc: ['equipo-tc', 'tc-abdomen-portal-normal'], rm: ['equipo-rm', 'rm-cerebro-t2-axial'], fluoro: ['equipo-arco-c', 'fluoro-arco-c-intraop', 'fluoro-transito-baritado'], mamo: ['equipo-mamografo', 'mamo-mlo', 'mamo-cc'], eco: ['equipo-ecografo', 'eco-litiasis-vesicular', 'eco-abdomen-higado-normal'], dexa: ['dexa-densitometria'], mn: ['pet-tc'], angio: ['angiografia-dsa'] }[m.id] || [];
  page(`${head(m.energy || 'Modalidad', m.name, m.tagline)}
    <p style="margin-top:10px"><span class="badge ${m.ionizing ? 'amber' : 'ok'}">${ic(m.ionizing ? 'radiation' : 'check')} ${m.ionizing ? 'Radiación ionizante' : 'Sin radiación ionizante'}</span></p>
    ${eq.map(i => figure(i, { caption: imgSync(i)?.finding })).filter(Boolean).map(f => `<div class="block">${f}</div>`).join('')}
    ${block('Cómo se forma la imagen', prose(m.principle), 'info')}
    ${block('Equipo', m.equipment?.length ? table(['Componente', 'Función'], m.equipment.map(x => [x.part, x.role])) : '', 'monitor')}
    ${block('Parámetros que manejás', m.parameters?.length ? table(['Parámetro', 'Efecto'], m.parameters.map(x => [x.name, x.effect])) : '', 'sliders-horizontal')}
    ${block('Cómo se ven los tejidos', m.density?.length ? table(['Tejido', 'Aspecto'], m.density.map(x => [x.tissue, x.look])) : '', 'contrast')}
    ${block('Indicaciones típicas', bul(m.uses), 'list')}
    ${block('Fortalezas', bul(m.strengths, 'check'), 'check', 'ok')}
    ${block('Limitaciones', bul(m.limits, 'warn'), 'triangle-alert', 'amber')}
    ${block('Tu rol', bul(m.techRole), 'person-standing')}
    ${block('Seguridad', bul(m.safety, 'warn'), 'shield', 'amber')}
    ${m.dose ? block('Dosis orientativa', `<p class="small">${esc(m.dose)}</p>`, 'activity') : ''}`);
}

async function rxList(state = {}) {
  const d = await data('rx'); if (!d) return missing();
  setTop('Posiciones Rx', true);
  const reg = state.reg || 'todas', q = state.q || '';
  const list = d.projections.filter(p => (reg === 'todas' || p.region === reg) && (!q || norm(p.name + ' ' + (p.aka || '')).includes(norm(q))));
  page(`${head('Radiología convencional', 'Incidencias', `${d.projections.length} proyecciones con posición, rayo central y criterios de calidad.`)}
    <div style="margin:14px 0 10px"><label class="search">${ic('search')}<input id="rxq" type="search" placeholder="Buscar incidencia…" value="${esc(q)}"></label></div>
    ${chips([['todas', 'Todas'], ...d.regions.map(r => [r.id, r.name])], reg)}
    <div class="rows" id="rxrows">${list.map(p => row(`#/estudio/rx/${p.id}`, p.name, p.centralRay, (S.seen[p.id] ? '<i class="dot" title="Vista"></i>' : '<i class="dot" style="background:var(--surface3)"></i>'))).join('') || '<p class="empty">Sin resultados</p>'}</div>
    <p class="tiny muted" style="margin-top:12px">Valores de técnica orientativos para adulto de contextura media en sistema digital. Seguí siempre el protocolo de tu servicio.</p>`);
  view.onclick = e => { const c = e.target.closest('[data-chip]'); if (c) rxList({ reg: c.dataset.chip, q }); };
  const inp = $('#rxq'); inp.oninput = () => { rxList({ reg, q: inp.value }); const n = $('#rxq'); n.focus(); n.setSelectionRange(n.value.length, n.value.length); };
}
async function rxDetail(id) {
  const d = await data('rx'); const p = d?.projections.find(x => x.id === id); if (!p) return missing();
  setTop(p.name, true);
  if (!S.seen[id]) { S.seen[id] = 1; save(); }
  const idx = d.projections.indexOf(p), nx = d.projections[idx + 1], pv = d.projections[idx - 1];
  page(`${head(d.regions.find(r => r.id === p.region)?.name || '', p.name, p.aka)}
    ${p.image ? `<div class="block">${figure(p.image)}</div>` : ''}
    <div class="block"><div class="card" style="border-color:var(--accent);background:var(--accent-soft)"><p class="eyebrow" style="color:var(--accent)">Rayo central</p><p style="font-weight:600;margin-top:3px">${esc(p.centralRay)}</p></div></div>
    <div class="block">${kv([['Receptor', p.receptor, true], ['DFP', p.dfp], ['Respiración', p.respiration], ['kV', p.kv], ['mAs', p.mas], ['Colimación', p.collimation, true]])}</div>
    ${p.view3d ? `<div class="block"><a class="btn ghost block" href="#/atlas?p=${esc(p.id)}">${ic('radiation')}Ver en 3D desde el tubo</a></div>` : ''}
    ${block('Posición del paciente', steps(p.position), 'person-standing')}
    ${block('Criterios de calidad', bul(p.criteria, 'check'), 'check', 'ok')}
    ${block('Errores frecuentes', (p.errors || []).map(e => `<div class="fix"><b>${esc(e.issue)}</b><span>${esc(e.fix)}</span></div>`).join(''), 'triangle-alert', 'amber')}
    ${block('En la práctica', bul(p.tips), 'zap')}
    ${block('Indicaciones', bul(p.indications), 'list')}
    ${noteBlock(p.id)}
    <div class="grid" style="grid-template-columns:1fr 1fr;margin-top:18px">${pv ? `<a class="btn ghost sm" href="#/estudio/rx/${pv.id}">${ic('chevron-left')}<span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(pv.name)}</span></a>` : '<span></span>'}${nx ? `<a class="btn ghost sm" href="#/estudio/rx/${nx.id}"><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(nx.name)}</span>${ic('chevron-right')}</a>` : ''}</div>`);
  bindNote(p.id);
}

const artifacts = list => `<div class="rows">${(list || []).map(a => acc(a.name, `${a.look ? `<p class="small"><b>Cómo se ve: </b>${esc(a.look)}</p>` : ''}<p class="small" style="margin-top:6px"><b>Causa: </b>${esc(a.cause)}</p><p class="small" style="margin-top:6px"><b>Cómo corregirlo: </b>${esc(a.fix)}</p>`)).join('')}</div>`;
const protoRows = (list, base, tab) => { const by = {}; list.forEach(p => (by[p.region] ||= []).push(p)); return Object.entries(by).map(([r, ps]) => `<p class="eyebrow" style="margin:16px 0 8px">${esc(REG[r] || r)}</p><div class="rows">${ps.map(p => row(`${base}/${p.id}`, p.name, (p.indications || []).join(' · '), thumb(p.image))).join('')}</div>`).join(''); };

async function tc(tab = 'protocolos', id) {
  const d = await data('tc'); if (!d) return missing();
  if (tab === 'p') {
    const p = d.protocols.find(x => x.id === id); if (!p) return missing();
    setTop(p.name, true); const c = p.contrast || {};
    const wins = (p.windows || []).map(n => d.windows.find(w => w.name === n) || { name: n });
    return page(`${head('Protocolo de TC · ' + (REG[p.region] || ''), p.name)}
      ${p.image ? `<div class="block">${figure(p.image)}</div>` : ''}
      <div class="block">${kv([['Posición', p.position, true], ['Topograma', p.topogram], ['Respiración', p.breath], ['Rango de barrido', p.range, true]])}</div>
      ${block('Contraste', c.use ? kv([['Volumen', c.volume], ['Caudal', c.rate], ['Acceso', c.access], ['Lavado salino', c.saline], ['Oral', c.oral, true]]) + (c.phases?.length ? `<div style="margin-top:10px">${table(['Fase', 'Retardo'], c.phases.map(f => [f.name, f.delay]), [1])}</div>` : '') : `<p class="small"><span class="badge">Sin contraste endovenoso</span>${c.oral ? ' ' + esc(c.oral) : ''}</p>`, 'syringe', 'amber')}
      ${block('Parámetros', kv([['kV', p.params?.kv], ['mAs', p.params?.mas], ['Espesor', p.params?.slice, true], ['Pitch', p.params?.pitch], ['Filtro (kernel)', p.params?.kernel]]), 'sliders-horizontal')}
      ${block('Reconstrucciones', bul(p.recon), 'layers')}
      ${wins.length ? block('Ventanas', table(['Ventana', 'Nivel', 'Ancho'], wins.map(w => [w.name, w.wl ?? '—', w.ww ?? '—']), [1, 2]), 'contrast') : ''}
      ${block('Preparación', bul(p.prep), 'clipboard-check')}
      ${block('Indicaciones', bul(p.indications), 'list')}
      ${block('En la práctica', bul(p.tips), 'zap')}
      ${block('Cuidado con', bul(p.pitfalls, 'warn'), 'triangle-alert', 'amber')}
      <p class="tiny muted" style="margin-top:14px">Valores orientativos: cada equipo y cada servicio tienen su protocolo.</p>`);
  }
  setTop('Tomografía', true);
  const body = {
    protocolos: () => protoRows(d.protocols, '#/estudio/tc/p'),
    fundamentos: () => d.basics.map(basicsCard).join(''),
    ventanas: () => `${table(['Ventana', 'Nivel', 'Ancho', 'Uso'], d.windows.map(w => [w.name, w.wl, w.ww, w.use]), [1, 2])}<a class="btn ghost block" style="margin-top:12px" href="#/mas/tool/ventana">${ic('contrast')}Probar la ventana en la escala Hounsfield</a>`,
    artefactos: () => `${['tc-artefacto-metal', 'tc-artefacto-movimiento'].map(i => figure(i, { caption: imgSync(i)?.finding })).filter(Boolean).map(f => `<div style="margin-bottom:12px">${f}</div>`).join('')}${artifacts(d.artifacts)}`,
  };
  page(`${head('Estudio', 'Tomografía computada')}<div style="margin-top:12px">${chips([['protocolos', 'Protocolos'], ['fundamentos', 'Fundamentos'], ['ventanas', 'Ventanas'], ['artefactos', 'Artefactos']], tab)}</div>${(body[tab] || body.protocolos)()}`);
  view.onclick = e => { const c = e.target.closest('[data-chip]'); if (c) location.replace('#/estudio/tc/' + c.dataset.chip); };
}

async function rm(tab = 'protocolos', id) {
  const d = await data('rm'); if (!d) return missing();
  if (tab === 'p') {
    const p = d.protocols.find(x => x.id === id); if (!p) return missing();
    setTop(p.name, true);
    return page(`${head('Protocolo de RM · ' + (REG[p.region] || ''), p.name)}
      ${p.image ? `<div class="block">${figure(p.image)}</div>` : ''}
      <div class="block">${kv([['Bobina', p.coil, true], ['Posición', p.position, true], ['Centrado', p.center, true], ['Duración', p.duration], ['Contraste', p.contrast, true]])}</div>
      ${block('Secuencias', table(['Secuencia', 'Para qué'], (p.sequences || []).map(s => [s.name, s.purpose])), 'layers')}
      ${block('Indicaciones', bul(p.indications), 'list')}
      ${block('En la práctica', bul(p.tips), 'zap')}
      ${block('Cuidado con', bul(p.pitfalls, 'warn'), 'triangle-alert', 'amber')}
      <div class="block"><div class="note">${ic('magnet')}<span>Antes de entrar a la sala: cuestionario de seguridad completo y firmado. <a href="#/estudio/rm/seguridad">Ver seguridad en RM</a></span></div></div>`);
  }
  setTop('Resonancia', true);
  const s = d.safety || {};
  const body = {
    protocolos: () => protoRows(d.protocols, '#/estudio/rm/p'),
    secuencias: () => { const fam = {}; d.sequences.forEach(q => (fam[q.family] ||= []).push(q)); return `${['rm-cerebro-t1-axial', 'rm-cerebro-t2-axial', 'rm-cerebro-flair'].some(imgSync) ? `<div class="grid" style="grid-template-columns:repeat(3,1fr);margin-bottom:6px">${['rm-cerebro-t1-axial', 'rm-cerebro-t2-axial', 'rm-cerebro-flair'].map((i, k) => imgSync(i) ? `<button class="figure" data-view="${i}" data-title="${['T1', 'T2', 'FLAIR'][k]}"><img src="${imgSync(i).file}" alt="" style="aspect-ratio:1;object-fit:cover"><span class="badge" style="position:absolute;left:6px;bottom:6px;background:#000a;color:#fff">${['T1', 'T2', 'FLAIR'][k]}</span></button>` : '').join('')}</div><p class="credit" style="margin-bottom:8px">Imágenes: Wikimedia Commons (ver Créditos).</p>` : ''}` + Object.entries(fam).map(([f, qs]) => `<p class="eyebrow" style="margin:16px 0 8px">${esc(f)}</p><div class="rows">${qs.map(q => acc(q.name, `${kv([['Líquido', q.look?.liquido], ['Grasa', q.look?.grasa], ['Sustancia blanca', q.look?.sustanciaBlanca, true], ['Otros', q.look?.otros, true]])}<div style="margin-top:10px">${bul(q.uses)}</div>${q.note ? `<p class="small muted">${esc(q.note)}</p>` : ''}`)).join('')}</div>`).join(''); },
    fundamentos: () => d.basics.map(basicsCard).join(''),
    seguridad: () => `<div class="note" style="margin-bottom:12px">${ic('triangle-alert')}<span>El imán está siempre encendido. Nada ni nadie entra a la sala sin cribado, aunque el equipo no esté adquiriendo.</span></div>
      ${block('Zonas', table(['Zona', 'Descripción'], (s.zones || []).map(z => [z.zone, z.desc])), 'shield')}
      ${block('Etiquetas de los dispositivos', table(['Etiqueta', 'Significado'], (s.labels || []).map(z => [z.label, z.desc])), 'info')}
      ${block('Cuestionario de cribado', bul(s.screening, 'check'), 'clipboard-check', 'ok')}
      ${block('Implantes y situaciones', `<div class="rows">${(s.implants || []).map(i => acc(i.item, `<p class="small"><b>${esc(i.status)}</b></p>${i.note ? `<p class="small muted" style="margin-top:4px">${esc(i.note)}</p>` : ''}`)).join('')}</div>`, 'magnet', 'amber')}
      ${block('Emergencias', `<div class="rows">${(s.emergencies || []).map(i => acc(i.title, `<p class="small">${esc(i.what)}</p><div style="margin-top:8px">${steps(i.do)}</div>`)).join('')}</div>`, 'triangle-alert', 'bad')}`,
    artefactos: () => `${[].map(i => figure(i, { caption: imgSync(i)?.finding })).filter(Boolean).map(f => `<div style="margin-bottom:12px">${f}</div>`).join('')}${artifacts(d.artifacts)}`,
  };
  page(`${head('Estudio', 'Resonancia magnética')}<div style="margin-top:12px">${chips([['protocolos', 'Protocolos'], ['secuencias', 'Secuencias'], ['fundamentos', 'Fundamentos'], ['seguridad', 'Seguridad'], ['artefactos', 'Artefactos']], tab)}</div>${(body[tab] || body.protocolos)()}`);
  view.onclick = e => { const c = e.target.closest('[data-chip]'); if (c) location.replace('#/estudio/rm/' + c.dataset.chip); };
}

async function proteccion(tab = 'principios') {
  const d = await data('proteccion'); if (!d) return missing();
  setTop('Radioprotección', true);
  const body = {
    principios: () => d.principles.map(basicsCard).join(''),
    limites: () => `${table(['Quién', 'Magnitud', 'Límite'], d.limits.map(l => [l.who, l.quantity, l.limit]))}${d.limits.filter(l => l.note).map(l => `<p class="small muted" style="margin-top:8px">${esc(l.note)}</p>`).join('')}${d.note ? `<p class="small muted" style="margin-top:8px">${esc(d.note)}</p>` : ''}`,
    dosis: () => `${table(['Estudio', 'mSv', 'Equivale a'], d.doses.map(x => [x.exam, x.msv, x.equiv]), [1])}<p class="tiny muted" style="margin-top:8px">Dosis efectivas típicas publicadas; varían según equipo, técnica y paciente.</p>`,
  };
  page(`${head('Estudio', 'Radioprotección')}<div style="margin-top:12px">${chips([['principios', 'Principios'], ['limites', 'Límites de dosis'], ['dosis', 'Dosis típicas']], tab)}</div>${(body[tab] || body.principios)()}`);
  view.onclick = e => { const c = e.target.closest('[data-chip]'); if (c) location.replace('#/estudio/proteccion/' + c.dataset.chip); };
}
// ---------- mamografía
const mErr = list => (list || []).map(e => typeof e === 'string' ? `<div class="fix"><span>${esc(e)}</span></div>` : `<div class="fix"><b>${esc(e.issue || e.name || e.error || '')}</b><span>${esc(e.fix || e.detail || e.desc || '')}</span></div>`).join('');
const mCard = x => typeof x === 'string' ? `<div class="card" style="margin-bottom:10px"><p>${esc(x)}</p></div>` : basicsCard({ title: x.title || x.name || '', body: [].concat(x.body || x.desc || x.detail || []), bullets: x.bullets || x.points || x.tips || [] });
const MAMO_TABS = [['bases', 'Bases'], ['proyecciones', 'Proyecciones'], ['calidad', 'Calidad'], ['birads', 'BI-RADS'], ['hallazgos', 'Hallazgos'], ['artefactos', 'Artefactos'], ['especiales', 'Casos especiales'], ['control', 'Control de calidad']];
async function mamografia(tab = 'bases', id) {
  const d = await data('mamo'); if (!d) return missing();
  if (tab === 'p') {
    const p = (d.projections || []).find(x => x.id === id); if (!p) return missing();
    setTop(p.abbr || p.name, true);
    if (!S.seen['mamo-' + p.id]) { S.seen['mamo-' + p.id] = 1; save(); }
    page(`${head(p.type === 'basica' ? 'Proyección básica' : 'Proyección complementaria', p.name, p.purpose)}
      ${p.beam ? `<div class="block"><div class="card" style="border-color:var(--accent);background:var(--accent-soft)"><p class="eyebrow" style="color:var(--accent)">Haz y angulación</p><p style="font-weight:600;margin-top:3px">${esc(p.beam)}</p></div></div>` : ''}
      ${block('Posicionamiento', steps(p.position), 'person-standing')}
      ${block('Compresión', p.compression ? prose(p.compression) : '', 'sliders-horizontal')}
      ${block('Criterios de calidad', bul(p.criteria, 'check'), 'check', 'ok')}
      ${block('Errores frecuentes', mErr(p.errors), 'triangle-alert', 'amber')}
      ${block('En la práctica', p.tip ? prose(p.tip) : '', 'zap')}`);
    return;
  }
  setTop('Mamografía', true);
  const projs = d.projections || [];
  const group = (t, title) => { const l = projs.filter(p => p.type === t); return l.length ? `<p class="eyebrow" style="margin:16px 0 8px">${title}</p><div class="rows">${l.map(p => row(`#/estudio/mamografia/p/${p.id}`, `${p.abbr ? p.abbr + ' · ' : ''}${p.name}`, p.purpose, S.seen['mamo-' + p.id] ? '<i class="dot" title="Vista"></i>' : '<i class="dot off"></i>')).join('')}</div>` : ''; };
  const b = d.birads || {};
  const body = {
    bases: () => `${d.intro ? `<div class="block">${prose(d.intro)}</div>` : ''}<div class="block"><a class="btn ghost block" href="#/atlas?sex=f&hide=HRA_fat_L,HRA_fat_R&s=HRA_mammary_lobes_L">${ic('bone')}Ver la anatomía de la mama en 3D</a></div>${(d.basics || []).map(mCard).join('')}`,
    proyecciones: () => group('basica', 'Básicas') + group('complementaria', 'Complementarias'),
    calidad: () => (d.quality || []).map(mCard).join(''),
    birads: () => `${b.note ? `<div class="block"><div class="note">${ic('info')}<span>${esc(b.note)}</span></div></div>` : ''}
      <p class="eyebrow" style="margin:16px 0 8px">Categorías</p><div class="rows">${(b.categories || []).map((c, i) => acc(`${c.cat} · ${c.name}`, `<p class="small">${esc(c.meaning)}</p><p class="small" style="margin-top:6px"><b>Conducta: </b>${esc(c.action)}</p>`, i === 0)).join('')}</div>
      ${b.density?.length ? `<p class="eyebrow" style="margin:16px 0 8px">Densidad mamaria</p>${table(['Tipo', 'Patrón', 'Descripción'], b.density.map(x => [x.cat, x.name, x.desc]))}` : ''}`,
    hallazgos: () => (d.findings || []).map(mCard).join(''),
    artefactos: () => artifacts(d.artifacts),
    especiales: () => (d.special || []).map(mCard).join(''),
    control: () => `<div class="rows">${(d.qc || []).map(q => acc(q.test, `${kv([['Frecuencia', q.freq], ['Responsable', q.who]])}<p class="small" style="margin-top:8px">${esc(q.detail || '')}</p>`)).join('')}</div>`,
  };
  page(`${head('Estudio', 'Mamografía', 'Técnica, posicionamiento, calidad y lectura básica para preparar el examen.')}
    <div style="margin-top:12px">${chips(MAMO_TABS, body[tab] ? tab : 'bases')}</div>${(body[tab] || body.bases)()}
    <section class="sec"><div class="grid" style="grid-template-columns:1fr 1fr"><a class="btn ghost sm" href="#/practica/quiz/mamografia">${ic('clipboard-check')}Preguntas</a><a class="btn ghost sm" href="#/practica">${ic('stethoscope')}Casos</a></div></section>`);
  view.onclick = e => { const c = e.target.closest('[data-chip]'); if (c) location.replace('#/estudio/mamografia/' + c.dataset.chip); };
}
// ---------- secciones genéricas (content/sec_<id>.json)
const sErr = list => (list || []).map(e => { const t = typeof e === 'string' ? e : `${e.issue || e.name || ''}: ${e.fix || e.detail || ''}`; const i = t.indexOf(': '); return i > 0 && i < 90 ? `<div class="fix"><b>${esc(t.slice(0, i))}</b><span>${esc(t.slice(i + 2))}</span></div>` : `<div class="fix"><span>${esc(t)}</span></div>`; }).join('');
async function seccion(id, tab, sub) {
  const d = await data('sec_' + id); if (!d) return missing();
  const tabs = d.tabs || [];
  if (tab === 'e') {
    let st, T; for (const t of tabs) if (t.type === 'studies') { const x = (t.items || []).find(i => i.id === sub); if (x) { st = x; T = t; break; } }
    if (!st) return missing();
    setTop(d.title, true);
    const key = `s-${id}-${st.id}`; if (!S.seen[key]) { S.seen[key] = 1; save(); }
    const its = T.items, ix = its.indexOf(st), pv = its[ix - 1], nx = its[ix + 1];
    page(`${head((T.groups || []).find(g => g.id === st.group)?.name || d.title, st.name, st.aka)}
      <div class="block"><div class="card" style="border-color:var(--accent);background:var(--accent-soft)"><p class="eyebrow" style="color:var(--accent)">Para qué sirve</p><p style="margin-top:3px;line-height:1.5">${esc(st.purpose || '')}</p></div></div>
      ${block('Indicaciones', bul(st.indications), 'list')}
      ${block('Contraindicaciones y precauciones', bul(st.contra), 'triangle-alert', 'amber')}
      ${block('Preparación', bul(st.prep), 'clipboard-check')}
      ${block('Equipo y materiales', bul(st.materials), 'settings')}
      ${block('Procedimiento', steps(st.steps), 'person-standing')}
      ${block('Imágenes que se obtienen', steps(st.images), 'image')}
      ${block('Criterios de calidad', bul(st.criteria, 'check'), 'check', 'ok')}
      ${block('Errores frecuentes', sErr(st.errors), 'triangle-alert', 'amber')}
      ${block('Radioprotección', bul(st.protection), 'shield')}
      ${block('Después del estudio', bul(st.aftercare), 'heart-pulse')}
      ${block('En la práctica', st.tip ? prose(st.tip) : '', 'zap')}
      <div class="grid" style="grid-template-columns:minmax(0,1fr) minmax(0,1fr);margin-top:18px">${pv ? `<a class="btn ghost sm" style="min-width:0" href="#/estudio/s/${id}/e/${pv.id}">${ic('chevron-left')}<span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(pv.name)}</span></a>` : '<span></span>'}${nx ? `<a class="btn ghost sm" style="min-width:0" href="#/estudio/s/${id}/e/${nx.id}"><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(nx.name)}</span>${ic('chevron-right')}</a>` : ''}</div>`);
    return;
  }
  setTop(d.title, true);
  const T = tabs.find(t => t.id === tab) || tabs[0]; if (!T) return missing();
  const render = {
    cards: t => `${t.intro ? `<div class="block">${prose(t.intro)}</div>` : ''}${(t.items || []).map(mCard).join('')}`,
    studies: t => { const rows = l => `<div class="rows">${l.map(x => row(`#/estudio/s/${id}/e/${x.id}`, x.name, x.aka || x.purpose, S.seen[`s-${id}-${x.id}`] ? '<i class="dot" title="Vista"></i>' : '<i class="dot off"></i>')).join('')}</div>`; const its = t.items || []; const gs = (t.groups || []).filter(g => its.some(x => x.group === g.id)); const rest = its.filter(x => !gs.some(g => g.id === x.group));
      return `${t.intro ? `<div class="block">${prose(t.intro)}</div>` : ''}${gs.map(g => `<p class="eyebrow" style="margin:16px 0 8px">${esc(g.name)}</p>${rows(its.filter(x => x.group === g.id))}`).join('')}${rest.length ? `<div style="margin-top:14px">${rows(rest)}</div>` : ''}`; },
    table: t => `${t.intro ? `<div class="block">${prose(t.intro)}</div>` : ''}<div class="tfix" style="margin-top:12px">${table(t.heads || [], t.rows || [])}</div>${t.note ? `<p class="small muted" style="margin-top:8px">${esc(t.note)}</p>` : ''}`,
    artifacts: t => `<div style="margin-top:12px">${artifacts(t.items)}</div>`,
  };
  page(`${head('Estudio', d.title, d.lead)}
    <div style="margin-top:12px">${chips(tabs.map(t => [t.id, t.name]), T.id)}</div>${(render[T.type] || render.cards)(T)}
    <section class="sec"><div class="grid" style="grid-template-columns:1fr 1fr"><a class="btn ghost sm" href="#/practica/quiz/${id}">${ic('clipboard-check')}Preguntas</a><a class="btn ghost sm" href="#/practica">${ic('stethoscope')}Casos</a></div></section>`);
  view.onclick = e => { const c = e.target.closest('[data-chip]'); if (c) location.replace(`#/estudio/s/${id}/${c.dataset.chip}`); };
}
async function contraste() {
  const d = await data('proteccion'); const c = d?.contrast; if (!c) return missing();
  setTop('Contraste', true);
  const io = c.iodinated || {}, gd = c.gadolinium || {}, ex = io.extravasation || {};
  page(`${head('Estudio', 'Medios de contraste', 'La indicación y la premedicación las define el médico; vos preparás, controlás y detectás.')}
    <section class="sec"><h3 class="h-lg">Contraste yodado</h3>
      ${block('Qué es', prose(io.body) + bul(io.types), 'info')}
      ${block('Antes de inyectar, preguntá', bul(io.screening, 'check'), 'clipboard-check', 'ok')}
      ${block('Función renal', bul(io.renal), 'droplet')}
      ${io.metformin ? block('Metformina', `<p class="small">${esc(io.metformin)}</p>`, 'info') : ''}
      ${block('Accesos y caudales', bul(c.access), 'syringe')}
      ${block('Reacciones adversas', `<div class="rows">${(io.reactions || []).map((r, i) => acc(r.grade, `<p class="eyebrow">Signos</p>${bul(r.signs)}<p class="eyebrow" style="margin-top:6px">Qué hacer</p>${steps(r.do)}`, i === 2)).join('')}</div>`, 'triangle-alert', 'bad')}
      ${block('Extravasación', `<p class="eyebrow">Signos</p>${bul(ex.signs)}<p class="eyebrow" style="margin-top:6px">Qué hacer</p>${steps(ex.do)}`, 'triangle-alert', 'amber')}
      ${io.premed ? block('Premedicación', `<p class="small">${esc(io.premed)}</p>`, 'info') : ''}
      <a class="btn ghost block" style="margin-top:14px" href="#/mas/tool/tfg">${ic('calculator')}Calcular TFGe</a></section>
    <section class="sec"><h3 class="h-lg">Gadolinio</h3>${block('Qué es', prose(gd.body), 'info')}${kv([['Dosis', gd.dose, true], ['Embarazo', gd.pregnancy, true]])}${block('Riesgos', bul(gd.risks, 'warn'), 'triangle-alert', 'amber')}</section>
    <section class="sec"><h3 class="h-lg">Contraste oral</h3>${prose(c.oral?.body)}</section>
    <section class="sec"><h3 class="h-lg">Bario</h3>${prose(c.barium?.body)}${block('Contraindicaciones', bul(c.barium?.contra, 'warn'), 'triangle-alert', 'amber')}</section>`);
}
async function paciente() {
  const d = await data('proteccion'); if (!d?.patient) return missing();
  setTop('Atención al paciente', true);
  page(`${head('Estudio', 'Atención al paciente')}<section class="sec">${d.patient.map(basicsCard).join('')}</section>`);
}
async function glosario() {
  const d = await data('glossary'); if (!d) return missing();
  setTop('Glosario', true);
  page(`${head('Estudio', 'Glosario', `${d.terms.length} términos`)}<div style="margin:14px 0"><label class="search">${ic('search')}<input id="gq" type="search" placeholder="Buscar término…"></label></div><div class="rows" id="gl"></div>`);
  const draw = q => { const l = d.terms.filter(t => !q || norm(t.term + ' ' + t.def).includes(norm(q))); $('#gl').innerHTML = l.map(t => `<div class="row" style="display:block"><b style="font-size:0.9062rem;font-weight:700">${esc(t.term)}</b><p class="small muted" style="margin-top:2px">${esc(t.def)}</p></div>`).join('') || '<p class="empty">Sin resultados</p>'; };
  draw(''); $('#gq').oninput = e => draw(e.target.value);
}

// ===================== MÁS
async function creditos() {
  setTop('Créditos', true);
  const im = Object.values(await images()).filter(i => !i.qc || i.real);
  const vols = (await locJson('vol_index', 'vol/index.json').catch(() => null))?.volumes || [];
  page(`${head('Más', 'Créditos y licencias')}
    <section class="sec"><div class="card"><h3 class="h-md">Modelo anatómico 3D</h3><p class="small muted" style="margin-top:6px">BodyParts3D, © The Database Center for Life Science, bajo licencia CC Atribución-CompartirIgual 2.1 Japón. Las mallas fueron simplificadas y agrupadas por capas para esta aplicación; la versión derivada se comparte bajo la misma licencia.</p><p class="small muted" style="margin-top:8px">Capa de ligamentos y articulaciones: Z-Anatomy (Gauthier Kervyn y colaboradores, a partir de BodyParts3D), bajo licencia CC Atribución-CompartirIgual 4.0. Las mallas fueron alineadas con el modelo y simplificadas; la versión derivada se comparte bajo la misma licencia. <a href="https://github.com/Z-Anatomy/Models-of-human-anatomy" target="_blank" rel="noopener">Fuente</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/deed.es" target="_blank" rel="noopener">Licencia</a></p><p class="small muted" style="margin-top:6px">Órganos femeninos (modelo «Mujer»): HuBMAP CCF 3D Reference Object Library, Visible Human Female (Human Reference Atlas, HuBMAP Consortium), bajo licencia CC Atribución 4.0. Las mallas fueron alineadas con el modelo base y simplificadas; su ubicación es aproximada. <a href="https://github.com/hubmapconsortium/ccf-3d-reference-object-library" target="_blank" rel="noopener">Fuente</a> · <a href="https://creativecommons.org/licenses/by/4.0/deed.es" target="_blank" rel="noopener">Licencia</a></p><p class="small" style="margin-top:6px"><a href="https://creativecommons.org/licenses/by-sa/2.1/jp/deed.es" target="_blank" rel="noopener">Ver la licencia</a></p></div></section>
    ${vols.length ? `<section class="sec"><div class="sec-h"><h3 class="h-md">Estudios del visor de cortes (${vols.length})</h3></div><div class="rows">${vols.map(v => `<a class="row" href="${esc(v.source)}" target="_blank" rel="noopener"><span class="rt"><b>${esc(v.title)}</b><span>${esc(v.credit || '')} · ${esc(v.license || '')}</span><span>${esc(v.citation || '')}</span></span></a>`).join('')}</div><p class="tiny muted" style="margin-top:8px">Estudios anonimizados y reducidos para el teléfono. Sirven para estudiar anatomía y ventanas, no para diagnóstico.</p></section>` : ''}
    <section class="sec"><div class="sec-h"><h3 class="h-md">Imágenes (${im.length})</h3><span class="tiny muted">Wikimedia Commons</span></div><div class="rows">${im.map(i => `<a class="row" href="${esc(i.source)}" target="_blank" rel="noopener"><img class="thumb" src="${esc(i.file)}" alt="" loading="lazy"><span class="rt"><b>${esc(i.title || i.id)}</b><span>${esc(i.author || '')} · ${esc(i.license || '')}</span></span></a>`).join('')}</div></section>
    <section class="sec"><p class="small muted">Las radiografías reales con defecto del control de calidad figuran en esta lista con su autor. Las demás se generaron para Placa a partir de las radiografías normales: el defecto técnico está simulado digitalmente, con fines didácticos.</p></section>
    <section class="sec"><p class="small muted">Tipografía Inter (SIL OFL). Íconos Lucide (ISC). Motor 3D three.js (MIT).</p></section>`);
}
async function galeria(mod = 'todas') {
  setTop('Imágenes', true);
  const im = Object.values(await images());
  const mods = { todas: 'Todas', rx: 'Rx', tc: 'TC', rm: 'RM', mamo: 'Mamografía', eco: 'Ecografía', fluoro: 'Fluoroscopía' };
  const l = im.filter(i => i.modality !== 'equipo' && !i.qc && (mod === 'todas' || i.modality === mod));
  page(`${head('Más', 'Banco de imágenes', 'Tocá una imagen para ampliarla, invertirla o ajustar brillo y contraste.')}<div style="margin-top:12px">${chips(Object.entries(mods), mod)}</div>
    <div class="grid c2">${l.map(i => `<button class="figure" data-view="${esc(i.id)}"><img src="${esc(i.file)}" alt="${esc(i.finding)}" loading="lazy" style="aspect-ratio:1;object-fit:cover"><span style="position:absolute;left:0;right:0;bottom:0;padding:18px 8px 7px;background:linear-gradient(transparent,#000d);color:#fff;font-size:0.7188rem;text-align:left;line-height:1.3">${esc((i.finding || '').slice(0, 70))}</span></button>`).join('')}</div>`);
  view.onclick = e => { const c = e.target.closest('[data-chip]'); if (c) galeria(c.dataset.chip); };
}
function mas() {
  setTop('Más');
  page(`${head('Herramientas y ajustes', 'Más')}
    <section class="sec"><div class="grid c2">
      <a class="tile" href="#/mas/simulador"><span class="tic">${ic('sliders-horizontal')}</span><b>Simulador de exposición</b><span>kV, mAs, distancia y parrilla sobre una placa</span></a>
      <a class="tile" href="#/mas/cuaderno"><span class="tic">${ic('notebook')}</span><b>Mi cuaderno</b><span>Mis incidencias, técnicas y notas</span></a>
    </div></section>
    <section class="sec"><div class="sec-h"><h3 class="h-md">Calculadoras</h3></div>${toolsHub()}</section>
    <section class="sec"><div class="sec-h"><h3 class="h-md">Personalizar</h3></div><div class="card form">
      <label class="field"><span>Tu nombre</span><input class="inp" id="nm" type="text" maxlength="24" autocomplete="given-name" value="${esc(S.name)}"></label>
      <label class="field"><span>Fecha de tu examen</span><input class="inp" id="ex" type="date" value="${esc(S.exam)}"></label>
      <div class="field"><span>Tamaño del texto</span><div class="seg" id="txt">${Object.entries(TEXT).map(([k, v]) => `<button data-t="${k}" class="${k === textSize() ? 'on' : ''}">${v[0]}</button>`).join('')}</div></div>
      <div class="field" style="margin-bottom:0"><span>Idioma</span><div class="seg" id="lang" data-raw>${Object.entries(LANGS).map(([k, n]) => `<button data-l="${k}" class="${k === LANG ? 'on' : ''}" aria-pressed="${k === LANG}" lang="${k}">${n}</button>`).join('')}</div></div>
    </div></section>
    <section class="sec"><div class="rows">
      ${row('#/buscar', 'Buscar en toda la app', 'Incidencias, protocolos, términos y estructuras')}
      ${row('#/mas/copia', 'Copia de seguridad', 'Guardar o recuperar tu avance')}
      ${row('#/mas/imagenes', 'Banco de imágenes', 'Todas las placas, cortes y secuencias de la app')}
      ${row('#/estudio/glosario', 'Glosario', 'Términos y abreviaturas')}
      ${row('#/mas/creditos', 'Créditos y licencias', 'Modelo 3D, imágenes y estudios')}
      <button class="row" id="shr"><span class="rt"><b>Compartir Placa</b><span>Pasale el enlace a una compañera</span></span></button>
      <button class="row" id="inst"><span class="rt"><b>Instalar en el iPhone</b><span>Safari → Compartir → Agregar a inicio</span></span></button>
      <button class="row" id="rst"><span class="rt"><b style="color:var(--bad)">Borrar mi progreso</b><span>Preguntas, casos y racha</span></span></button>
    </div></section>
    <section class="sec"><div class="note">${ic('info')}<span>Material de estudio. No reemplaza los protocolos de tu servicio, la indicación médica ni las normas de la autoridad regulatoria.</span></div></section>`);
  $('#lang').onclick = e => { const b = e.target.closest('[data-l]'); if (b) setLang(b.dataset.l); };
  $('#nm').onchange = e => { S.name = e.target.value.trim(); save(); };
  $('#ex').onchange = e => { S.exam = e.target.value; save(); };
  $('#txt').onclick = e => { const b = e.target.closest('[data-t]'); if (!b) return; setText(b.dataset.t); $$('#txt button').forEach(x => x.classList.toggle('on', x === b)); };
  $('#shr').onclick = sharePlaca;
  $('#inst').onclick = () => toast('En Safari: Compartir → Agregar a inicio');
  $('#rst').onclick = () => { if (confirm('¿Borrar todo tu progreso? No se puede deshacer.')) { localStorage.removeItem('placa.v1'); location.reload(); } };
}
function missing() { setTop('Placa', true); page('<p class="empty">Este contenido todavía no está disponible.</p>'); }

// ===================== ROUTER
async function route() {
  const raw = location.hash.replace(/^#\/?/, ''); const [path, qs] = raw.split('?');
  const seg = path.split('/').filter(Boolean).map(decodeURIComponent); const params = Object.fromEntries(new URLSearchParams(qs || ''));
  scrolls[cur] = view.scrollTop; const key = location.hash; const back = scrolls[key]; cur = key;
  view.onclick = null;
  $$('a', nav).forEach(a => a.classList.toggle('on', a.dataset.k === (seg[0] || '')));
  const ni = NAV.findIndex(n => n[0] === (seg[0] || '')); nav.classList.toggle('none', ni < 0); if (ni >= 0) nav.style.setProperty('--i', ni);
  entering = true;
  await images();
  const [a, b, c, d] = seg;
  if (!a) await home();
  else if (a === 'atlas') { setTop('Atlas 3D'); await mountAtlas(view, params); }
  else if (a === 'estudio') {
    if (!b) await estudio();
    else if (b === 'modalidades') await modalidades(c);
    else if (b === 'rx') c ? await rxDetail(c) : await rxList();
    else if (b === 'tc') await tc(c, d);
    else if (b === 'rm') await rm(c, d);
    else if (b === 'proteccion') await proteccion(c);
    else if (b === 'mamografia') await mamografia(c, d);
    else if (b === 's') await seccion(c, d, seg[4]);
    else if (b === 'contraste') await contraste();
    else if (b === 'paciente') await paciente();
    else if (b === 'glosario') await glosario();
    else if (b === 'cortes') c ? await slicesView(c, { setTop, page, head }) : await slicesList({ setTop, page, head });
    else missing();
  }
  else if (a === 'practica') {
    if (!b) { setTop('Práctica'); await practiceHub(view, page, head); }
    else if (b === 'examen') { await examView({ setTop, page, head }); }
    else if (b === 'caso') { await caseView(c, { setTop, page }); }
    else if (b === 'quiz') { await quizView(c, { setTop, page }); }
    else if (b === 'tarjetas') { c ? await cardsSession(c, { setTop, page }) : await cardsHub({ setTop, page, head }); }
    else if (b === 'calidad') { c === 'quiz' ? await qualityQuiz({ setTop, page }) : await qualityHub({ setTop, page, head }); }
    else if (b === '3d') { setTop('Quiz 3D', true); await mountAtlas(view, { mode: 'quiz' }); }
  }
  else if (a === 'buscar') await buscar({ setTop, page, head });
  else if (a === 'mas') {
    if (!b) mas();
    else if (b === 'tool') toolView(c, { setTop, page, head });
    else if (b === 'creditos') await creditos();
    else if (b === 'simulador') await simulador({ setTop, page, head });
    else if (b === 'cuaderno') await cuaderno({ setTop, page, head });
    else if (b === 'copia') backup({ setTop, page, head });
    else if (b === 'imagenes') await galeria();
  }
  else missing();
  view.scrollTop = back || 0;
}

nav.innerHTML = NAV.map(([k, l, i]) => `<a href="#/${k}" data-k="${k}">${ic(i)}${l}</a>`).join('');
await ready;
window.addEventListener('hashchange', route);
route();
if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js').catch(() => {});
