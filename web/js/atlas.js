// Atlas 3D por capas — modelo BodyParts3D (CC BY-SA 2.1 JP) + ligamentos de Z-Anatomy (CC BY-SA 4.0)
// + órganos femeninos de HuBMAP CCF 3D Reference Object Library (CC BY 4.0), capa 'mujer'
import * as THREE from 'three';
import { locJson } from './i18n.js';
import { OrbitControls } from '../vendor/OrbitControls.js';

export const LAYERS = [
  { id: 'piel', name: 'Piel', order: 6 },
  { id: 'musculos', name: 'Músculos', order: 5 },
  { id: 'esqueleto', name: 'Esqueleto', order: 1 },
  { id: 'ligamentos', name: 'Ligamentos', order: 1.5 },
  { id: 'organos', name: 'Órganos', order: 2 },
  { id: 'mujer', name: 'Órganos femeninos', order: 2.2, sex: 'f' },
  { id: 'vasos', name: 'Corazón y vasos', order: 3 },
  { id: 'nervioso', name: 'Encéfalo', order: 4 },
];

export const SYS = {
  piel: { name: 'Piel', color: 0xd9ac92 },
  musculo: { name: 'Músculo', color: 0xa8453d },
  hueso: { name: 'Hueso', color: 0xe8e0cc },
  cartilago: { name: 'Cartílago', color: 0xbfd6dd },
  disco: { name: 'Disco intervertebral', color: 0x8fb6cb },
  ligamento: { name: 'Ligamento', color: 0xcfae7a },
  diente: { name: 'Diente', color: 0xf6f3ea },
  respiratorio: { name: 'Aparato respiratorio', color: 0xd99a9c },
  digestivo: { name: 'Aparato digestivo', color: 0xc58a5c },
  urinario: { name: 'Aparato urinario', color: 0xa8563c },
  genital: { name: 'Aparato genital', color: 0xc9a08f },
  mama: { name: 'Mama', color: 0xd9a39a },
  endocrino: { name: 'Sistema endocrino', color: 0xd7b04c },
  linfatico: { name: 'Sistema linfático', color: 0x86608f },
  sentidos: { name: 'Órganos de los sentidos', color: 0xe9e9ee },
  otro: { name: 'Otro', color: 0xb9b9b9 },
  arteria: { name: 'Arteria', color: 0xcf3c36 },
  vena: { name: 'Vena', color: 0x4170c2 },
  corazon: { name: 'Corazón', color: 0xb23b3b },
  encefalo: { name: 'Sistema nervioso central', color: 0xdfbdb2 },
};

// colores particulares por nombre (inglés) para que los órganos se distingan
// estructuras solo masculinas del modelo base: se ocultan en el modelo femenino
const MALE = /penis|epididymis|seminal vesicle|testis|prostate|^urinary bladder$|^urethra$/;

const TINT = [
  [/breast fat/, 0xe6cf9a], [/mammary lobes/, 0xd98a8a], [/lactiferous/, 0xf2ead6], [/areola|nipple/, 0xa9705f],
  [/ovary/, 0xead8c6], [/uterine tube|fallopian/, 0xdfb09e], [/vagina/, 0xd69c96],
  [/^(?!.*(vein|artery|ligament)).*(uter|cervi|cornua)/, 0xc4807a],
  [/liver/, 0x8c4a3a], [/gallbladder/, 0x5d8a4e], [/stomach/, 0xd9a08a], [/kidney/, 0x8f4a3c],
  [/spleen/, 0x6d3f55], [/pancrea/, 0xdcc07a], [/colon|rectum|appendix|taenia/, 0xc79a78],
  [/jejunum|ileum|duodenum/, 0xd8a890], [/bladder/, 0xd9c27e], [/trachea|bronchus/, 0xcfd9de],
  [/cerebellum/, 0xcf9f93], [/white matter/, 0xf0e4dc], [/pons|medulla|midbrain/, 0xd3b089],
  [/thalamus|caudate|putamen|pallidus|amygdala|hippocampus/, 0xb98f8a], [/diaphragm/, 0xb9655a],
];

// rugosidad por capa: hueso mate, órganos y vasos con brillo húmedo
const ROUGH = { piel: 0.7, musculos: 0.52, esqueleto: 0.62, ligamentos: 0.5, organos: 0.36, mujer: 0.36, vasos: 0.3, nervioso: 0.46 };

const XRAY_GAIN = { piel: 0.16, musculos: 0.05, esqueleto: 1.0, ligamentos: 0.1, organos: 0.3, mujer: 0.3, vasos: 0.5, nervioso: 0.32 };

