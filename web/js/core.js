import { ICONS } from './icons.js';
import { LANG } from './i18n.js';

export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const ic = (n, cls = '') => `<svg class="ic ${cls}" viewBox="0 0 24 24" aria-hidden="true">${ICONS[n] || ''}</svg>`;
export const $ = (s, r = document) => r.querySelector(s);
export const $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const norm = s => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
export const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
export const today = () => new Date().toISOString().slice(0, 10);

// ---------- tamaño del texto: escala todo lo que está en rem (textos, recuadros, botones)
export const TEXT = { n: ['Normal', 100], g: ['Grande', 112.5], x: ['Muy grande', 125] };
export const textSize = () => { try { return TEXT[localStorage.getItem('placa.texto')] ? localStorage.getItem('placa.texto') : 'n'; } catch { return 'n'; } };
export const setText = k => { try { localStorage.setItem('placa.texto', k); } catch { /* sin espacio */ } document.documentElement.style.fontSize = TEXT[k][1] + '%'; };
document.documentElement.style.fontSize = TEXT[textSize()][1] + '%';

// ---------- progreso (nunca cambiar la clave: guarda el avance de Alejandra)
const KEY = 'placa.v1';
const base = () => ({ v: 1, theme: 'dark', name: 'Alejandra', exam: '', q: {}, cases: {}, seen: {}, fav: {}, days: {}, atlas3d: { ok: 0, n: 0 }, cal: {}, fc: {}, notes: {} });
export const S = (() => { try { return Object.assign(base(), JSON.parse(localStorage.getItem(KEY) || '{}')); } catch { return base(); } })();
export const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch { /* sin espacio */ } };
export const touchDay = () => { S.days[today()] = (S.days[today()] || 0) + 1; save(); };
export const streak = () => {
  let n = 0; const d = new Date();
  if (!S.days[today()]) d.setDate(d.getDate() - 1);
  while (S.days[d.toISOString().slice(0, 10)]) { n++; d.setDate(d.getDate() - 1); }
  return n;
};

// ---------- contenido
const cache = {};
export async function data(name) {
  if (!(name in cache)) {
    const es = () => fetch(`content/${name}.json`).then(r => r.ok ? r.json() : null).catch(() => null);
    // otro idioma: content/<idioma>/; si falta el archivo, queda el original en español
    cache[name] = LANG === 'es' ? es() : fetch(`content/${LANG}/${name}.json`).then(r => r.ok ? r.json() : es()).catch(es);
  }
  return cache[name];
}
let IMG = null;
export async function images() {
  if (!IMG) { const d = await data('images'); IMG = {}; for (const i of (d?.images || [])) IMG[i.id] = i; }
  return IMG;
}
export const imgSync = id => (IMG && IMG[id]) || null;

export function figure(id, opts = {}) {
  const i = imgSync(id); if (!i) return '';
  return `<div><button class="figure" data-view="${esc(id)}" aria-label="Ampliar imagen"><img src="${esc(i.file)}" alt="${esc(opts.alt || i.finding || '')}" loading="lazy"><span class="zoom">${ic('maximize')}</span></button>
  ${opts.caption ? `<p class="small muted" style="margin-top:6px">${esc(opts.caption)}</p>` : ''}
  <p class="credit">${esc(i.author || 'Wikimedia Commons')} · ${esc(i.license || '')} · Wikimedia Commons</p></div>`;
}

export function toast(msg) {
  const t = document.createElement('div'); t.className = 'toast'; t.textContent = msg; document.body.appendChild(t);
  setTimeout(() => t.remove(), 2200);
}

// ---------- pequeños constructores de HTML
export const bul = (a, cls = '') => a && a.length ? `<ul class="bul ${cls}">${a.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : '';
export const steps = a => a && a.length ? `<ol class="steps">${a.map(x => `<li>${esc(x)}</li>`).join('')}</ol>` : '';
export const prose = a => a && a.length ? `<div class="prose">${[].concat(a).map(x => `<p>${esc(x)}</p>`).join('')}</div>` : '';
export const block = (title, html, icon, cls = '') => html ? `<section class="block ${cls}"><h3>${icon ? ic(icon) : ''}${esc(title)}</h3>${html}</section>` : '';
export const kv = pairs => { const p = pairs.filter(x => x && x[1]); return p.length ? `<dl class="kv">${p.map(([k, v, full]) => `<div class="${full ? 'full' : ''}"><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join('')}</dl>` : ''; };
export const row = (href, title, sub, extra = '') => `<a class="row" href="${href}">${extra}<span class="rt"><b>${esc(title)}</b>${sub ? `<span>${esc(sub)}</span>` : ''}</span>${ic('chevron-right', 'chev')}</a>`;
export const acc = (title, html, open) => `<details class="acc"${open ? ' open' : ''}><summary>${esc(title)}${ic('chevron-right', 'chev')}</summary><div class="acc-b">${html}</div></details>`;
export const table = (heads, rows, numCols = []) => `<div class="card tight"><table class="table"><thead><tr>${heads.map(h => `<th>${esc(h)}</th>`).join('')}</tr></thead><tbody>${rows.map(r => `<tr>${r.map((c, i) => `<td class="${numCols.includes(i) ? 'num' : ''}">${esc(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
export const basicsCard = b => `<div class="card" style="margin-bottom:10px"><h3 class="h-md" style="margin-bottom:8px">${esc(b.title)}</h3>${prose(b.body)}${b.bullets?.length ? `<div style="margin-top:8px">${bul(b.bullets)}</div>` : ''}${b.hu ? `<div style="margin-top:10px">${table(['Tejido', 'UH'], b.hu.map(x => [x.tissue, x.hu]), [1])}</div>` : ''}${b.weights ? `<div style="margin-top:10px">${table(['Ponderación', 'TR', 'TE'], b.weights.map(x => [x.w, x.tr, x.te]))}</div>` : ''}</div>`;
