import { height, normal, lie, sdf, inMap, THREE, clamp, lerp, trees, waterLevel } from './core.js';
// a senior's bag: full = carry in metres with a full, clean swing on flat ground
export const CLUBS = [
  { id: 'dr', name: 'Driver', kind: 'wood', full: 156, la: 13.5, sp: 2900 }, { id: 'w5', name: 'Trä 5', kind: 'wood', k: .78, full: 138, la: 14.5, sp: 3700 }, { id: 'h4', name: 'Hybrid 4', kind: 'wood', k: .62, full: 126, la: 15.5, sp: 4200 },
  { id: 'i5', name: 'Järn 5', kind: 'iron', full: 117, la: 17, sp: 4700 }, { id: 'i6', name: 'Järn 6', kind: 'iron', full: 110, la: 19, sp: 5100 }, { id: 'i7', name: 'Järn 7', kind: 'iron', full: 103, la: 21.5, sp: 5500 }, { id: 'i8', name: 'Järn 8', kind: 'iron', full: 96, la: 24, sp: 5900 }, { id: 'i9', name: 'Järn 9', kind: 'iron', full: 88, la: 27, sp: 6300 },
  { id: 'pw', name: 'Pitchwedge', kind: 'iron', full: 75, la: 31, sp: 6700 }, { id: 'sw', name: 'Sandwedge', kind: 'iron', full: 54, la: 38, sp: 6900 }, { id: 'pt', name: 'Putter', kind: 'putter', full: 0 }];
