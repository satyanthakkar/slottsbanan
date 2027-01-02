import * as THREE from 'three';
import { unzlibSync } from 'three/examples/jsm/libs/fflate.module.js';
import mapA from '../build/mapA.webp'; import mapB from '../build/mapB.webp'; import mapC from '../build/mapC.webp'; import shadowUrl from '../build/shadow.webp'; import treesZ from '../build/trees.zz';
import heightZ from '../build/height.zz'; import course from '../build/course.json';
export { THREE, unzlibSync, course };
THREE.Material.prototype.customProgramCacheKey = function () { return Object.hasOwn(this, 'onBeforeCompile') ? this.uuid : ''; };
const ua = navigator.userAgent, q = new URLSearchParams(location.search);
export const mobile = /iPhone|iPad|Android|Mobile/i.test(ua) || (navigator.maxTouchPoints > 1 && Math.min(screen.width, screen.height) < 900);
export const LQ = q.has('lq');
export const SUN = new THREE.Vector3(...course.sun).normalize();
export const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const sst = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
export function rng(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
export const loadImg = u => new Promise((r, e) => { const i = new Image(); i.onload = () => r(i); i.onerror = e; i.src = u; });
export async function tex(u, o = {}) {
  const t = new THREE.Texture(await loadImg(u)); t.flipY = o.flipY ?? false; if (o.srgb) t.colorSpace = THREE.SRGBColorSpace;
  if (o.repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = o.aniso ?? 8; if (o.nomip) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; } t.needsUpdate = true; return t;
}
// ---- height field
export const HOLE = 8, [X0, X1, Z0, Z1] = course.b, BX = (X1 - X0) / 2 - 2, BZ = (Z1 - Z0) / 2 - 2, CX = (X0 + X1) / 2, CZ = (Z0 + Z1) / 2;
export const HW = course.hw, HH = course.hh;
let H, mA, mB, mC; const MW = course.mw / 2, MH = course.mh / 2;
export function heightRaw(x, z) {
  const u = clamp((x - X0) / (X1 - X0) * HW - .5, 0, HW - 1.001), v = clamp((z - Z0) / (Z1 - Z0) * HH - .5, 0, HH - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * HW + i;
  return (H[k] * (1 - a) + H[k + 1] * a) * (1 - b) + (H[k + HW] * (1 - a) + H[k + HW + 1] * a) * b;
}
const far = (x, z) => 1 + 4 * Math.sin(x * .0051 + 1) * Math.sin(z * .0043 + 2);
export function height(x, z) {
  const d = Math.max(Math.abs(x - CX) - BX, Math.abs(z - CZ) - BZ); if (d <= 0) return heightRaw(x, z);
  const t = sst(0, 90, d); return lerp(heightRaw(clamp(x, CX - BX, CX + BX), clamp(z, CZ - BZ, CZ + BZ)), far(x, z), t);
}
export function normal(x, z, o = new THREE.Vector3()) { const e = .35; return o.set(height(x - e, z) - height(x + e, z), 2 * e, height(x, z - e) - height(x, z + e)).normalize(); }
function samp(m, x, z, c, r) { const u = clamp((x - X0) / (X1 - X0) * MW - .5, 0, MW - 1.01), v = clamp((z - Z0) / (Z1 - Z0) * MH - .5, 0, MH - 1.01), i = u | 0, j = v | 0, a = u - i, b = v - j, k = (j * MW + i) * 4 + c, s = MW * 4; return (((m[k] * (1 - a) + m[k + 4] * a) * (1 - b) + (m[k + s] * (1 - a) + m[k + s + 4] * a) * b) - 128) / 127 * r; }
export const trees = [];
export const inMap = (x, z) => x > X0 && x < X1 && z > Z0 && z < Z1;
export function lie(x, z) {
  if (!inMap(x, z)) return 'out'; if (samp(mB, x, z, 0, 12) > .05) return 'water'; if (samp(mA, x, z, 2, 6) > 0) return 'bunker'; if (samp(mA, x, z, 1, 12) > 0) return 'green';
  if (samp(mB, x, z, 1, 12) > 0) return 'tee'; if (samp(mB, x, z, 2, 6) > 0) return samp(mC, x, z, 0, 12) > 0 ? 'road' : 'path'; const f = samp(mA, x, z, 0, 12); return f > 0 ? 'fairway' : f > -4 || samp(mA, x, z, 1, 12) > -5 ? 'semi' : samp(mC, x, z, 1, 24) > 1 ? 'forest' : 'rough';
}
export const sdf = { fw: (x, z) => samp(mA, x, z, 0, 12), wat: (x, z) => samp(mB, x, z, 0, 12), tee: (x, z) => samp(mB, x, z, 1, 12), path: (x, z) => samp(mB, x, z, 2, 6), gr: (x, z) => samp(mA, x, z, 1, 12), bk: (x, z) => samp(mA, x, z, 2, 6), forest: (x, z) => samp(mC, x, z, 1, 24) };
export const waterLevel = (x, z) => { let l = -99, bd = 12; for (const p of course.water) { const d = Math.hypot(Math.max(p.b[0] - x, 0, x - p.b[2]), Math.max(p.b[1] - z, 0, z - p.b[3])); if (d < bd) { bd = d; l = p.l; } } return l; };
export const U = { time: { value: 0 }, sun: { value: SUN }, wind: { value: new THREE.Vector2(1, 0) }, cam: { value: new THREE.Vector3() }, foc: { value: new THREE.Vector2(0, 0) }, wx: { value: new THREE.Vector4(1, 0, 1, 0) }, sc: { value: new THREE.Color(1, .925, .8) }, tL: { value: null }, uL: { value: 0 }, hp: { value: new THREE.Vector4(0, 0, 0, 0) }, hd: { value: new THREE.Vector4(0, 0, -1, .9) } };
// Lamps. All lamp light is drawn once into a map seen from above (rgb = light, a = height of the ground), so a hundred lamps cost one texture read.
// Walls catch it according to where the light comes from, and it fades with height. hp/hd is one moving spotlight (golf cart or drone).
U.tL.value = (() => { const t = new THREE.DataTexture(new Uint8Array(4), 1, 1); t.needsUpdate = true; return t; })();
THREE.ShaderChunk.lights_pars_begin += `
#ifdef STANDARD
uniform sampler2D tL;uniform float uL;uniform vec4 hp,hd;
vec3 lampAt(vec3 w,vec3 n){vec3 o=vec3(0.);if(uL>0.){vec2 u=vec2((w.x-(${X0.toFixed(1)}))/${(X1 - X0).toFixed(1)},(w.z-(${Z0.toFixed(1)}))/${(Z1 - Z0).toFixed(1)});vec4 c=texture2D(tL,u);vec3 l=c.rgb*c.rgb*8.;float s=max(l.r,l.g);if(s>.002){float e=.0011;vec2 g=vec2(texture2D(tL,u+vec2(e,0.)).r-texture2D(tL,u-vec2(e,0.)).r,texture2D(tL,u+vec2(0.,e*1.25)).r-texture2D(tL,u-vec2(0.,e*1.25)).r);g/=max(length(g),.02);float h=max(w.y-(c.a*32.-16.),0.),f=exp(-h/(2.2+s*3.2));float k=max(n.y,0.)*.85+max(-n.y,0.)*.12+length(n.xz)*clamp(.34+.66*dot(normalize(n.xz+1e-4),g),.06,1.);o=l*f*k*uL;}}
if(hp.w>0.){vec3 q=w-hp.xyz;float r=length(q);q/=max(r,.01);float a=smoothstep(hd.w,mix(hd.w,1.,.6),dot(q,hd.xyz));if(a>0.)o+=vec3(1.,.95,.84)*hp.w*a*(.25+.75*max(dot(n,-q),0.))/(1.+r*r*.012);}return o;}
#endif`;
THREE.ShaderChunk.lights_fragment_end += `
#ifdef STANDARD
if(uL>0.||hp.w>0.){vec3 lw=cameraPosition-vViewPosition*mat3(viewMatrix);totalEmissiveRadiance+=lampAt(lw,normalize(normal*mat3(viewMatrix)))*diffuseColor.rgb;}
#endif`;
export const lampU = s => { for (const k of ['tL', 'uL', 'hp', 'hd']) s.uniforms[k] = U[k]; }; THREE.Material.prototype.onBeforeCompile = lampU;
// list of { x, z, h = height of the lamp, i = strength, c = colour, w = widening } -> the lamp map
export function lampMap(list) { const W = 1400, K = W / (X1 - X0), N = Math.round((Z1 - Z0) * K), a = new Float32Array(W * N * 3); for (const l of list) { const h = l.h, r = h * 7, x0 = Math.max(0, (l.x - r - X0) * K | 0), x1 = Math.min(W - 1, (l.x + r - X0) * K | 0), z0 = Math.max(0, (l.z - r - Z0) * K | 0), z1 = Math.min(N - 1, (l.z + r - Z0) * K | 0), c = l.c || [1, .72, .40]; for (let j = z0; j <= z1; j++) for (let i = x0; i <= x1; i++) { const d = Math.hypot((i + .5) / K + X0 - l.x, (j + .5) / K + Z0 - l.z), e = l.i * Math.pow(1 + d * d / h / h, -1.5) * sst(r, r * .6, d), k = (j * W + i) * 3; a[k] += e * c[0]; a[k + 1] += e * c[1]; a[k + 2] += e * c[2]; } }
  const b = new Uint8Array(W * N * 4); for (let j = 0; j < N; j++) for (let i = 0; i < W; i++) { const k = j * W + i; for (let c = 0; c < 3; c++) b[k * 4 + c] = Math.min(255, Math.sqrt(a[k * 3 + c] / 8) * 255); b[k * 4 + 3] = clamp((height((i + .5) / K + X0, (j + .5) / K + Z0) + 16) / 32, 0, 1) * 255; } const t = new THREE.DataTexture(b, W, N); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; U.tL.value = t; }
export async function loadCore() {
  { const b = unzlibSync(heightZ), n = HW * HH, up = new Int32Array(HW); H = new Float32Array(n);
    for (let j = 0; j < HH; j++) { let a = 0; for (let i = 0; i < HW; i++) { const k = j * HW + i; a = (a + (b[k] | b[n + k] << 8)) << 16 >> 16; up[i] = (up[i] + a) << 16 >> 16; H[k] = up[i] / course.hs; } } }
  { const b = unzlibSync(treesZ), a = new Int16Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)), r = rng(3); for (let i = 0; i < a.length; i += 3) trees.push([a[i] / 26, a[i + 1] / 26, a[i + 2] / 1000 | 0, (a[i + 2] % 1000) / 100, r() * 6.283]); }
  const px = async (u, w = MW, h = MH) => { const i = await loadImg(u), c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(i, 0, 0, w, h); const d = g.getImageData(0, 0, w, h).data; c.width = c.height = 1; return d; };
  mA = await px(mapA); mB = await px(mapB); mC = await px(mapC);
  // greens with tilt, ridges and hollows. The printed profiles only give the general slope, so the small contours are invented (same every time)
  const GL = [...course.holes.slice(0, 36), { pin: course.putt.c, ex: course.putt.pins }]; GL.forEach((h, n) => { const [px_, pz_] = h.pin, cx = (X1 - X0) / HW, cz = (Z1 - Z0) / HH, C = []; for (let z = pz_ - 30; z < pz_ + 30; z += cz) for (let x = px_ - 30; x < px_ + 30; x += cx) { const i = Math.round((x - X0) / cx - .5), j = Math.round((z - Z0) / cz - .5), X = X0 + (i + .5) * cx, Z = Z0 + (j + .5) * cz, g = samp(mA, X, Z, 1, 12); if (g > -4.5 && !GL.some(q => q !== h && Math.hypot(q.pin[0] - X, q.pin[1] - Z) < Math.hypot(px_ - X, pz_ - Z))) C.push([j * HW + i, X - px_, Z - pz_, sst(-4.5, 2, g), g]); }
    let best = null; for (let k = 0; k < (h.ex ? 70 : 24); k++) { const r = rng(n * 97 + k * 13 + 5), a = r() * 6.283, b = a + 1 + r() * 1.5, c = r() * 6.283, L1 = 17 + r() * 9, L2 = 11 + r() * 5, A1 = .085 + r() * .05, A2 = .025 + r() * .02, p1 = r() * 6.283, p2 = r() * 6.283, st = .10 + r() * .12, so = (r() < .5 ? -1 : 1) * (4.5 + r() * 4), ti = .006 + r() * .010, f = (x, z) => A1 * Math.sin((x * Math.cos(a) + z * Math.sin(a)) * 6.283 / L1 + p1) + A2 * Math.sin((x * Math.cos(b) + z * Math.sin(b)) * 6.283 / L2 + p2) + st * .5 * Math.tanh((x * Math.cos(c) + z * Math.sin(c) - so) / 1.9) + ti * (x * Math.cos(b) + z * Math.sin(b)), f0 = f(0, 0), F = (x, z) => heightRaw(px_ + x, pz_ + z) + f(x, z), sl = (x, z) => Math.hypot(F(x + .5, z) - F(x - .5, z), F(x, z + .5) - F(x, z - .5));
      const pin = h.ex ? h.ex.reduce((m, q) => Math.max(m, sl(q[0] - px_, q[1] - pz_)), .02) : [0, 1, 2, 3, 4, 5].reduce((m, q) => Math.max(m, sl(Math.cos(q) * .9, Math.sin(q) * .9)), sl(0, 0)), S = []; for (const q of C) if (q[4] > 2 && (q[0] & 3) == 0) S.push(sl(q[1], q[2])); S.sort((x, y) => x - y); const med = S[S.length >> 1] || 0, hi = S[S.length * .94 | 0] || 0, bad = Math.max(0, pin - .030) * 4 + Math.max(0, .012 - pin) * 2 + Math.abs(med - .033) + Math.max(0, hi - .065) * 2; if (!best || bad < best.bad) best = { bad, f, f0 }; }
    const o = C.map(q => (best.f(q[1], q[2]) - best.f0) * q[3]); C.forEach((q, i) => { H[q[0]] += o[i]; }); });
  // slope + height texture
  const f = THREE.DataUtils.toHalfFloat, S = new Uint16Array(HW * HH * 4), dx = (X1 - X0) / HW, dz = (Z1 - Z0) / HH;
  for (let j = 0; j < HH; j++) for (let i = 0; i < HW; i++) { const k = j * HW + i, l = i ? k - 1 : k, r = i < HW - 1 ? k + 1 : k, t = j ? k - HW : k, b = j < HH - 1 ? k + HW : k; S[k * 4] = f((H[r] - H[l]) / (2 * dx)); S[k * 4 + 1] = f((H[b] - H[t]) / (2 * dz)); S[k * 4 + 2] = f(H[k]); S[k * 4 + 3] = f(1); }
  const s = new THREE.DataTexture(S, HW, HH, THREE.RGBAFormat, THREE.HalfFloatType); s.minFilter = s.magFilter = THREE.LinearFilter; s.needsUpdate = true;
  const F = new THREE.DataTexture(H, HW, HH, THREE.RedFormat, THREE.FloatType); F.minFilter = F.magFilter = THREE.NearestFilter; F.needsUpdate = true; U.tF = { value: F };
  const mt = async u => { if (!mobile && !LQ) return tex(u, { nomip: true }); const i = await loadImg(u), c = document.createElement('canvas'); c.width = 3500; c.height = 3500 * course.mh / course.mw | 0; const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(i, 0, 0, c.width, c.height); const t = new THREE.CanvasTexture(c); t.flipY = false; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; return t; };
  U.tH = { value: s }; U.tA = { value: await mt(mapA) }; U.tB = { value: await mt(mapB) }; U.tC = { value: await tex(mapC, { nomip: true }) }; U.tS = { value: await tex(shadowUrl, { nomip: true }) };
  // tileable noise
  const N = 256, r = rng(5), n = new Uint8Array(N * N * 4);
  for (let c = 0; c < 4; c++) { const a = new Float32Array(N * N); let amp = 1; for (let p = 4 << c; p <= 128; p *= 2) { const g = Float32Array.from({ length: p * p }, () => r()); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = x / N * p, v = y / N * p, i = u | 0, j = v | 0; let s = u - i, t = v - j; s = s * s * (3 - 2 * s); t = t * t * (3 - 2 * t); const G = (a, b) => g[(b % p) * p + a % p]; a[y * N + x] += amp * ((G(i, j) * (1 - s) + G(i + 1, j) * s) * (1 - t) + (G(i, j + 1) * (1 - s) + G(i + 1, j + 1) * s) * t); } amp *= .55; } let mn = 9, mx = -9; for (const v of a) { mn = Math.min(mn, v); mx = Math.max(mx, v); } for (let i = 0; i < N * N; i++) n[i * 4 + c] = (a[i] - mn) / (mx - mn) * 255; }
  const nt = new THREE.DataTexture(n, N, N); nt.wrapS = nt.wrapT = THREE.RepeatWrapping; nt.magFilter = THREE.LinearFilter; nt.minFilter = THREE.LinearMipmapLinearFilter; nt.generateMipmaps = true; nt.anisotropy = 8; nt.needsUpdate = true; U.tN = { value: nt };
}
export const GLSL = `
uniform sampler2D tA,tB,tC,tH,tN,tS; uniform highp sampler2D tF; uniform float time; uniform vec3 sun; uniform vec2 wind,foc; uniform vec3 camP; uniform vec4 wx;
vec2 muv(vec2 p){return vec2((p.x-(${X0.toFixed(1)}))/${(X1 - X0).toFixed(1)},(p.y-(${Z0.toFixed(1)}))/${(Z1 - Z0).toFixed(1)});}
float inside(vec2 p){vec2 d=vec2(abs(p.x-(${CX.toFixed(1)})),abs(p.y-(${CZ.toFixed(1)})))-vec2(${BX.toFixed(1)},${BZ.toFixed(1)});return 1.-smoothstep(-6.,0.,max(d.x,d.y));}
vec3 decA(vec2 p){return (texture2D(tA,muv(p)).rgb*255.-128.)/127.*vec3(12.,12.,6.);} // fw, green, bunker
vec3 decB(vec2 p){return (texture2D(tB,muv(p)).rgb*255.-128.)/127.*vec3(12.,12.,6.);} // water, tee, path
vec3 decC(vec2 p){return (texture2D(tC,muv(p)).rgb*255.-128.)/127.*vec3(12.,24.,24.);} // asphalt, forest, field
float cloudSh(vec2 p){float n=texture2D(tN,p*.00125+vec2(.31,.12)-wind*time*.00016).r;float s=smoothstep(.52,.66,n);return 1.-.55*wx.x*s*smoothstep(60.,150.,length(p-foc));}
`;
// the same height field as the physics uses, for vertex shaders
export const HGT = `
float hRaw(vec2 p){vec2 u=clamp(muv(p)*vec2(${HW}.,${HH}.)-.5,vec2(0.),vec2(${HW - 1}.001,${HH - 1}.001)-.003);ivec2 i=ivec2(u);vec2 f=u-vec2(i);float a=texelFetch(tF,i,0).r,b=texelFetch(tF,i+ivec2(1,0),0).r,c=texelFetch(tF,i+ivec2(0,1),0).r,d=texelFetch(tF,i+ivec2(1,1),0).r;return mix(mix(a,b,f.x),mix(c,d,f.x),f.y);}
float hgt(vec2 p){const vec2 C=vec2(${CX.toFixed(1)},${CZ.toFixed(1)}),B=vec2(${BX.toFixed(1)},${BZ.toFixed(1)});vec2 q=abs(p-C)-B;float d=max(q.x,q.y);if(d<=0.)return hRaw(p);float h=hRaw(clamp(p,C-B,C+B));return mix(h,1.+4.*sin(p.x*.0051+1.)*sin(p.y*.0043+2.),smoothstep(0.,90.,d));}
`;
export const uni = s => { for (const k of ['tA', 'tB', 'tC', 'tH', 'tF', 'tN', 'tS', 'time', 'sun', 'wind', 'foc', 'wx', 'sc']) s.uniforms[k] = U[k]; s.uniforms.camP = U.cam; lampU(s); };