const XRAY_VS = `
#include <clipping_planes_pars_vertex>
varying vec3 vN; varying vec3 vV;
void main(){
  vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
  vN = normalize(normalMatrix * normal);
  vV = normalize(-mvPosition.xyz);
  gl_Position = projectionMatrix * mvPosition;
  #include <clipping_planes_vertex>
}`;
const XRAY_FS = `
#include <clipping_planes_pars_fragment>
uniform vec3 uColor; uniform float uGain; uniform float uPow;
varying vec3 vN; varying vec3 vV;
void main(){
  #include <clipping_planes_fragment>
  float f = 1.0 - abs(dot(normalize(vN), normalize(vV)));
  float a = (0.06 + pow(f, uPow)) * uGain;
  gl_FragColor = vec4(uColor * a, a);
}`;

const BEAMS = {
  AP: [0, 0, 1], PA: [0, 0, -1], LAT_L: [-1, 0, 0], LAT_R: [1, 0, 0],
  OBL_RAO: [1, 0, -1], OBL_LAO: [-1, 0, -1], OBL_RPO: [1, 0, 1], OBL_LPO: [-1, 0, 1],
  AXIAL_SI: [0, 1, 0.001], AXIAL_IS: [0, -1, 0.001],
};

// regiones de enfoque: expresión sobre el nombre inglés de los huesos (+ margen en metros)
const FOCUS = {
  cabeza: [/frontal bone|occipital bone|mandible|parietal bone/, 0.03],
  cuello: [/cervical vertebra|^atlas$|^axis$|hyoid/, 0.07],
  'columna-cervical': [/cervical vertebra|^atlas$|^axis$/, 0.05],
  torax: [/rib$|sternum|thoracic vertebra|manubrium/, 0.03],
  'columna-dorsal': [/thoracic vertebra/, 0.05],
  abdomen: [/lumbar vertebra|twelfth rib|hip bone/, 0.02],
  'columna-lumbar': [/lumbar vertebra|sacrum/, 0.06],
  pelvis: [/hip bone|sacrum|coccy/, 0.03],
  hombro: [/right scapula|right clavicle/, 0.04],
  brazo: [/right humerus/, 0.04],
  antebrazo: [/right radius|right ulna/, 0.04],
  mano: [/right.*(metacarpal|phalanx of.*(finger|thumb|hand))/, 0.03],
  muslo: [/right femur/, 0.05],
  pierna: [/right tibia|right fibula/, 0.05],
  pie: [/right.*(metatarsal|calcaneus|talus|phalanx of.*toe|cuboid|cuneiform)/, 0.03],
  // articulaciones: extremo de un hueso
  codo: [/right humerus/, 0.09, 'bottom'],
  muneca: [/right radius/, 0.07, 'bottom'],
  cadera: [/right femur/, 0.11, 'top'],
  rodilla: [/right patella/, 0.09],
  tobillo: [/right talus/, 0.07],
};

