// V2: sequências 3D (Blender/Cycles) + fotos reais vivas + tipografia, tudo em função de t
import { W, H, C, clamp, lerp, ss, E, hash, g, L, T, begin, finish, dust, dot, text, embers, SANS, SER, rgba, mk, THREE, gl } from './lib.js';
const P = Math.PI, load = s => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = s; });
let tm, D, IM = {}, CUT, KS; const wt = (k, sub, end) => { const w = tm[k].w.find(x => x[0].toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '').startsWith(sub)); return w ? w[end ? 2 : 1] : tm[k].s; };
/* foto "viva": o fogo da fotografia real flui para cima e ganha cor */
const phM = new THREE.ShaderMaterial({ depthTest: false, uniforms: { tex: { value: null }, o: { value: new THREE.Vector4() }, t: { value: 0 }, warm: { value: 1 }, fc: { value: new THREE.Vector3(.68, .78, .36) }, flow: { value: 1 }, dim: { value: 1 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 u;uniform sampler2D tex;uniform vec4 o;uniform vec3 fc;uniform float t,warm,flow,dim;
float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){return n(p)*.55+n(p*2.1)*.28+n(p*4.4)*.17;}
void main(){vec2 p=o.xy+u*o.zw;float m=1.-smoothstep(fc.z*.55,fc.z,length((p-fc.xy)*vec2(1.25,1.)));float l0=texture2D(tex,p).r;float a=m*smoothstep(.45,.8,l0)*flow;
vec2 d=vec2(fb(p*13.+vec2(0.,-t*1.5))-.5,fb(p*11.+vec2(5.,-t*1.9))-.5);float ph=fract(t*.55),ph2=fract(t*.55+.5);vec2 v=vec2(.0,-.035);float A=texture2D(tex,p+d*.022*a+v*ph*a).r,B=texture2D(tex,p+d*.022*a+v*ph2*a).r;float l=mix(A,B,abs(ph*2.-1.));
float fl=m*smoothstep(.5,.74,l);l+=fl*(fb(p*9.+vec2(0,-t*2.6))-.5)*.34*flow;
vec3 gr=pow(vec3(l),vec3(1.25))*mix(vec3(1.),vec3(1.06,.9,.74),warm);gr=mix(gr,gr*vec3(.6,.68,.82),(1.-m)*.55*warm);
vec3 f=mix(vec3(.55,.09,.01),vec3(1.,.36,.05),smoothstep(.45,.68,l));f=mix(f,vec3(1.,.68,.2),smoothstep(.66,.88,l));f=mix(f,vec3(1.,.95,.78),smoothstep(.88,1.08,l));
gr+=vec3(.35,.12,.02)*(1.-smoothstep(fc.z*.5,fc.z*2.,length(p-fc.xy)))*warm*(.35+.25*n(vec2(t*7.,2.)))*smoothstep(.03,.5,l);
gl_FragColor=vec4(mix(gr,f,fl*warm)*dim,1.);}` });
const phS = new THREE.Scene(); phS.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), phM)); const phC = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
function photo(im, t, { z = 1, fx = .5, fy = .5, a = 1, warm = 1, flow = 1, fc, dim = 1, light = 0 }) {
  const s = Math.max(W / im.w, H / im.h) * z, sw = W / s / im.w, sh = H / s / im.h, x = clamp(fx - sw / 2, 0, 1 - sw), y = clamp(fy - sh / 2, 0, 1 - sh); const u = phM.uniforms;
  u.tex.value = im.tx; u.o.value.set(x, 1 - y - sh, sw, sh); u.t.value = t; u.warm.value = warm; u.flow.value = flow; u.dim.value = dim; if (fc) u.fc.value.set(...fc); gl.render(phS, phC); g.globalAlpha = a; g.drawImage(gl.domElement, 0, 0); g.globalAlpha = 1; if (light) { L.globalAlpha = light; L.drawImage(gl.domElement, 0, 0); L.globalAlpha = 1; }
}


/* chuva em três profundidades, com clarão dos relâmpagos */
function chuva(t, a = 1, fl = 0, tilt = .10) {
  const c = T; c.lineCap = 'round';
  for (const [n, len, sp, lw, al, sd] of [[260, 46, 2300, 1.1, .17, 0], [120, 110, 3300, 1.9, .17, 500], [26, 300, 5200, 4.2, .07, 900]]) {
    c.lineWidth = lw; c.strokeStyle = fl > .2 ? '#eef4ff' : '#b9cdf0';
    for (let i = 0; i < n; i++) { const v = sp * (.85 + .3 * hash(i + sd)), per = H + len * 2, q = hash(i * 3.3 + sd + 50) * per + t * v, cyc = Math.floor(q / per), y = q % per - len, x = hash(i * 1.7 + sd + cyc * 13.7) * (W + 300) - 150 + y * tilt * .6; c.globalAlpha = a * al * (.5 + .7 * hash(i + sd + 7)) * (1 + 1.6 * fl); c.beginPath(); c.moveTo(x, y); c.lineTo(x + len * tilt, y + len); c.stroke(); }
  } c.globalAlpha = 1;
}
const scrim = (y0, y1, a, top = true) => { const b = T.createLinearGradient(0, y0, 0, y1); b.addColorStop(top ? 0 : 1, `rgba(5,4,6,${a})`); b.addColorStop(top ? 1 : 0, 'rgba(5,4,6,0)'); T.fillStyle = b; T.fillRect(0, y0, W, y1 - y0); };
const flashes = (t, zs) => Math.max(0, ...zs.map(z => t >= z ? Math.exp(-(t - z) * 7) * (.55 + .45 * Math.sin((t - z) * 70)) : 0));
const FUS = { C: .42, D: .42, E: .36, P: 0, F: .32, G: .42, H: .42, I: .42, J: .36, J2: .3, K: .36, B: 0, X: .0, L: .4, M: .46, N: .3, O: .36, S: .46, T: .36, Q: .46, R: .46 };
const cache = new Map();
async function quadro(k, f) { const p = `fz/${k}/${String(f).padStart(4, '0')}.jpg`; if (!cache.has(p)) { if (cache.size > 12) cache.delete(cache.keys().next().value); cache.set(p, load(p)); } return cache.get(p); }
const N3 = {}; // último quadro disponível por cena
const isPh = k => k === 'J' || k === 'X' || k === 'L';
function foto2(k, t) {
  const s = CUT[k], e = CUT[KS[KS.indexOf(k) + 1]], q = clamp((t - s) / (e - s), 0, 1.15);
  if (k === 'J') photo(IM.land, t, { z: lerp(1.05, 1.24, q), fx: .5, fy: .46, warm: .0, flow: 0, dim: .74 + .5 * flashes(t, [s + .7]) });
  if (k === 'X') { const c2 = s + 1.55; if (t < c2) { const u = (t - s) / 1.55; photo(IM.iconic, t, { z: lerp(1.75, 1.04, E.out(u)), fx: lerp(.70, .52, E.out(u)), fy: lerp(.25, .5, E.out(u)), fc: [.69, .76, .40], light: .10 }); } else { const u = (t - c2) / (e - c2); photo(IM.crash1, t, { z: lerp(1.05, 1.20, u), fx: lerp(.74, .66, u), fy: .4, fc: [.74, .70, .44], light: .08 }); } }
  if (k === 'L') photo(IM.crash1, t, { z: lerp(1.20, 1.32, q), fx: lerp(.66, .6, q), fy: .4, fc: [.74, .70, .44], dim: lerp(1, .22, ss(0, .6, t - s)) });
}
async function plano(k, t, a) {
  if (a <= 0) return; if (isPh(k)) { const c = g; if (a < 1) { buf.getContext('2d').drawImage(g.canvas, 0, 0); foto2(k, t); g.globalAlpha = 1 - a; g.drawImage(buf, 0, 0); g.globalAlpha = 1; } else foto2(k, t); return; }
  const f = clamp(Math.round((t - CUT[k]) * 30), 0, N3[k] - 1), im = await quadro(k, f); if (!im) { console.log('FALTA', k, f); return; } g.globalAlpha = a; g.drawImage(im, 0, 0, W, H); g.globalAlpha = 1;
}
const buf = mk(W, H); let OV = {};
const big = (s, y, a, b, o = {}) => t => text(s, o.x || 540, y, { t, in: a, out: b, size: 150, font: SER, col: C.hot, glow: .6, ...o }), sm = (s, y, a, b, o = {}) => t => text(s, o.x || 540, y, { t, in: a, out: b, size: 58, weight: 500, col: C.ink, ...o }), az = { col: C.ice, glowCol: C.blue };
function build() {
  const S = k => tm[k].s, Z = k => tm[k].e, c = CUT; D = tm.dur; const fim = k => c[KS[KS.indexOf(k) + 1]];
  OV = {
    A: [big('245 metros', 330, wt('a', 'tres') - .1, S('b') - .1, { size: 160 }), sm('maior que 3 Jumbos', 420, wt('a', 'jumbo') - .1, S('b') - .1), sm('pouco mais de', 290, wt('b', 'pouco') - .1, c.C - .3, { col: C.ink }), big('30 segundos', 430, wt('b', '30') - .1, c.C - .25, { size: 170, glow: .8 })],
    C: [big('Hindenburg', 400, wt('c', 'hindenb') - .1, c.D - .25, { size: 200, col: '#fff3df' }), sm('a maior máquina voadora', 1400, wt('c', 'maior') - .1, c.D - .2), sm('já construída', 1474, wt('c', 'ja') - .1, c.D - .2)],
    D: [sm('Europa  →  Rio de Janeiro', 330, wt('d', 'europa') - .1, c.E - .2, { size: 64 }), big('4 dias', 510, wt('d', 'quatro') - .1, c.E - .2, { size: 200 })],
    E: [big('cabines', 360, wt('e', 'cabines') - .1, wt('e', 'restaurante') - .2), big('restaurante', 360, wt('e', 'restaurante') - .02, c.P - .05)],
    P: [big('piano de alumínio', 360, wt('e', 'piano') - .1, c.F - .15, { size: 130 })],
    F: [sm('sala para', 320, wt('f', 'sala') - .1, c.G - .15, { size: 70 }), big('fumantes', 470, wt('f', 'fumantes') - .1, c.G - .15, { size: 180 })],
    G: [t => { const a = wt('g', '200') - .5, v = Math.round(200 * E.out((t - a) / 1.3)); text(v + ' milhões', 590, 400, { t, in: a, out: c.H - .2, size: 150, font: SANS, weight: 250, track: -4, st: 0 }); }, sm('de litros de', 490, wt('g', 'litros') - .1, c.H - .2, { x: 590, col: C.dim }), big('hidrogênio', 660, wt('g', 'hidro') - .1, c.H - .2, { x: 640, size: 170, glow: .85 })],
    H: [big('não pega fogo', 1490, wt('h', 'nao') - .1, S('h2') - .05, { size: 130, ...az }), sm('Estados Unidos', 400, wt('h2', 'estados') - .1, wt('h2', 'recus') - .1, { size: 90, weight: 300 }), sm('quase todo o hélio do mundo', 484, wt('h2', 'quase') - .1, wt('h2', 'recus') - .1, { size: 52, col: C.dim }), big('venda negada', 1490, wt('h2', 'recus') + .05, c.I - .25, { glow: .8, glowCol: C.red, col: '#ffd7c4' })],
    I: [sm('6 de maio de', 350, S('i') - .05, c.J - .2, { size: 84, weight: 300 }), big('1937', 590, wt('i', '1937') - .1, c.J - .2, { size: 270, glow: .8 }), sm('Nova Jersey, EUA', 1440, wt('i', 'nova') - .1, c.J - .2, { size: 70 })],
    J: [big('horas de atraso', 400, wt('j', 'horas') - .05, c.J2 - .15, { size: 136, ...az })],
    J2: [sm('19h21', 1500, c.J2 + .35, c.K - .2, { size: 190, weight: 200, track: -3 })],
    K: [sm('19h25', 400, S('k') - .05, S('k2') - .12, { size: 190, weight: 200, track: -3 }), big('uma faísca', 400, wt('k2', 'uma') - .02, c.B - .3, { size: 170, glow: .8, ...az })],
    X: [t => scrim(980, 1560, .7 * ss(c.X, c.X + .3, t), false), big('“Está em chamas!”', 1290, c.X + .12, c.X + 1.4, { size: 118 }), big('“Está caindo!”', 1290, c.X + 1.62, c.L - .12, { size: 118 }), sm('Herbert Morrison, repórter no local', 1385, c.X + .3, c.L - .1, { size: 42 })],
    L: [t => { const lt = t - c.L, sp = c.M - c.L, n = 34, pr = clamp((lt - .1) / (sp - .8)) * n, o = ss(0, .3, lt) * (1 - ss(sp - .3, sp, lt)); for (let i = 0; i < n; i++) { const a = -P / 2 + i / n * 2 * P, on = i < pr, r1 = on ? 366 : 392; L.strokeStyle = on ? rgba(C.red, .35 * o) : rgba(C.gold, .95 * o); L.lineWidth = on ? 5 : 9; L.lineCap = 'round'; L.beginPath(); L.moveTo(540 + Math.cos(a) * 330, 900 + Math.sin(a) * 330); L.lineTo(540 + Math.cos(a) * r1, 900 + Math.sin(a) * r1); L.stroke(); if (on && pr - i < 1) dot(540 + Math.cos(a) * 375, 900 + Math.sin(a) * 375, 8, C.gold, o, 120); } }, big('30 e poucos', 910, S('l') - .05, c.M - .25, { size: 138, maxW: 560, glow: .8 }), sm('segundos', 1005, wt('l', 'segundos') - .1, c.M - .25, { size: 74, weight: 300 })],
    M: [sm('97', 430, wt('m', '97') - .1, S('m2') - .05, { size: 250, weight: 200, track: -6 }), sm('pessoas a bordo', 520, wt('m', 'pessoas') - .1, S('m2') - .05, { col: C.dim }), big('62', 430, wt('m2', '62') - .1, c.N - .1, { size: 280, glow: .9 }), sm('sobreviveram', 530, wt('m2', 'sobrev') - .1, c.N - .1, { size: 80 })],
    N: [big('Werner', 400, wt('n', 'werner') - .1, S('n2') - .1, { size: 190 }), sm('14 anos', 520, wt('n', '14') - .1, S('n2') - .1, { size: 88, weight: 300 }), big('um tanque de água', 380, wt('n2', 'tanque') - .1, c.O - .15, { size: 120, ...az })],
    O: [sm('sem nenhum', 1340, wt('o', 'nenhum') - .2, c.S - .2, { size: 84 }), big('ferimento', 1500, wt('o', 'ferimento') - .1, c.S - .2, { size: 190, glow: .8 })],
    S: [sm('causa', 320, wt('p', 'causa') - .1, wt('p', 'mas') - .1, { size: 76, weight: 300 }), big('nunca provada', 460, wt('p', 'nunca') - .1, wt('p', 'mas') - .05), sm('a teoria mais aceita', 300, wt('p', 'teoria') - .1, c.T - .2, { col: C.dim }), big('eletricidade', 450, wt('p', 'eletric') - .1, c.T - .15, { size: 160, glow: .8, ...az }), big('estática', 590, wt('p', 'estatica') - .1, c.T - .15, { size: 160, glow: .8, ...az })],
    T: [big('o mesmo choque', 320, wt('p2', 'mesmo') - .1, c.Q - .2, { size: 130, ...az }), sm('da maçaneta', 410, wt('p2', 'maca') - .1, c.Q - .2, { size: 72 })],
    Q: [t => scrim(0, 760, .62 * ss(c.Q, c.Q + .5, t) * (1 - ss(c.R - .2, c.R + .2, t))), big('os gigantes do céu', 360, wt('q', 'gigantes') - .1, c.R - .2, { size: 124 }), sm('nunca mais voltaram', 450, wt('q', 'nunca') - .1, c.R - .2, { size: 68 })],
    R: [sm('e tudo pode ter começado', 420, wt('r', 'tudo') - .1, D - .9, { size: 62 }), big('com um pontinho', 1370, wt('r', 'pontinho') - .35, D - .8, { glow: .85 }), big('de luz', 1510, wt('r', 'luz') - .1, D - .8, { glow: .85 })],
  };
  window.MARK = { ...CUT, D };
}
const over = { I: (t, a) => chuva(t, a, flashes(t, [CUT.I + .18, wt('i', '1937') + .25, wt('i', 'nova') + .3])), J: (t, a) => chuva(t, a * .8, flashes(t, [CUT.J + .7])), J2: (t, a) => chuva(t, a, flashes(t, [CUT.J2 + .15]), .07), K: (t, a) => chuva(t, a * .75, 0, .07) };
window.renderAt = async t => {
  t = Math.min(t, D - 1e-4); begin(1, '#0a0808'); let i = KS.length - 2; while (i > 0 && t < CUT[KS[i]]) i--; const k = KS[i], lt = t - CUT[k], d = FUS[k] || 0, a = d ? ss(0, d, lt) : 1, pv = i ? KS[i - 1] : null;
  if (a < 1 && pv) await plano(pv, t, 1); await plano(k, t, a);
  if (a < 1 && pv && over[pv]) over[pv](t, 1 - a); if (over[k]) over[k](t, a); for (const f of OV[k] || []) f(t); if (pv && lt < .4) for (const f of OV[pv] || []) f(t);
  if (isPh(k) && k !== 'J') embers(t, { n: 120, a: .8, x: 600, y: 1700, w: 1100, h: 1500 });
  const o = { grainA: .07, bloom: 1 }; if (k === 'B') { o.flash = .92 * (1 - ss(0, .20, lt)); o.flashCol = '#fff1d6'; o.shake = 26 * Math.exp(-lt * 2.6); } if (k === 'X') { const u = lt < 1.55 ? lt : lt - 1.55; o.flash = .55 * (1 - ss(0, .25, u)); o.flashCol = '#ffe2b8'; o.shake = 12 * Math.exp(-u * 4); } if (k === 'R') { const u = ss(D - .5, D - .12, t); o.flash = .0; o.fade = 0; }
  finish(t, o);
};
window.ready = (async () => {
  const f = (n, u, d = {}) => new FontFace(n, `url(${u})`, d).load().then(x => document.fonts.add(x)), nm = 'node_modules/@fontsource';
  await Promise.all([f('FigV', nm + '-variable/figtree/files/figtree-latin-wght-normal.woff2', { weight: '300 900' }), f('InsS', nm + '/instrument-serif/files/instrument-serif-latin-400-italic.woff2', { style: 'italic' })]);
  const J = await (await fetch('cut2.json')).json(); tm = J.tm; CUT = J.cut; KS = Object.keys(CUT); Object.assign(N3, J.n);
  for (const [k, u] of [['iconic', 'med/crash_iconic.jpg'], ['crash1', 'med/crash1.jpg'], ['land', 'med/land.jpg']]) { const i = await load(u); const c = mk(2048, 2048); c.getContext('2d').drawImage(i, 0, 0, 2048, 2048); const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.NoColorSpace; IM[k] = { tx, w: i.width, h: i.height }; }
  build(); window.DUR = D; window.CUESJ = []; await window.renderAt(0);
})();