const RHO = 1.2, m = .0459, A = .001432, R = .02135, k = .5 * RHO * A / m;
const aero = (s, w) => { const S = clamp(w * R / Math.max(s, 5), 0, .5); return [.205 + .24 * S + (s < 30 ? .06 * (1 - s / 30) : 0), Math.min(.30, .150 * Math.pow(S / .086, .52))]; };
function flat(v, la, w) { let x = 0, y = .02, a = Math.cos(la) * v, b = Math.sin(la) * v; const h = .01; for (let i = 0; i < 1200; i++) { const s = Math.hypot(a, b), [d, l] = aero(s, w); a += (-k * d * s * a - k * l * s * b) * h; b += (-k * d * s * b + k * l * s * a - 9.81) * h; x += a * h; y += b * h; if (y < 0) break; } return x; }
for (const c of CLUBS) if (c.full) { c.tab = []; for (let v = 0; v < 90; v += 1.5) { const f = v ? flat(v, c.la * Math.PI / 180, c.sp * (.35 + .65 * Math.min(1, v / 34)) * Math.PI / 30) : 0; c.tab.push(f); if (f > c.full * 1.25) break; } }
const speedFor = (c, d) => { const t = c.tab; let i = 1; while (i < t.length - 1 && t[i] < d) i++; return (i - 1 + (d - t[i - 1]) / (t[i] - t[i - 1])) * 1.5; };
// how the lie eats distance
export function lieK(c, l) { if (c.kind == 'putter') return 1; const w = c.kind == 'wood'; return l == 'tee' || l == 'fairway' || l == 'green' ? 1 : l == 'semi' ? .96 : l == 'path' || l == 'road' ? .92 : l == 'bunker' ? (c.id == 'sw' ? .72 : c.id == 'pw' ? .66 : w ? .4 : .62) : l == 'rough' ? (w ? .78 : .87) : w ? .7 : .82; }
export let MU = .62;
export function launch(c, power, err, aim, o = {}) {
  const rnd = o.rnd || Math.random, l = o.lie || 'fairway';
  if (c.kind == 'putter') { const v = Math.sqrt(2 * MU * Math.max(.02, power * o.D)) * (l == 'green' ? 1 : 1.05), dir = aim + (err * .9 + (rnd() - .5) * .75) * Math.PI / 180; return { v, la: 0, spin: 0, dir, vel: new THREE.Vector3(Math.sin(dir) * v, 0, -Math.cos(dir) * v), w: 0, axis: 0, putt: true }; }
  const bad = l == 'rough' || l == 'forest' ? 1.35 : l == 'bunker' ? 1.3 : 1, over = Math.max(0, power - 1), e = clamp(err * bad * (1 + over * 6), -2.4, 2.4), q = 1 - Math.min(.14, e * e * .032);
  const v = speedFor(c, Math.max(.6, c.full * lieK(c, l) * power * q * (1 + (rnd() - .5) * .055 * bad))), la = (c.la + (rnd() - .5) * 1.2 - Math.abs(e) * .3) * Math.PI / 180, dir = aim + (e * 1.9 + (rnd() - .5) * 2.6 * bad) * Math.PI / 180, axis = clamp(e * 12 + (rnd() - .5) * 2, -36, 36) * Math.PI / 180, sp = c.sp * (.35 + .65 * Math.min(1, v / 34)) * (l == 'rough' || l == 'forest' ? .7 : 1) * (1 + (rnd() - .5) * .08);
  return { v, la: la * 180 / Math.PI, spin: sp, dir, vel: new THREE.Vector3(Math.sin(dir) * Math.cos(la) * v, Math.sin(la) * v, -Math.cos(dir) * Math.cos(la) * v), w: sp * Math.PI / 30, axis };
}
// rain makes greens slower and landings softer
export function setWet(w) { MU = .62 * (1 + .30 * w); const b = { fairway: [.36, .60, 1.25], green: [.26, .46, .62], tee: [.36, .6, 1.3], semi: [.26, .45, 3], rough: [.16, .28, 7] }; for (const k in b) GR[k] = [b[k][0] * (1 - .32 * w), b[k][1] * (1 - .14 * w), b[k][2] * (1 + (k == 'green' ? .30 : .55) * w)]; }
const cells = new Map(); let built = 0; const near = (x, z) => { if (!built) { built = 1; trees.forEach(t => { const q = Math.floor(t[0] / 12) + ',' + Math.floor(t[1] / 12); cells.has(q) ? cells.get(q).push(t) : cells.set(q, [t]); }); } const o = [], i = Math.floor(x / 12), j = Math.floor(z / 12); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const c = cells.get((i + a) + ',' + (j + b)); if (c) o.push(...c); } return o; }; export const treesNear = near;
const up = new THREE.Vector3(), rel = new THREE.Vector3(), lift = new THREE.Vector3(), n = new THREE.Vector3(), t = new THREE.Vector3();
const TH = [13, 14, 15, 4.6, 17], TR = [5, 3.4, 4.4, 2.2, 3.0], GR = { fairway: [.36, .60, 1.25], green: [.26, .46, MU], tee: [.36, .6, 1.3], semi: [.26, .45, 3.0], rough: [.16, .28, 7], forest: [.18, .30, 6], bunker: [.04, .10, 16], path: [.55, .74, 1.0], road: [.68, .85, .7], out: [.25, .4, 4] };
export class Ball {
  constructor(pos, L, wind, pin, o = {}) { this.p = pos.clone(); this.v = L.vel.clone(); this.w = L.w; this.ax = L.axis; this.wind = wind; this.pin = pin; this.o = o; this.putt = !!L.putt; this.state = L.putt ? 'roll' : 'fly'; this.t = 0; this.apex = 0; this.carry = 0; this.b = 0; this.start = pos.clone(); this.ev = []; this.y0 = pos.y; this.rnd = o.rnd || Math.random; this.dry = [pos.x, pos.z]; this.tr = near(pos.x, pos.z); this.tx = pos.x; this.tz = pos.z; }
  step(h) {
    const { p, v } = this; this.t += h; const L = lie(p.x, p.z), g = height(p.x, p.z); if (L != 'water' && L != 'out' && sdf.wat(p.x, p.z) < -.6) { this.dry[0] = p.x; this.dry[1] = p.z; }
    if (this.state == 'fly') {
      const wf = clamp((p.y - g) / 18, .25, 1.15); rel.set(v.x - this.wind.x * wf, v.y, v.z - this.wind.y * wf); const s = rel.length(), [Cd, Cl] = aero(s, this.w); this.w *= Math.exp(-h / 26);
      t.set(-rel.z, 0, rel.x).normalize(); up.crossVectors(t, rel).normalize(); if (up.y < 0) up.negate(); lift.copy(up).multiplyScalar(Math.cos(this.ax)).addScaledVector(t, Math.sin(this.ax));
      v.addScaledVector(rel, -k * Cd * s * h).addScaledVector(lift, k * Cl * s * s * h); v.y -= 9.81 * h; p.addScaledVector(v, h); this.apex = Math.max(this.apex, p.y - this.y0);
      if (Math.hypot(p.x - this.tx, p.z - this.tz) > 5) { this.tr = near(p.x, p.z); this.tx = p.x; this.tz = p.z; }
      const far = Math.hypot(p.x - this.start.x, p.z - this.start.z) > 3;
      if (!this.o.free) for (const q of this.tr) { const dx = p.x - q[0], dz = p.z - q[1], d2 = dx * dx + dz * dz, r = TR[q[2]] * q[3]; if (d2 > r * r) continue; const H = TH[q[2]] * q[3], y = p.y - height(q[0], q[1]); if (y > H || y < 0 || !far && q[2] != 3) continue; if (y < H * .28) { if (d2 < .07 && this.hit !== q) { this.hit = q; v.x *= -.35; v.z *= -.35; this.ev.push('tree'); } continue; } const e = (y / H - .62) / .4; if (d2 / (r * r) + e * e < 1) { if (this.inTree !== q) { this.ev.push('leaf'); this.inTree = q; } v.multiplyScalar(Math.exp(-2.6 * h)); v.x += (this.rnd() - .5) * h * 120; v.z += (this.rnd() - .5) * h * 120; this.w *= .985; } }
      const gn = height(p.x, p.z), ln = lie(p.x, p.z); if (ln == 'water' && p.y < waterLevel(p.x, p.z) + R) { this.end('water'); return; }
      if (p.y < gn + R && ln != 'water') { if (!this.b) this.carry = Math.hypot(p.x - this.start.x, p.z - this.start.z); this.b++; p.y = gn + R; normal(p.x, p.z, n); const vn = v.dot(n), [e, f] = GR[ln] || GR.semi; t.copy(v).addScaledVector(n, -vn); const back = clamp(this.w * R / Math.max(t.length(), 1), 0, 1) * .18; t.multiplyScalar(clamp(f - back, .05, 1)); const ee = e * clamp(1 - Math.abs(vn) * .012, .5, 1); v.copy(t).addScaledVector(n, -vn * ee); this.w *= .45; this.ax *= .4; this.bl = ln; this.bv = Math.abs(vn); this.ev.push(ln == 'bunker' ? 'sand' : 'bounce'); if (v.dot(n) < .55) this.state = 'roll'; }
      if (p.y < -60 || this.t > 25) { this.end('out'); return; }
      this.cup(gn);
    } else if (this.state == 'roll') {
      if (this.cup(p.y - R)) return; if (L == 'water') { this.end('water'); return; } if (L == 'out') { this.end('out'); return; }
      normal(p.x, p.z, n); const [, , mu] = GR[L] || GR.semi, s = Math.hypot(v.x, v.z); v.x += 9.81 * n.x * n.y * h * .72; v.z += 9.81 * n.z * n.y * h * .72; const d = mu * h; if (s <= d + 1e-4 || (s < .10 && Math.hypot(n.x, n.z) * 9.81 * .72 < mu)) { this.end(L); return; } const q = (s - d) / s; v.x *= q; v.z *= q; p.x += v.x * h; p.z += v.z * h; p.y = height(p.x, p.z) + R; if (this.t > 45) this.end(L);
    }
  }
  cup(g) { const { p, v, pin } = this, dx = p.x - pin[0], dz = p.z - pin[1], d = Math.hypot(dx, dz), y = p.y - g; if (this.near === undefined || d < this.near) { this.near = d; this.nx = p.x; this.nz = p.z; } if (this.o.nocup || d > .075 || y > 2.35) return false; const s = Math.hypot(v.x, v.z); if (y < .12 && s >= 1.8 && d < .06 && this.putt && !this.lip) { this.lip = 1; this.ev.push('lip'); } if (y < .12 && s < 1.8 && d < .06) { p.set(pin[0], g - .07, pin[1]); this.end('hole'); return true; } if (d < .034 && !this.stick && !this.putt) { this.stick = 1; this.ev.push('pin'); v.x *= -.12; v.z *= -.12; if (this.state == 'fly') v.y *= .5; } return false; }
  end(l) { this.state = 'done'; this.lie = inMap(this.p.x, this.p.z) ? l : 'out'; this.total = Math.hypot(this.p.x - this.start.x, this.p.z - this.start.z); this.toPin = Math.hypot(this.p.x - this.pin[0], this.p.z - this.pin[1]); if (!this.b) this.carry = this.putt ? 0 : this.total; }
}
// deterministic look-ahead used for the green power field, the caddie and the putting line
const mid = () => .5;
export function predict(c, power, aim, from, o, trace) { const b = new Ball(from, launch(c, power, 0, aim, { ...o, rnd: mid }), o.wind, o.pin, { rnd: mid, nocup: o.nocup, free: o.free }); let i = 0; while (b.state != 'done' && i++ < 6000) { b.step(b.state == 'fly' ? .012 : .02); if (trace && i % 4 == 0) trace.push(b.p.clone()); } if (b.state != 'done') b.end('rough'); return b; }
// power so that the ball finishes `dist` metres along the aim line
export function solve(c, aim, from, dist, o) { const f = p => { const b = predict(c, p, aim, from, { ...o, nocup: true, free: true }), dx = b.p.x - from.x, dz = b.p.z - from.z; if (b.lie == 'water') { return Math.hypot(b.p.x - from.x, b.p.z - from.z) - dist; } return dx * Math.sin(aim) - dz * Math.cos(aim) - dist; }; if (f(1) < 0) return { p: 1, short: true }; let a = .02, b = 1; for (let i = 0; i < 9; i++) { const q = (a + b) / 2; f(q) < 0 ? a = q : b = q; } return { p: (a + b) / 2 }; }