export class Atlas {
  constructor(el, opts = {}) {
    this.el = el;
    this.onSelect = opts.onSelect || (() => {});
    this.onProgress = opts.onProgress || (() => {});
    this.onHistory = () => {};
    this.sex = 'm';        // 'm' modelo masculino, 'f' con órganos femeninos
    this.hist = [];        // estados anteriores (piezas ocultas + cámara) para el botón Volver
    this.onLandmark = opts.onLandmark || (() => {});
    this.lm = []; this.lmOn = false; this.lmSel = null;
    this.layers = {};      // id -> {group, meshes, loaded, visible, opacity}
    this.parts = new Map(); // id -> part
    this.index = null;
    this.selected = null;
    this.xray = false;
    this.mats = new Map();
    this.clip = new THREE.Plane(new THREE.Vector3(0, -1, 0), 10);
    this.clipOn = false;

    const r = this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
    r.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    r.localClippingEnabled = true;
    r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.05;
    el.appendChild(r.domElement);
    r.domElement.style.touchAction = 'none';

    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(32, 1, 0.02, 30);
    this.camera.position.set(0, 0.95, 4.6);
    this.scene.add(new THREE.HemisphereLight(0xffffff, 0x38424f, 0.5));
    // entorno de estudio (cúpula clara arriba, oscura abajo) para los reflejos de los materiales
    const pm = new THREE.PMREMGenerator(r), es = new THREE.Scene();
    es.add(new THREE.Mesh(new THREE.SphereGeometry(5, 24, 16), new THREE.ShaderMaterial({ side: THREE.BackSide,
      vertexShader: 'varying vec3 p; void main(){ p = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: 'varying vec3 p; void main(){ vec3 n = normalize(p); float t = n.y * .5 + .5; vec3 c = mix(vec3(.07,.09,.12), vec3(1.0,1.0,1.06), smoothstep(.2,.95,t)); c += vec3(1.6) * smoothstep(.86,.97, dot(n, normalize(vec3(.5,.6,.6)))); gl_FragColor = vec4(c, 1.0); }' })));
    this.scene.environment = pm.fromScene(es, 0.05).texture; pm.dispose();
    this.onMove = () => {}; this.onSettle = () => {}; this._dirtyAt = 0; this._hid = false;
    this.key = new THREE.DirectionalLight(0xffffff, 2.1);
    this.camera.add(this.key); this.key.position.set(0.6, 0.9, 1.2);
    this.rim = new THREE.DirectionalLight(0xbcd6ff, 0.75);
    this.camera.add(this.rim); this.rim.position.set(-0.9, 0.5, -1.2);
    this.scene.add(this.camera);
    // sombra de contacto bajo los pies
    const sc = document.createElement('canvas'); sc.width = sc.height = 128;
    const sx = sc.getContext('2d'), sg = sx.createRadialGradient(64, 64, 4, 64, 64, 64);
    sg.addColorStop(0, 'rgba(0,0,0,.5)'); sg.addColorStop(0.55, 'rgba(0,0,0,.16)'); sg.addColorStop(1, 'rgba(0,0,0,0)');
    sx.fillStyle = sg; sx.fillRect(0, 0, 128, 128);
    this.shadow = new THREE.Mesh(new THREE.PlaneGeometry(1.25, 0.8), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(sc), transparent: true, depthWrite: false }));
    this.shadow.rotation.x = -Math.PI / 2; this.shadow.position.y = -0.004; this.shadow.renderOrder = -1;
    this.scene.add(this.shadow);
    this.ghost = new THREE.MeshPhongMaterial({ color: 0x8ea4bb, transparent: true, opacity: 0.06, depthWrite: false, side: THREE.DoubleSide, shininess: 0 });
    this.spot = null;      // pieza enfocada: el resto queda atenuado
    this.quiz = false;     // quiz: sin selección al tocar, estructura resaltada con pulso
    this._calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    this.gestures = true;  // doble toque para enfocar
    this.onView = () => {};
    this._inset = 0; this._insetTo = 0; this._o = '';

    const c = this.controls = new OrbitControls(this.camera, r.domElement);
    c.target.set(0, 0.85, 0); c.enableDamping = true; c.dampingFactor = 0.085; c.zoomToCursor = true;
    c.minDistance = 0.12; c.maxDistance = 9; c.zoomSpeed = 0.95; c.rotateSpeed = 0.8; c.panSpeed = 0.9;
    c.addEventListener('change', () => { this._motion(); this.render(); });

    this._needs = true; this._raf = 0; this._alive = true;
    this._ro = new ResizeObserver(() => this.resize()); this._ro.observe(el);
    this.resize();
    this._bindPick();
    const loop = () => {
      if (!this._alive) return;
      this._raf = requestAnimationFrame(loop);
      if (!this.el.isConnected) return;
      if (this._tween) { this._motion(); this._stepTween(); }
      if (this.quiz && !this._calm && this.selected && this.selected.mesh && this.selected.mesh.material.emissive) { this.selected.mesh.material.emissiveIntensity = 0.95 + 0.5 * Math.sin(performance.now() / 240); this._needs = true; }
      if (this._dirtyAt && performance.now() - this._dirtyAt > 230 && !this._tween) { this._dirtyAt = 0; this._hid = false; this.onSettle(); }
      this.controls.update();
      this._clampTarget();
      if (Math.abs(this._inset - this._insetTo) > 0.5) { this._inset += (this._insetTo - this._inset) * 0.2; this._applyInset(); }
      if (this._needs) {
        this._needs = false;
        const o = this._orient(); if (o !== this._o) { this._o = o; this.onView(o); }
        // los reparos mantienen un tamaño constante en pantalla
        if (this.lmOn) for (const l of this.lm) l.mesh.scale.setScalar(this.camera.position.distanceTo(l.mesh.position) * (l === this.lmSel ? 0.0085 : 0.0052));
        this.renderer.render(this.scene, this.camera);
      }
    };
    loop();
  }

  dispose() {
    this._alive = false; cancelAnimationFrame(this._raf); this._ro.disconnect();
    this.controls.dispose();
    this.scene.traverse(o => { if (o.geometry) o.geometry.dispose(); });
    this.mats.forEach(m => m.dispose());
    this.renderer.dispose(); this.renderer.domElement.remove();
  }

  render() { this._needs = true; this._dirtyAt = performance.now(); }
  _motion() { if (!this._hid) { this._hid = true; this.onMove(); } }

  resize() {
    const w = this.el.clientWidth || 1, h = this.el.clientHeight || 1;
    this.renderer.setSize(w, h, false);
    this.renderer.domElement.style.width = '100%';
    this.renderer.domElement.style.height = '100%';
    this.camera.aspect = w / h; this.camera.updateProjectionMatrix();
    this._applyInset();
  }
  // margen inferior tapado por un panel: la escena se centra en la parte visible
  setInset(px) { this._insetTo = Math.max(0, Math.min(px || 0, (this.el.clientHeight || 1) * 0.62)); this.render(); }
  _applyInset() {
    const w = this.el.clientWidth || 1, h = this.el.clientHeight || 1;
    if (this._inset < 1 && this._insetTo < 1) { this._inset = 0; this.camera.clearViewOffset(); }
    else this.camera.setViewOffset(w, h, 0, (this._inset - Math.min(this._inset, 58)) / 2, w, h); // 58 px: barra de búsqueda
    this.render();
  }
  // el punto de giro no se aleja del cuerpo: el modelo nunca se pierde de vista
  _clampTarget() {
    const t = this.controls.target, m = 0.12, hh = this.height || 1.8;
    const x = Math.max(-0.45 - m, Math.min(0.45 + m, t.x)), y = Math.max(-m, Math.min(hh + m, t.y)), z = Math.max(-0.2 - m, Math.min(0.2 + m, t.z));
    if (x === t.x && y === t.y && z === t.z) return;
    this.camera.position.x += x - t.x; this.camera.position.y += y - t.y; this.camera.position.z += z - t.z;
    t.set(x, y, z); this.render();
  }
  // lado del paciente que queda a la derecha de la pantalla: I, D, A o P
  _orient() {
    const e = this.camera.matrixWorld.elements, x = e[0], z = e[2];
    return Math.abs(x) >= Math.abs(z) ? (x > 0 ? 'I' : 'D') : (z > 0 ? 'A' : 'P');
  }

  async init(names) {
    this.names = names || {};
    this.index = await (await fetch('model/index.json')).json();
    this.height = this.index.height;
    for (const L of LAYERS) {
      const group = new THREE.Group(); group.visible = false; this.scene.add(group);
      this.layers[L.id] = { id: L.id, name: L.name, group, meshes: [], loaded: false, loading: null, visible: false, opacity: 1, order: L.order };
      for (const e of this.index.layers[L.id]) {
        this.parts.set(e.id, { ...e, layer: L.id, name: this.names[e.id] || e.en, mesh: null, hidden: false, off: L.sex ? L.sex !== this.sex : (this.sex === 'f' && MALE.test(e.en)) });
      }
    }
    return this;
  }

  list() { return [...this.parts.values()].filter(p => !p.off); }

  // ---------- modelo masculino / femenino ('m' | 'f')
  async setSex(sex) {
    this.sex = sex === 'f' ? 'f' : 'm';
    for (const p of this.parts.values()) {
      const L = LAYERS.find(l => l.id === p.layer);
      p.off = L.sex ? L.sex !== this.sex : (this.sex === 'f' && MALE.test(p.en));
      if (p.mesh) p.mesh.visible = !p.hidden && !p.off;
    }
    if (this.spot && this.spot.off) this._setSpot(null);
    if (this.selected && this.selected.off) this.select(null);
    for (const L of LAYERS) if (L.sex) await this.setLayer(L.id, L.sex === this.sex);
    this.render();
  }

  // ---------- reparos óseos de posicionamiento
  async loadLandmarks() {
    if (this._lmLoaded) return this.lm;
    this._lmLoaded = true;
    try { this.lm = (await locJson('landmarks', 'model/landmarks.json')).landmarks || []; } catch (e) { this.lm = []; }
    const g = new THREE.SphereGeometry(1, 16, 12);
    this.lmMat = new THREE.MeshBasicMaterial({ color: 0xffb224 });
    this.lmHi = new THREE.MeshBasicMaterial({ color: 0xffffff });
    this.lmGroup = new THREE.Group(); this.lmGroup.visible = false; this.scene.add(this.lmGroup);
    for (const l of this.lm) {
      const m = new THREE.Mesh(g, this.lmMat); m.position.set(l.p[0], l.p[1], l.p[2]); m.renderOrder = 40;
      l.mesh = m; this.lmGroup.add(m);
    }
    return this.lm;
  }
  async setLandmarks(on) {
    await this.loadLandmarks();
    this.lmOn = !!on && this.lm.length > 0; this.lmGroup.visible = this.lmOn;
    if (!this.lmOn) this.selectLandmark(null, true);
    this.render();
  }
  selectLandmark(l, silent) {
    if (this.lmSel) this.lmSel.mesh.material = this.lmMat;
    this.lmSel = l || null;
    if (l) l.mesh.material = this.lmHi;
    this.render();
    if (!silent) this.onLandmark(this.lmSel);
  }
  focusLandmark(l) { this._snap(); const p = new THREE.Vector3(...l.p); this.fit(new THREE.Box3(p.clone().addScalar(-0.11), p.clone().addScalar(0.11))); }
  _pickLandmark(px, py, rect) {
    let best = null, bd = 24;
    const v = new THREE.Vector3(), cam = new THREE.Vector3();
    for (const l of this.lm) {
      v.copy(l.mesh.position); cam.copy(v).applyMatrix4(this.camera.matrixWorldInverse);
      if (cam.z > 0) continue;
      v.project(this.camera);
      const d = Math.hypot((v.x * 0.5 + 0.5) * rect.width - px, (-v.y * 0.5 + 0.5) * rect.height - py);
      if (d < bd) { bd = d; best = l; }
    }
    return best;
  }

  // ---------- materiales
  _color(part) {
    for (const [re, c] of TINT) if (re.test(part.en)) return c;
    return (SYS[part.s] || SYS.otro).color;
  }
  _mat(part) {
    const L = this.layers[part.layer];
    const key = (this.xray ? 'x' : 'n') + part.layer + this._color(part);
    let m = this.mats.get(key);
    if (!m) {
      if (this.xray) {
        m = new THREE.ShaderMaterial({
          vertexShader: XRAY_VS, fragmentShader: XRAY_FS, clipping: true,
          uniforms: { uColor: { value: new THREE.Color(0xcfe6ff) }, uGain: { value: XRAY_GAIN[part.layer] }, uPow: { value: 1.6 } },
          transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
        });
      } else {
        m = new THREE.MeshStandardMaterial({ color: this._color(part), roughness: ROUGH[part.layer] ?? 0.5, metalness: 0, envMapIntensity: 0.85, side: THREE.DoubleSide });
      }
      m.userData.layer = part.layer;
      this.mats.set(key, m);
      this._applyOpacity(m, L);
    }
    return m;
  }
  _applyOpacity(m, L) {
    m.clippingPlanes = this.clipOn ? [this.clip] : [];
    if (m.isShaderMaterial) { m.uniforms.uGain.value = XRAY_GAIN[L.id] * (0.25 + 0.75 * L.opacity); m.needsUpdate = true; return; }
    const tr = L.opacity < 0.995;
    m.transparent = tr; m.opacity = L.opacity; m.depthWrite = !tr; m.needsUpdate = true;
  }
  _refreshMaterials() {
    this.ghost.clippingPlanes = this.clipOn ? [this.clip] : [];
    this.shadow.visible = !this.xray;
    for (const p of this.parts.values()) if (p.mesh) this._assign(p);
    this.mats.forEach(m => this._applyOpacity(m, this.layers[m.userData.layer]));
    this.render();
  }
  _assign(p) { p.mesh.material = p === this.selected ? this._hiMat(p) : (this.spot && p !== this.spot && !this.xray) ? this.ghost : this._mat(p); }
  _hiMat(part) {
    if (this.xray) {
      return new THREE.ShaderMaterial({
        vertexShader: XRAY_VS, fragmentShader: XRAY_FS, clipping: true, clippingPlanes: this.clipOn ? [this.clip] : [],
        uniforms: { uColor: { value: new THREE.Color(0xffc46b) }, uGain: { value: 1.5 }, uPow: { value: 1.2 } },
        transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      });
    }
    if (this.quiz) return new THREE.MeshStandardMaterial({ color: 0x35d0e6, emissive: 0x19b6d2, emissiveIntensity: 1, roughness: 0.4, metalness: 0, envMapIntensity: 0.6, side: THREE.DoubleSide, clippingPlanes: this.clipOn ? [this.clip] : [] });
    const c = new THREE.Color(this._color(part)).lerp(new THREE.Color(0x35d0e6), 0.45);
    return new THREE.MeshStandardMaterial({ color: c, emissive: 0x0e6f80, emissiveIntensity: 0.6, roughness: 0.35, metalness: 0, envMapIntensity: 0.9, side: THREE.DoubleSide, clippingPlanes: this.clipOn ? [this.clip] : [] });
  }

  // ---------- capas
  async loadLayer(id) {
    const L = this.layers[id];
    if (L.loaded) return L;
    if (L.loading) return L.loading;
    L.loading = (async () => {
      this.onProgress(id, true);
      const buf = await (await fetch(`model/${id}.bin`)).arrayBuffer();
      for (const e of this.index.layers[id]) {
        const part = this.parts.get(e.id);
        const q = new Uint16Array(buf.slice(e.o, e.o + e.nv * 6));
        const pos = new Float32Array(e.nv * 3);
        const k = 1 / 65535;
        for (let i = 0; i < e.nv; i++) {
          pos[i * 3] = q[i * 3] * k * e.sz[0] + e.mn[0];
          pos[i * 3 + 1] = q[i * 3 + 1] * k * e.sz[1] + e.mn[1];
          pos[i * 3 + 2] = q[i * 3 + 2] * k * e.sz[2] + e.mn[2];
        }
        const io = e.o + e.nv * 6;
        const idx = e.w ? new Uint32Array(buf.slice(io, io + e.nt * 12)) : new Uint16Array(buf.slice(io, io + e.nt * 6));
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
        g.setIndex(new THREE.BufferAttribute(idx, 1));
        g.computeVertexNormals(); g.computeBoundingBox(); g.computeBoundingSphere();
        const mesh = new THREE.Mesh(g, this._mat(part)); if (this.spot && !this.xray) mesh.material = this.ghost;
        mesh.renderOrder = L.order; mesh.userData.part = part; mesh.visible = !part.hidden && !part.off;
        part.mesh = mesh; L.group.add(mesh); L.meshes.push(mesh);
      }
      L.loaded = true; this.onProgress(id, false); this.render();
      return L;
    })();
    return L.loading;
  }
  async setLayer(id, visible, opacity) {
    const L = this.layers[id];
    if (opacity != null) L.opacity = opacity;
    if (visible != null) L.visible = visible;
    const def = LAYERS.find(l => l.id === id);
    if (def.sex && def.sex !== this.sex) L.visible = false;
    if (L.visible) await this.loadLayer(id);
    L.group.visible = L.visible;
    this.mats.forEach(m => { if (m.userData.layer === id) this._applyOpacity(m, L); });
    this.render();
  }
  state() { return LAYERS.filter(l => !l.sex || l.sex === this.sex).map(l => ({ id: l.id, name: l.name, visible: this.layers[l.id].visible, opacity: this.layers[l.id].opacity, count: this.index.layers[l.id].filter(e => !this.parts.get(e.id).off).length })); }

  setXray(on) { this.xray = on; this._refreshMaterials(); }

  // plano de corte: axis 'axial' | 'coronal' | 'sagital' | null ; t en 0..1
  setClip(axis, t = 0.5) {
    this.clipOn = !!axis;
    if (axis === 'axial') { this.clip.normal.set(0, -1, 0); this.clip.constant = t * this.height; }
    if (axis === 'coronal') { this.clip.normal.set(0, 0, -1); this.clip.constant = (t - 0.5) * 0.36; }
    if (axis === 'sagital') { this.clip.normal.set(-1, 0, 0); this.clip.constant = (t - 0.5) * 0.7; }
    this._refreshMaterials();
  }

  // ---------- selección
  _bindPick() {
    const dom = this.renderer.domElement; let down = null;
let last = null;
    dom.addEventListener('pointerdown', e => { this._tween = null; down = { x: e.clientX, y: e.clientY, t: performance.now() }; });
    dom.addEventListener('pointerup', e => {
      if (!down) return;
      const d = Math.hypot(e.clientX - down.x, e.clientY - down.y), dt = performance.now() - down.t; down = null;
      if (d > 7 || dt > 450 || this.quiz) return;
      const r = dom.getBoundingClientRect();
      const now = performance.now(), dbl = this.gestures && last && now - last.t < 330 && Math.hypot(e.clientX - last.x, e.clientY - last.y) < 30;
      last = dbl ? null : { x: e.clientX, y: e.clientY, t: now };
      if (dbl) {
        const part = this.pick((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height);
        if (part) { if (this.selected !== part) this.select(part); this.spotlight(part); }
        else if (this.spot) this.back(); else this.fit(this.bodyBox());
        return;
      }
      if (this.lmOn) {
        const l = this._pickLandmark(e.clientX - r.left, e.clientY - r.top, r);
        if (l) { this.select(null, true); this.selectLandmark(l); return; }
        if (this.lmSel) this.selectLandmark(null, true);
      }
      this.select(this.pick((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height));
    });
  }
  pick(nx, ny) {
    const ray = new THREE.Raycaster();
    ray.setFromCamera(new THREE.Vector2(nx * 2 - 1, -(ny * 2 - 1)), this.camera);
    const objs = [];
    for (const L of Object.values(this.layers)) {
      if (!L.visible || !L.loaded) continue;
      if (this.xray ? (L.id === 'piel' || L.id === 'musculos') && this.layers.esqueleto.visible : L.opacity < 0.4) continue;
      for (const m of L.meshes) if (m.visible && m.material !== this.ghost) objs.push(m);
    }
    const hits = ray.intersectObjects(objs, false);
    for (const h of hits) {
      if (this.clipOn && this.clip.distanceToPoint(h.point) < 0) continue;
      return h.object.userData.part;
    }
    return null;
  }
  select(part, silent) {
    if (this.selected && this.selected.mesh) { const o = this.selected; this.selected = null; this._assign(o); }
    this.selected = part || null;
    if (part && part.mesh) part.mesh.material = this._hiMat(part);
    this.render();
    if (!silent) this.onSelect(this.selected);
  }
  async reveal(id) {
    const part = this.parts.get(id); if (!part) return null;
    if (!this.layers[part.layer].visible) await this.setLayer(part.layer, true);
    part.hidden = false; part.mesh.visible = !part.off;
    this.select(part); this.focusPart(part);
    return part;
  }
  _setSpot(part) { this.spot = part || null; this._refreshMaterials(); }
  // enfocar: acerca la cámara y atenúa todo lo demás
  spotlight(part) {
    if (this.spot === part) { this.fit(this._box(part).expandByScalar(0.03)); return; }
    this._snap(); this._setSpot(part); this.fit(this._box(part).expandByScalar(0.03));
  }
  hide(part) { this._snap(); if (this.spot === part) this._setSpot(null); part.hidden = true; if (part.mesh) part.mesh.visible = false; if (this.selected === part) this.select(null); this.render(); }
  isolate(part) {
    this._snap(); this.spot = null;
    for (const p of this.parts.values()) { p.hidden = p !== part; if (p.mesh) p.mesh.visible = !p.hidden && !p.off; }
    this._refreshMaterials(); this.focusPart(part, true); this.render();
  }
  // ---------- historial: Volver deshace el último enfoque, aislamiento u ocultamiento
  _snap() {
    const hidden = []; for (const p of this.parts.values()) if (p.hidden) hidden.push(p.id);
    this.hist.push({ hidden, spot: this.spot, p: this.camera.position.clone(), c: this.controls.target.clone() });
    if (this.hist.length > 25) this.hist.shift();
    this.onHistory(this.hist.length);
  }
  canBack() { return this.hist.length > 0; }
  back() {
    const h = this.hist.pop(); if (!h) return;
    const hid = new Set(h.hidden);
    for (const p of this.parts.values()) { p.hidden = hid.has(p.id); if (p.mesh) p.mesh.visible = !p.hidden && !p.off; }
    this._setSpot(h.spot && !h.spot.off ? h.spot : null);
    this._go(h.p, h.c);
    this.render(); this.onHistory(this.hist.length);
  }
  clearHistory() { this.hist.length = 0; this.onHistory(0); }
  showAll() { if (this.spot) this._setSpot(null); for (const p of this.parts.values()) { p.hidden = false; if (p.mesh) p.mesh.visible = !p.off; } this.render(); }
  hiddenCount() { let n = 0; for (const p of this.parts.values()) if (p.hidden && !p.off) n++; return n; }

  // ---------- etiquetas: estructuras visibles, de mayor a menor tamaño en pantalla
  labels(max = 24) {
    if (this.xray || this.spot) return [];
    const w = this.el.clientWidth || 1, h = this.el.clientHeight || 1, cam = this.camera, v = new THREE.Vector3();
    const f = h / (2 * Math.tan(THREE.MathUtils.degToRad(cam.fov) / 2)), out = [];
    for (const L of Object.values(this.layers)) {
      if (!L.visible || !L.loaded || L.opacity < 0.4 || L.id === 'piel') continue;
      for (const m of L.meshes) {
        if (!m.visible) continue;
        const bs = m.geometry.boundingSphere; v.copy(bs.center);
        if (this.clipOn && this.clip.distanceToPoint(v) < 0) continue;
        const r = bs.radius / v.distanceTo(cam.position) * f;
        if (r < 15 || r > w * 0.6) continue;
        v.project(cam); if (v.z > 1) continue;
        const x = (v.x * 0.5 + 0.5) * w, y = (-v.y * 0.5 + 0.5) * h;
        if (x < 20 || x > w - 20 || y < 66 || y > h - this._insetTo - 34) continue;
        out.push({ part: m.userData.part, x, y, r });
      }
    }
    out.sort((a, b) => b.r - a.r);
    const res = [];
    for (const o of out.slice(0, max * 2)) { if (this.pick(o.x / w, o.y / h) === o.part) res.push(o); if (res.length >= max) break; }
    return res;
  }

  // ---------- cámara
  _box(part) { return new THREE.Box3(new THREE.Vector3(...part.mn), new THREE.Vector3(part.mn[0] + part.sz[0], part.mn[1] + part.sz[1], part.mn[2] + part.sz[2])); }
  focusBox(name) {
    const f = FOCUS[name]; if (!f) return null;
    const box = new THREE.Box3(); let any = false;
    for (const p of this.parts.values()) if (p.layer === 'esqueleto' && f[0].test(p.en)) { box.union(this._box(p)); any = true; }
    if (!any) return null;
    if (f[2]) {
      const c = box.getCenter(new THREE.Vector3()); c.y = f[2] === 'bottom' ? box.min.y : box.max.y;
      return new THREE.Box3().setFromCenterAndSize(c, new THREE.Vector3(f[1] * 2, f[1] * 2, f[1] * 2));
    }
    return box.expandByScalar(f[1]);
  }
  fit(box, dir) {
    const c = box.getCenter(new THREE.Vector3());
    const sz = box.getSize(new THREE.Vector3()).multiplyScalar(0.5);
    const h = this.el.clientHeight || 1, t = Math.tan(THREE.MathUtils.degToRad(this.camera.fov) / 2);
    const d = (dir ? dir.clone() : this.camera.position.clone().sub(this.controls.target)).normalize();
    // extensión de la caja sobre los ejes de la cámara en su posición final
    const rt = new THREE.Vector3(0, 1, 0).cross(d); if (rt.lengthSq() < 1e-6) rt.set(1, 0, 0); rt.normalize();
    const up = d.clone().cross(rt), ext = v => Math.abs(v.x) * sz.x + Math.abs(v.y) * sz.y + Math.abs(v.z) * sz.z;
    const dist = Math.max(ext(up) / (t * Math.max(0.3, (h - this._insetTo - (this._insetTo > 0 ? 58 : 0)) / h)), ext(rt) / (t * this.camera.aspect)) * 1.14 + ext(d);
    this._go(c.clone().addScaledVector(d, dist), c);
  }
  // lleva la cámara a (p1, c1) girando alrededor del objetivo, sin atravesar el modelo
  _go(p1, c1) {
    const c0 = this.controls.target.clone(), v0 = this.camera.position.clone().sub(c0), v1 = p1.clone().sub(c1);
    const r0 = Math.max(v0.length(), 1e-3), r1 = Math.max(v1.length(), 1e-3), d0 = v0.normalize(), d1 = v1.normalize();
    const dot = THREE.MathUtils.clamp(d0.dot(d1), -1, 1), ang = Math.acos(dot);
    const q = new THREE.Quaternion();
    if (dot < -0.985 && Math.abs(d0.y) < 0.9) q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI); else q.setFromUnitVectors(d0, d1);
    const ms = Math.min(1050, 380 + ang * 190 + Math.abs(Math.log(r1 / r0)) * 150 + c0.distanceTo(c1) * 160);
    this._tween = { t0: performance.now(), ms, c0, c1: c1.clone(), d0, d1, q, r0, r1 };
    this.render();
  }
  _stepTween() {
    const w = this._tween; let k = Math.min(1, (performance.now() - w.t0) / w.ms);
    const e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
    const d = k >= 1 ? w.d1.clone() : w.d0.clone().applyQuaternion(new THREE.Quaternion().slerp(w.q, e));
    const r = w.r0 * Math.pow(w.r1 / w.r0, e);
    this.controls.target.lerpVectors(w.c0, w.c1, e);
    this.camera.position.copy(this.controls.target).addScaledVector(d, r);
    if (k >= 1) this._tween = null; this.render();
  }
  focusPart(part, noSnap) { if (!noSnap) this._snap(); this.fit(this._box(part).expandByScalar(0.03)); }
  bodyBox() { return new THREE.Box3(new THREE.Vector3(-0.33, 0, -0.14), new THREE.Vector3(0.33, this.height, 0.14)); }
  view(name) {
    const dirs = { anterior: [0, 0, 1], posterior: [0, 0, -1], derecha: [-1, 0, 0], izquierda: [1, 0, 0], superior: [0, 1, 0.001] };
    this.fit(this.bodyBox(), new THREE.Vector3(...dirs[name]));
  }
  focusRegion(name, dir) { const b = this.focusBox(name) || this.bodyBox(); this.fit(b, dir); }
  // punto de vista del tubo de rayos X para una incidencia
  beamView(v) {
    const b = BEAMS[v.beam] || BEAMS.AP;
    const dir = new THREE.Vector3(...b).normalize();
    if (v.tilt) {
      // angulación cefálica (+): el tubo baja hacia los pies; caudal (−): sube
      const a = THREE.MathUtils.degToRad(v.tilt);
      const h = new THREE.Vector3(dir.x, 0, dir.z).normalize();
      dir.copy(h.multiplyScalar(Math.cos(a))).add(new THREE.Vector3(0, -Math.sin(a), 0)).normalize();
    }
    this.focusRegion(v.focus, dir);
  }
}
