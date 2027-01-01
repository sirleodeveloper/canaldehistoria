// Motor: canvas 2D com camada de luz (bloom) + three.js. Tudo é função pura de t.
import * as THREE from 'three';
export const W = 1080, H = 1920;
export const C = { bg0: '#1a110c', bg1: '#070505', ink: '#f6eee6', dim: '#b9a99b', ember: '#ff7a2f', gold: '#ffc46b', hot: '#fff0cf', red: '#c9301a', blue: '#86b8ff', ice: '#dceaff' };
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const E = {
  out: t => 1 - Math.pow(1 - clamp(t), 4), expo: t => t >= 1 ? 1 : 1 - Math.pow(2, -10 * clamp(t)),
  in: t => Math.pow(clamp(t), 3), io: t => { t = clamp(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; },
  spring: t => { t = Math.max(0, t); return 1 - Math.exp(-6.5 * t) * (Math.cos(9 * t) + .72 * Math.sin(9 * t)); }
};
export const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
export const main = document.getElementById('cv'); main.width = W; main.height = H;
export const g = main.getContext('2d', { willReadFrequently: true });
const lc = mk(W, H); export const L = lc.getContext('2d');      // luz aditiva
const tc = mk(W, H); export const T = tc.getContext('2d');      // tipografia nítida
const q = mk(W / 4, H / 4), qx = q.getContext('2d'), q2 = mk(W / 4, H / 4), q2x = q2.getContext('2d');
const e = mk(W / 12, H / 12), ex = e.getContext('2d'), e2 = mk(W / 12, H / 12), e2x = e2.getContext('2d');
export const rgba = (h, a) => { const n = parseInt(h.slice(1), 16); return `rgba(${n >> 16},${n >> 8 & 255},${n & 255},${clamp(a)})`; };

export function begin(a = 1, tint = null) {
  g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.filter = 'none';
  const r = g.createRadialGradient(W * .5, H * .42, 50, W * .5, H * .45, 1250);
  r.addColorStop(0, tint || C.bg0); r.addColorStop(1, C.bg1); g.fillStyle = r; g.fillRect(0, 0, W, H);
  L.globalCompositeOperation = 'source-over'; L.globalAlpha = 1; L.filter = 'none'; L.fillStyle = '#000'; L.fillRect(0, 0, W, H); L.globalCompositeOperation = 'lighter';
  T.clearRect(0, 0, W, H); T.globalAlpha = 1; T.filter = 'none';
}
const grain = (() => { const c = mk(512, 512), x = c.getContext('2d'), d = x.createImageData(512, 512); for (let i = 0; i < 512 * 512; i++) { const v = 128 + (hash(i * 1.37) - .5) * 120; d.data.set([v, v, v, 255], i * 4); } x.putImageData(d, 0, 0); return c; })();
const vig = (() => { const c = mk(W, H), x = c.getContext('2d'), r = x.createRadialGradient(W / 2, H * .47, 520, W / 2, H * .47, 1260); r.addColorStop(0, 'rgba(0,0,0,0)'); r.addColorStop(1, 'rgba(0,0,0,.62)'); x.fillStyle = r; x.fillRect(0, 0, W, H); return c; })();
export function finish(t, { bloom = 1, grainA = .09, flash = 0, flashCol = '#fff', fade = 0, shake = 0 } = {}) {
  // bloom em duas escalas
  qx.filter = 'none'; qx.drawImage(lc, 0, 0, W / 4, H / 4); q2x.filter = 'none'; q2x.fillStyle = '#000'; q2x.fillRect(0, 0, W, H); q2x.filter = 'blur(5px)'; q2x.drawImage(q, 0, 0);
  ex.drawImage(q, 0, 0, W / 12, H / 12); e2x.filter = 'none'; e2x.fillStyle = '#000'; e2x.fillRect(0, 0, W, H); e2x.filter = 'blur(6px)'; e2x.drawImage(e, 0, 0);
  g.globalAlpha = 1; g.globalCompositeOperation = 'lighter'; g.drawImage(lc, 0, 0);
  g.globalCompositeOperation = 'screen'; g.globalAlpha = .85 * bloom; g.drawImage(q2, 0, 0, W, H); g.globalAlpha = .6 * bloom; g.drawImage(e2, 0, 0, W, H);
  g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.drawImage(vig, 0, 0); g.drawImage(tc, 0, 0);
  if (shake) { const dx = (hash(Math.floor(t * 30)) - .5) * shake, dy = (hash(Math.floor(t * 30) + 9) - .5) * shake, k = 1 + shake / 900; g.drawImage(main, -W * (k - 1) / 2 + dx, -H * (k - 1) / 2 + dy, W * k, H * k); }
  if (flash > 0) { g.globalAlpha = clamp(flash); g.fillStyle = flashCol; g.fillRect(0, 0, W, H); g.globalAlpha = 1; }
  g.globalCompositeOperation = 'overlay'; g.globalAlpha = grainA; const f = Math.floor(t * 24), ox = Math.floor(hash(f) * 512), oy = Math.floor(hash(f + 5) * 512);
  for (let y = -oy; y < H; y += 512) for (let x = -ox; x < W; x += 512) g.drawImage(grain, x, y);
  g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
  if (fade > 0) { g.globalAlpha = clamp(fade); g.fillStyle = '#050303'; g.fillRect(0, 0, W, H); g.globalAlpha = 1; }
}
export function dust(t, a = 1, col = C.gold, vx = 6, vy = -9) {
  for (let i = 0; i < 110; i++) {
    const z = .3 + hash(i) * 1.4, x = ((hash(i + 200) * 1300 + t * vx * z) % 1300 + 1300) % 1300 - 110, y = ((hash(i + 400) * 2100 + t * vy * z) % 2100 + 2100) % 2100 - 90;
    L.globalAlpha = a * (.15 + .4 * hash(i + 600)) * (.6 + .4 * Math.sin(t * 1.3 + i)); L.fillStyle = col; L.beginPath(); L.arc(x, y, z * 1.25, 0, 7); L.fill();
  } L.globalAlpha = 1;
}
export function dot(x, y, r, col = C.gold, a = 1, star = 0) {
  if (a <= 0) return; const gr = L.createRadialGradient(x, y, 0, x, y, r * 7); gr.addColorStop(0, rgba(col, .85 * a)); gr.addColorStop(.12, rgba(col, .4 * a)); gr.addColorStop(.4, rgba(col, .09 * a)); gr.addColorStop(1, rgba(col, 0));
  L.fillStyle = gr; L.fillRect(x - r * 7, y - r * 7, r * 14, r * 14);
  L.globalAlpha = clamp(a); L.fillStyle = '#fff'; L.beginPath(); L.arc(x, y, r, 0, 7); L.fill();
  if (star) for (const [w, h] of [[star, 1.6], [1.6, star * .7]]) { const k = L.createRadialGradient(0, 0, 0, 0, 0, 1); k.addColorStop(0, rgba(col, .95)); k.addColorStop(1, rgba(col, 0)); L.save(); L.translate(x, y); L.scale(w, h); L.fillStyle = k; L.beginPath(); L.arc(0, 0, 1, 0, 7); L.fill(); L.restore(); }
  L.globalAlpha = 1;
}
// Traço luminoso ao longo de pontos, com cauda que apaga
export function trail(pts, a = 1, col = C.ember, w = 5, tail = 1, c2 = C.hot) {
  const n = pts.length; L.lineCap = 'round'; L.lineJoin = 'round';
  for (let i = 1; i < n; i++) { const k = i / (n - 1), al = a * Math.pow(k, tail); L.strokeStyle = rgba(col, al * .8); L.lineWidth = w; L.beginPath(); L.moveTo(...pts[i - 1]); L.lineTo(...pts[i]); L.stroke(); L.strokeStyle = rgba(c2, al * .8); L.lineWidth = w * .35; L.stroke(); }
}
export const SANS = 'FigV', SER = 'InsS';
// Texto: letras entram da esquerda p/ direita com desfoque e saem com desfoque. Parado enquanto é lido.
export function text(str, x, y, { t, in: a = 0, out: b = 1e9, size = 60, font = SANS, weight = 400, col = C.ink, glow = 0, align = 'center', st = .026, track = 0, dur = .32, maxW = 830, alpha = 1, glowCol = C.ember } = {}) {
  if (t < a || t > b + .35) return 0;
  const ctx = glow ? L : T, f = s => `${font === SER ? 'italic ' : ''}${weight} ${s}px ${font}`;
  T.font = f(size); T.letterSpacing = track + 'px'; let w = T.measureText(str).width; if (w > maxW) { size *= maxW / w; T.font = f(size); w = T.measureText(str).width; }
  const x0 = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x, n = str.length, k2 = clamp((t - b) / .28);
  const done = t > a + n * st + dur && k2 === 0;
  const put = (s, px, al, bl) => {
    const A = al * alpha; if (A <= 0.003) return;
    for (const c of glow ? [T, L] : [T]) {
      c.font = f(size); c.letterSpacing = track + 'px'; c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.filter = bl > .4 ? `blur(${bl.toFixed(1)}px)` : 'none';
      if (c === L) { c.globalAlpha = clamp(A * glow); c.fillStyle = glowCol; } else { c.globalAlpha = clamp(A); c.fillStyle = col; c.shadowColor = glow ? 'rgba(20,6,0,.6)' : 'rgba(0,0,0,.6)'; c.shadowBlur = glow ? 26 : 16; }
      c.fillText(s, px, y); c.filter = 'none'; c.globalAlpha = 1; c.shadowBlur = 0;
    }
  };
  if (done) put(str, x0, 1, 0);
  else for (let i = 0; i < n; i++) { if (str[i] === ' ') continue; const p = E.out((t - a - i * st) / dur); put(str[i], x0 + T.measureText(str.slice(0, i + 1)).width - T.measureText(str[i]).width, p * (1 - k2), (1 - p) * size * .16 + k2 * size * .14); }
  return w;
}
export function cover(img, x, y, w, h, { zoom = 1, fx = .5, fy = .5, a = 1, ctx = g, op = 'source-over' } = {}) {
  const iw = img.videoWidth || img.width, ih = img.videoHeight || img.height, s = Math.max(w / iw, h / ih) * zoom, sw = w / s, sh = h / s, sx = clamp(fx * iw - sw / 2, 0, iw - sw), sy = clamp(fy * ih - sh / 2, 0, ih - sh);
  ctx.globalAlpha = a; ctx.globalCompositeOperation = op; ctx.drawImage(img, sx, sy, sw, sh, x, y, w, h); ctx.globalAlpha = 1; ctx.globalCompositeOperation = ctx === L ? 'lighter' : 'source-over';
}
export function embers(t, { n = 120, a = 1, x = 540, y = 1500, w = 900, h = 1500, seed = 0, speed = 1, col = C.ember } = {}) {
  for (let i = 0; i < n; i++) {
    const s = seed + i * 3.1, life = 1.4 + hash(s) * 2.2, p = ((t * speed + hash(s + 1) * life) % life) / life, sw = Math.sin(t * 2.3 + i) * 26 * p + Math.sin(t * 5.1 + i * 2) * 9;
    const px = x + (hash(s + 2) - .5) * w + sw + p * 60 * (hash(s + 3) - .3), py = y - p * h * (.4 + .6 * hash(s + 4)), r = (1 + 2.6 * hash(s + 5)) * (1 - p * .6);
    L.globalAlpha = a * Math.sin(Math.PI * p) * (.5 + .5 * Math.sin(t * 17 + i * 7)); L.fillStyle = hash(s + 6) > .6 ? C.gold : col; L.beginPath(); L.ellipse(px, py, r, r * 1.9, sw * .01, 0, 7); L.fill();
  } L.globalAlpha = 1;
}
export function rain(t, a = 1, n = 170) { T.strokeStyle = '#cfe0ff'; T.lineWidth = 1.6; for (let i = 0; i < n; i++) { const z = .5 + hash(i), y = ((hash(i + 50) * 2200 + t * 2100 * z) % 2200) - 140, x = ((hash(i + 90) * 1300 - t * 260 * z) % 1300 + 1300) % 1300 - 80; T.globalAlpha = a * .22 * z; T.beginPath(); T.moveTo(x, y); T.lineTo(x - 9 * z, y + 74 * z); T.stroke(); } T.globalAlpha = 1; }

/* ---------- 3D ---------- */
export const gl = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); gl.setSize(W, H, false); gl.setPixelRatio(1);
gl.toneMapping = THREE.ACESFilmicToneMapping; gl.outputColorSpace = THREE.SRGBColorSpace;
export const LEN = 245, RAD = 20.6;
// perfil real aproximado: u=0 nariz, u=1 cauda
export const prof = u => { u = clamp(u, 0, 1); return RAD * (u < .38 ? Math.pow(Math.max(0, 1 - Math.pow((.38 - u) / .38, 2.15)), .62) : Math.pow(Math.max(0, 1 - Math.pow((u - .38) / .62, 2.5)), .95)); };
const NOISE = `float h3(vec3 p){return fract(sin(dot(p,vec3(12.9,78.2,37.7)))*43758.5);}float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}float fb(vec3 p){return n3(p)*.5+n3(p*2.1)*.27+n3(p*4.3)*.15+n3(p*8.7)*.08;}`;
export const U = { burn: { value: -1 }, tm: { value: 0 }, win: { value: 1 } };
function burnable(m) { m.onBeforeCompile = s => { s.uniforms.burn = U.burn; s.uniforms.tm = U.tm; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvP=position;').replace('varying vec3 vP;', 'varying vec3 vP;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;uniform float burn;uniform float tm;' + NOISE).replace('#include <dithering_fragment>', `#include <dithering_fragment>
  if(burn>-.5){float u=vP.x/${LEN}.+.5;float d=(1.-u)*1.+ (fb(vP*.09)-.5)*.34+(fb(vP*.4)-.5)*.1;float k=burn*1.35-.16-d;if(k>0.)discard;float ed=exp(k*26.);gl_FragColor.rgb=mix(gl_FragColor.rgb,vec3(.02,.01,.008),smoothstep(-.16,-.03,k));gl_FragColor.rgb+=vec3(1.,.36,.07)*ed*2.2+vec3(1.,.8,.4)*pow(ed,5.)*1.6;}`); }; return m; }
function skin() {
  const c = mk(4096, 2048), x = c.getContext('2d'); x.fillStyle = '#b4b2ae'; x.fillRect(0, 0, 4096, 2048);
  for (let i = 0; i < 36 * 46; i++) { const a = i % 46, b = Math.floor(i / 46), v = (hash(i) - .5) * 20; x.fillStyle = `rgba(${v > 0 ? 255 : 0},${v > 0 ? 250 : 0},${v > 0 ? 240 : 0},${Math.abs(v) / 420})`; x.fillRect(a * 89, b * 56.9, 89, 56.9); }
  for (let i = 0; i <= 46; i++) { x.fillStyle = i % 3 ? 'rgba(40,34,30,.045)' : 'rgba(40,34,30,.15)'; x.fillRect(i * 89, 0, i % 3 ? 3 : 6, 2048); }
  for (let i = 0; i < 36; i++) { x.fillStyle = 'rgba(30,26,24,.26)'; x.fillRect(0, i * 56.9, 4096, 4); x.fillStyle = 'rgba(255,255,255,.14)'; x.fillRect(0, i * 56.9 + 4, 4096, 4); }
  for (let i = 0; i < 26000; i++) { x.fillStyle = `rgba(${hash(i) > .5 ? '255,250,240' : '30,24,20'},.05)`; x.fillRect(hash(i + .3) * 4096, hash(i + .7) * 2048, 2 + 22 * hash(i + 2), 2); }
  for (let i = 0; i < 260; i++) { x.fillStyle = `rgba(60,48,40,${.05 * hash(i + 7)})`; x.fillRect(hash(i) * 4096, hash(i + 1) * 2048, 60 + 500 * hash(i + 2), 3 + 16 * hash(i + 3)); }
  for (const [v, fl] of [[.25, 1], [.75, -1]]) { x.save(); x.translate(4096 * .235, 2048 * v); if (fl > 0) x.scale(1, -1); else x.scale(-1, 1); x.font = '150px Frak'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#8d1a12'; x.fillText('Hindenburg', 0, 0); x.restore(); }
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return tx;
}
function hull() { // eixo x; nariz em -x ; v ao redor
  const N = 120, M = 72, p = [], uv = [], id = [];
  for (let i = 0; i <= N; i++) { const u = Math.pow(i / N, 1.15), r = prof(u); for (let j = 0; j <= M; j++) { const a = j / M * Math.PI * 2, k = 1 - .006 * (j % 2); p.push((u - .5) * LEN, -Math.cos(a) * r * k, Math.sin(a) * r * k); uv.push(u, 1 - j / M); } }
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j, b = a + M + 1; id.push(a, a + 1, b, b, a + 1, b + 1); }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); G.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); G.setIndex(id); G.computeVertexNormals(); return G;
}
export const ship = new THREE.Group(), body = new THREE.Group(), wire = new THREE.Group(), cells = new THREE.Group(); ship.add(body, wire, cells);
export let hullMat, wireMat, cellMats = [], winMat;
export function buildShip() {
  hullMat = burnable(new THREE.MeshStandardMaterial({ map: skin(), metalness: .42, roughness: .5, side: THREE.DoubleSide }));
  const finMat = burnable(new THREE.MeshStandardMaterial({ color: '#a9a49b', metalness: .4, roughness: .52, side: THREE.DoubleSide })), dark = burnable(new THREE.MeshStandardMaterial({ color: '#55504a', metalness: .6, roughness: .42 }));
  body.add(new THREE.Mesh(hull(), hullMat));
  const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.bezierCurveTo(9, 7, 15, 13, 24, 14.2); sh.lineTo(36, 14.2); sh.quadraticCurveTo(40, 13.5, 39.5, 8); sh.lineTo(37, -9); sh.lineTo(0, -5);
  const fg = new THREE.ExtrudeGeometry(sh, { depth: 1.5, bevelEnabled: true, bevelSize: .5, bevelThickness: .5, bevelSegments: 2, curveSegments: 14 });
  for (let i = 0; i < 4; i++) { const h = new THREE.Group(), m = new THREE.Mesh(fg.clone().translate(LEN * .5 - 48, 13.2, -.75), finMat); h.add(m); h.rotation.x = i * Math.PI / 2; body.add(h); const l = new THREE.Mesh(new THREE.BoxGeometry(.35, 13, 2.1).translate(LEN * .5 - 20, 20, 0), dark); h.add(l); }
  const gon = new THREE.Mesh(new THREE.CapsuleGeometry(1.5, 6.5, 6, 14).rotateZ(Math.PI / 2).translate(-LEN * .5 + 42, -RAD - .6, 0), dark); body.add(gon);
  for (const [u, s] of [[.42, 1], [.42, -1], [.68, 1], [.68, -1]]) { const r = prof(u), a = .62, b = new THREE.Group(); const e = new THREE.Mesh(new THREE.CapsuleGeometry(1.5, 5, 6, 14).rotateZ(Math.PI / 2), dark); b.add(e); const pr = new THREE.Mesh(new THREE.BoxGeometry(.15, 6, .5), dark); pr.position.x = 4.3; pr.name = 'prop'; b.add(pr); const st = new THREE.Mesh(new THREE.BoxGeometry(.5, .5, 4), dark); st.position.z = -s * 2; b.add(st); b.position.set((u - .5) * LEN, -Math.cos(a) * (r + 3.2), s * Math.sin(a) * (r + 3.2)); body.add(b); }
  winMat = new THREE.MeshBasicMaterial({ color: '#ffd391' }); winMat.toneMapped = false;
  for (const s of [1, -1]) for (let d = 0; d < 2; d++) for (let i = 0; i < 16; i++) { const u = .285 + i * .0068, a = .42 + d * .13, r = prof(u) + .08; const m = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 1.25), winMat); m.position.set((u - .5) * LEN, -Math.cos(a) * r, s * Math.sin(a) * r); m.lookAt(m.position.x, -Math.cos(a) * (r + 9), s * Math.sin(a) * (r + 9)); body.add(m); }
  // esqueleto
  const v = []; const rings = []; for (let i = 0; i <= 16; i++) rings.push(.025 + i * .0594);
  for (const u of rings) { const r = prof(u) * .985; for (let j = 0; j < 36; j++) { const a = j / 36 * 6.28319, b = (j + 1) / 36 * 6.28319; v.push((u - .5) * LEN, -Math.cos(a) * r, Math.sin(a) * r, (u - .5) * LEN, -Math.cos(b) * r, Math.sin(b) * r); if (j % 3 === 0) { const r2 = r * .86; v.push((u - .5) * LEN, -Math.cos(a) * r, Math.sin(a) * r, (u - .5) * LEN, -Math.cos(b) * r2, Math.sin(b) * r2, (u - .5) * LEN, -Math.cos(b) * r2, Math.sin(b) * r2, (u - .5) * LEN, -Math.cos(b + .175) * r, Math.sin(b + .175) * r); } } }
  for (let j = 0; j < 36; j++) { const a = j / 36 * 6.28319; for (let i = 0; i < 60; i++) { const u = .004 + i / 60 * .99, w = .004 + (i + 1) / 60 * .99, r = prof(u) * .985, s = prof(w) * .985; v.push((u - .5) * LEN, -Math.cos(a) * r, Math.sin(a) * r, (w - .5) * LEN, -Math.cos(a) * s, Math.sin(a) * s); } }
  v.push(-LEN / 2, 0, 0, LEN / 2 - 4, 0, 0);
  for (let i = 0; i < 4; i++) { const pts = sh.getPoints(8), c = Math.cos(i * Math.PI / 2), s = Math.sin(i * Math.PI / 2); for (let k = 1; k < pts.length; k++) for (const P of [pts[k - 1], pts[k]]) { const y = P.y + 13.2; v.push(P.x + LEN * .5 - 48, y * c, y * s); } }
  const wg = new THREE.BufferGeometry(); wg.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); wireMat = new THREE.LineBasicMaterial({ color: '#ffae62', transparent: true, opacity: 1, blending: THREE.AdditiveBlending, depthWrite: false }); wireMat.toneMapped = false; wire.add(new THREE.LineSegments(wg, wireMat));
  for (let i = 0; i < 16; i++) { const a = rings[i] + .004, b = rings[i + 1] - .004, pts = []; for (let k = 0; k <= 12; k++) { const u = lerp(a, b, k / 12), ed = Math.pow(Math.sin(Math.PI * clamp(k / 12, .02, .98)), .22); pts.push(new THREE.Vector2(prof(u) * .9 * ed, (u - (a + b) / 2) * LEN)); } const G = new THREE.LatheGeometry(pts, 40); G.rotateZ(-Math.PI / 2);
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { c: { value: new THREE.Color(C.ember) }, a: { value: 1 }, t: U.tm, s: { value: i } }, vertexShader: 'varying vec3 n,v,p;void main(){p=position;vec4 m=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;v=-m.xyz;gl_Position=projectionMatrix*m;}', fragmentShader: NOISE + 'varying vec3 n,v,p;uniform vec3 c;uniform float a,t,s;void main(){float f=1.-abs(dot(normalize(n),normalize(v)));float k=fb(p*.16+vec3(s*9.,t*.35,t*.2));gl_FragColor=vec4(c*(pow(f,1.8)*.75+.06+k*k*.55)*a,1.);}' });
    const q = new THREE.Mesh(G, m); q.position.x = ((a + b) / 2 - .5) * LEN; cells.add(q); cellMats.push(m); }
}
export const scene = new THREE.Scene(); scene.add(ship);
export const cam = new THREE.PerspectiveCamera(34, W / H, .5, 6000);
export const key = new THREE.DirectionalLight('#ffd2a0', 3), rim = new THREE.DirectionalLight('#7fa9ff', 1.6), hemi = new THREE.HemisphereLight('#8c7a6c', '#1c120c', 1.1); scene.add(key, rim, hemi, key.target, rim.target);
export const pt = new THREE.PointLight('#a9ccff', 0, 0, 1.6); scene.add(pt);
export function env() { // ambiente simples p/ reflexos
  const c = mk(512, 256), x = c.getContext('2d'), gr = x.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#39455c'); gr.addColorStop(.46, '#c98a55'); gr.addColorStop(.52, '#5b3a26'); gr.addColorStop(1, '#120c09'); x.fillStyle = gr; x.fillRect(0, 0, 512, 256); x.fillStyle = '#fff2da'; x.fillRect(300, 60, 90, 24);
  const tx = new THREE.CanvasTexture(c); tx.mapping = THREE.EquirectangularReflectionMapping; tx.colorSpace = THREE.SRGBColorSpace; scene.environment = new THREE.PMREMGenerator(gl).fromEquirectangular(tx).texture; scene.environmentIntensity = .55;
}
export function show(o) { body.visible = !!o.body; wire.visible = o.wire > 0; cells.visible = !!o.cells; if (o.wire) wireMat.opacity = o.wire; U.burn.value = o.burn ?? -1; winMat.color.set('#ffd391').multiplyScalar(o.win ?? 1); scene.environmentIntensity = o.env ?? .55; hemi.intensity = o.hemi ?? 1.1; key.intensity = o.key ?? 3; rim.intensity = o.rim ?? 1.6; pt.intensity = o.pt ?? 0; }
export const proj = (x, y, z, obj = null) => { const v = new THREE.Vector3(x, y, z); if (obj) { obj.updateWorldMatrix(true, false); v.applyMatrix4(obj.matrixWorld); } v.project(cam); return [(v.x * .5 + .5) * W, (-v.y * .5 + .5) * H, v.z]; };
export function render3d(t, { to = g, a = 1, light = 0 } = {}) { U.tm.value = t; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); gl.render(scene, cam); if (to) { to.globalAlpha = a; to.drawImage(gl.domElement, 0, 0); to.globalAlpha = 1; } if (light) { L.globalAlpha = light; L.drawImage(gl.domElement, 0, 0); L.globalAlpha = 1; } }
export { THREE, mk };
// céu procedural (quad de tela cheia)
const skyS = new THREE.Scene(), skyC = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
export const sky = new THREE.ShaderMaterial({ depthTest: false, uniforms: { t: { value: 0 }, top: { value: new THREE.Color() }, mid: { value: new THREE.Color() }, low: { value: new THREE.Color() }, hz: { value: .4 }, den: { value: .6 }, lit: { value: new THREE.Color() }, fl: { value: 0 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: NOISE + `varying vec2 u;uniform float t,hz,den,fl;uniform vec3 top,mid,low,lit;void main(){vec2 p=u;float y=p.y-hz;vec3 c=y>0.?mix(mid,top,pow(clamp(y/(1.-hz),0.,1.),.6)):mix(mid,low,clamp(-y/hz*1.6,0.,1.));float pr=1./(abs(y)*2.2+.16);vec3 q=vec3((p.x-.5)*pr*2.6+t*.05,pr*2.4+(y>0.?0.:20.),t*.025);float n=fb(q)+.35*fb(q*2.7+4.);float cl=smoothstep(.72-den*.4,1.08-den*.3,n);float li=smoothstep(.2,.9,fb(q+vec3(.25,.4,.1)));c=mix(c,mix(lit*.28,lit,li),cl*.8*smoothstep(.0,.05,abs(y)+.02));c+=lit*fl*(.35+cl);gl_FragColor=vec4(c,1.);}` });
skyS.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), sky));
export function drawSky(t, top, mid, low, lit, { hz = .4, den = .6, fl = 0, a = 1 } = {}) { const s = sky.uniforms; s.t.value = t; s.top.value.set(top).convertLinearToSRGB(); s.mid.value.set(mid).convertLinearToSRGB(); s.low.value.set(low).convertLinearToSRGB(); s.lit.value.set(lit).convertLinearToSRGB(); s.hz.value = hz; s.den.value = den; s.fl.value = fl; gl.render(skyS, skyC); g.globalAlpha = a; g.drawImage(gl.domElement, 0, 0); g.globalAlpha = 1; }
// fogo volumétrico 2D: máscara radial/linear + fbm distorcido
const fireM = new THREE.ShaderMaterial({ depthTest: false, transparent: true, uniforms: { t: { value: 0 }, mode: { value: 0 }, k: { value: 0 }, c: { value: new THREE.Vector2(.5, .5) } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: NOISE + `varying vec2 u;uniform float t,mode,k;uniform vec2 c;void main(){vec2 p=vec2(u.x-c.x,(u.y-c.y)*1.7778);vec3 q=vec3(p*5.,0.);q.y-=t*2.1;q.x+=(fb(vec3(p*4.,t*.9))-.5)*2.;float n=fb(q+vec3(0,0,t*.6))+.25*(fb(q*2.9)-.5);float m;if(mode<.5){float r=length(p);m=1.-smoothstep(k*.15,k,r+(n-.5)*k*.9);}else{float r=length(p*vec2(1.,.72));m=smoothstep(k,k+.42,r+(n-.5)*.5);}float h=clamp(m*(.45+n*1.05),0.,1.3);vec3 col=vec3(1.,.28,.04)*smoothstep(.12,.55,h)+vec3(.9,.55,.12)*smoothstep(.45,.85,h)+vec3(.5,.6,.55)*smoothstep(.8,1.2,h);gl_FragColor=vec4(col*.72,1.);}` });
const fireS = new THREE.Scene(); fireS.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), fireM));
export function fire(t, { mode = 0, k = .3, x = .5, y = .5, a = 1 } = {}) { const s = fireM.uniforms; s.t.value = t; s.mode.value = mode; s.k.value = k; s.c.value.set(x, 1 - y); gl.render(fireS, skyC); L.globalAlpha = a; L.drawImage(gl.domElement, 0, 0); L.globalAlpha = 1; }
