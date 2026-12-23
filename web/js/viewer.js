// Visor de imágenes: zoom con pellizco, desplazamiento, inversión, brillo y contraste
import { esc, ic, imgSync, $ } from './core.js';

export function openViewer(id, opts = {}) {
  const i = imgSync(id); if (!i) return;
  const ov = $('#overlay');
  ov.innerHTML = `<div class="viewer" role="dialog" aria-label="Visor de imagen">
    <div class="v-top"><b>${esc(opts.title || '')}</b>
      <button class="iconbtn" data-a="inv" aria-label="Invertir">${ic('contrast')}</button>
      <button class="iconbtn" data-a="reset" aria-label="Restablecer">${ic('rotate-ccw')}</button>
      <button class="iconbtn" data-a="close" aria-label="Cerrar">${ic('x')}</button></div>
    <div class="stage"><img src="${esc(i.file)}" alt="" draggable="false"></div>
    <div class="v-bot">
      <label>Brillo <input type="range" min="40" max="220" value="100" data-f="b"></label>
      <label>Contraste <input type="range" min="40" max="260" value="100" data-f="c"></label>
      <p class="v-cred">${opts.hideFinding ? '' : esc(i.finding || '') + ' — '}${esc(i.author || '')} · ${esc(i.license || '')} · Wikimedia Commons</p>
    </div></div>`;
  const stage = $('.stage', ov), img = $('img', stage);
  let sc = 1, tx = 0, ty = 0, base = 1, inv = false, b = 100, c = 100;
  const apply = () => {
    img.style.transform = `translate(${tx}px,${ty}px) scale(${sc * base}) translate(-50%,-50%)`;
    img.style.filter = `${inv ? 'invert(1) ' : ''}brightness(${b}%) contrast(${c}%)`;
  };
  const fit = () => { base = Math.min(stage.clientWidth / i.w, stage.clientHeight / i.h); sc = 1; tx = ty = 0; apply(); };
  img.style.width = i.w + 'px'; img.style.height = i.h + 'px';
  fit();
  const pts = new Map(); let last = null;
  const mid = () => { const a = [...pts.values()]; return a.length < 2 ? null : { x: (a[0].x + a[1].x) / 2, y: (a[0].y + a[1].y) / 2, d: Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y) }; };
  const zoomAt = (f, cx, cy) => {
    const r = stage.getBoundingClientRect(); const px = cx - r.left - r.width / 2, py = cy - r.top - r.height / 2;
    const n = Math.max(1, Math.min(8, sc * f)); const k = n / sc;
    tx = px - (px - tx) * k; ty = py - (py - ty) * k; sc = n; if (sc === 1) tx = ty = 0; apply();
  };
  stage.addEventListener('pointerdown', e => { stage.setPointerCapture(e.pointerId); pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); last = mid(); });
  stage.addEventListener('pointermove', e => {
    if (!pts.has(e.pointerId)) return;
    const prev = pts.get(e.pointerId); pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pts.size === 1) { if (sc > 1) { tx += e.clientX - prev.x; ty += e.clientY - prev.y; apply(); } }
    else { const m = mid(); if (last && m) { zoomAt(m.d / last.d, m.x, m.y); tx += m.x - last.x; ty += m.y - last.y; apply(); } last = m; }
  });
  const up = e => { pts.delete(e.pointerId); last = mid(); };
  stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);
  stage.addEventListener('wheel', e => { e.preventDefault(); zoomAt(e.deltaY < 0 ? 1.15 : 0.87, e.clientX, e.clientY); }, { passive: false });
  let tap = 0;
  stage.addEventListener('click', e => { const t = performance.now(); if (t - tap < 300) zoomAt(sc > 1.5 ? 1 / sc : 2.5, e.clientX, e.clientY); tap = t; });
  const close = () => { ov.innerHTML = ''; window.removeEventListener('keydown', key); window.removeEventListener('resize', fit); };
  const key = e => { if (e.key === 'Escape') close(); };
  window.addEventListener('keydown', key); window.addEventListener('resize', fit);
  ov.querySelector('.v-top').addEventListener('click', e => {
    const a = e.target.closest('[data-a]')?.dataset.a; if (!a) return;
    if (a === 'close') close();
    if (a === 'inv') { inv = !inv; e.target.closest('button').classList.toggle('on', inv); apply(); }
    if (a === 'reset') { inv = false; b = c = 100; ov.querySelectorAll('input').forEach(x => x.value = 100); ov.querySelector('[data-a=inv]').classList.remove('on'); fit(); }
  });
  ov.querySelectorAll('input').forEach(x => x.addEventListener('input', () => { if (x.dataset.f === 'b') b = +x.value; else c = +x.value; apply(); }));
}
