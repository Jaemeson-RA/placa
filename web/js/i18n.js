// Idioma de la app: español (original), francés e inglés.
// Los contenidos traducidos viven en content/<idioma>/ y los textos de la interfaz
// se traducen en el DOM con el diccionario i18n/<idioma>.json (clave = texto en español).
export const LANGS = { es: 'Español', fr: 'Français', en: 'English' };
const KEY = 'placa.idioma';
export const LANG = (() => { try { const l = localStorage.getItem(KEY); return l && l in LANGS ? l : 'es'; } catch { return 'es'; } })();
export const setLang = l => { if (!(l in LANGS) || l === LANG) return; try { localStorage.setItem(KEY, l); } catch { /* sin espacio */ } location.reload(); };
export const LOCALE = { es: 'es-AR', fr: 'fr-FR', en: 'en-US' }[LANG];

// JSON con textos: versión del idioma si existe, si no el original
export const locJson = async (name, url) => {
  if (LANG !== 'es') { try { const r = await fetch(`content/${LANG}/${name}.json`); if (r.ok) return await r.json(); } catch { /* sigue con el original */ } }
  return (await fetch(url)).json();
};

let EXACT = new Map(), PATS = [];
const NUM = '([+\\-−]?\\d[\\d.,]*\\s?%?)';
const squash = s => s.replace(/\s+/g, ' ').trim();

function load(d) {
  for (const [k, v] of Object.entries(d || {})) {
    if (typeof v !== 'string') continue;
    const key = squash(k);
    if (/\{(n|\d)\}/.test(key)) {
      // {n} = un número; {0}, {1}… = texto libre (nombre que viene del contenido)
      const kinds = [];
      const src = key.split(/(\{(?:n|\d)\})/).map(x => { const m = /^\{(n|\d)\}$/.exec(x); if (!m) return x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); kinds.push(m[1]); return m[1] === 'n' ? NUM : '(.+?)'; }).join('');
      PATS.push([new RegExp('^' + src + '$'), v, kinds]);
    } else EXACT.set(key, v);
  }
  PATS.sort((a, b) => b[0].source.length - a[0].source.length);
}

// Traduce un texto suelto; devuelve null si no está en el diccionario.
function look(text) {
  const core = squash(text);
  if (!core) return null;
  const hit = EXACT.get(core);
  if (hit !== undefined) return hit;
  if (core.length > 600) return null;
  const digit = /\d/.test(core);
  for (const [re, out, kinds] of PATS) {
    if (!digit && kinds.includes('n')) continue;
    const m = re.exec(core);
    if (!m) continue;
    const nums = [], free = {};
    kinds.forEach((k, i) => { if (k === 'n') nums.push(m[i + 1]); else free[k] = m[i + 1]; });
    let i = 0;
    return out.replace(/\{(n|\d)\}/g, (_, k) => k === 'n' ? (LANG === 'en' ? nums[i++].replace(/(\d),(\d)/g, '$1.$2') : nums[i++]) : (EXACT.get(free[k]) ?? free[k] ?? ''));
  }
  return null;
}

// Para textos armados en el código: t('Repasar {0}', nombre)
export function t(s, ...a) {
  const out = (LANG !== 'es' && look(s)) || s;
  return out.replace(/\{(\d)\}/g, (_, i) => a[+i] ?? '');
}

const ATTRS = ['placeholder', 'aria-label', 'title', 'alt'];
const done = new WeakMap();
function text(n) {
  const v = n.nodeValue;
  if (!v || done.get(n) === v) return;
  const p = n.parentNode;
  if (p && (p.nodeName === 'SCRIPT' || p.nodeName === 'STYLE' || p.nodeName === 'TEXTAREA' || (p.closest && p.closest('[data-raw]')))) return;
  const tr = look(v);
  if (tr === null) { done.set(n, v); return; }
  const out = v.match(/^\s*/)[0] + tr + v.match(/\s*$/)[0];
  done.set(n, out);
  if (out !== v) n.nodeValue = out;
}
function attrs(el) {
  for (const a of ATTRS) {
    const v = el.getAttribute(a); if (!v) continue;
    const tr = look(v); if (tr !== null && tr !== v) el.setAttribute(a, tr);
  }
}
function sweep(root) {
  if (root.nodeType === 3) return text(root);
  if (root.nodeType !== 1) return;
  attrs(root);
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
  for (let n = w.nextNode(); n; n = w.nextNode()) n.nodeType === 3 ? text(n) : attrs(n);
}

function watch() {
  sweep(document.body);
  new MutationObserver(list => {
    for (const m of list) {
      if (m.type === 'characterData') text(m.target);
      else if (m.type === 'attributes') attrs(m.target);
      else for (const n of m.addedNodes) sweep(n);
    }
  }).observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTRS });
  for (const f of ['confirm', 'alert']) { const o = window[f].bind(window); window[f] = s => o(look(String(s)) ?? s); }
  const tt = look(document.title); if (tt) document.title = tt;
}

document.documentElement.lang = LOCALE;
export const ready = LANG === 'es' ? Promise.resolve() : fetch(`i18n/${LANG}.json`).then(r => r.ok ? r.json() : {}).catch(() => ({})).then(d => { load(d); watch(); });
