// picture quality per device. Phones are tuned for an iPhone 13 and up, computers get more, and the frame rate decides the rest
import { clamp, mobile, LQ } from './core.js';
// px = most pixels drawn per frame, pr = highest pixel ratio, grass = share of the blades, sam = edge smoothing, sh = shadow map, half = mirror and shadows every other frame
export const QN = ['Låg', 'Mellan', 'Hög', 'Max'], QV = ['lag', 'mellan', 'hog', 'max'];
const LV = [{ pr: .85, px: .7e6, grass: .4, sam: 2, sh: 1024, half: 1 }, { pr: 1.25, px: 1.5e6, grass: .7, sam: 4, sh: 2048, half: 1 }, { pr: 1.6, px: 2.6e6, grass: 1, sam: 4, sh: mobile ? 2048 : 4096, half: mobile ? 1 : 0 }, { pr: 2, px: 6e6, grass: 1, sam: 4, sh: 4096, half: 0 }];
export function gpuName(gl) { try { const e = gl.getExtension('WEBGL_debug_renderer_info'); return String(gl.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : gl.RENDERER)); } catch { return ''; } }
export function guess(gpu, phone = mobile) { if (/swiftshader|llvmpipe|basic render|software/i.test(gpu)) return 0; if (phone) return /adreno.{0,6} ([3-5]\d\d|6[01]\d)|mali-[t4]|mali-g(31|51|52|57|71|72)\b|powervr/i.test(gpu) ? 1 : 2; if (/intel/i.test(gpu) && !/arc/i.test(gpu)) return 1; if (/nvidia|geforce|rtx|radeon rx|apple m\d|arc/i.test(gpu)) return 3; return 2; }
export function makeQuality({ gpu, store, apply }) {
  const q = { lvl: 2, pr: 1, set: 'auto', base: guess(gpu) }; let T = [], good = 0, lock = 0, ref = 99, cap = 0, try_ = null, seen = 0;
  const top = l => Math.min(LV[l].pr, Math.max(1, devicePixelRatio || 1), Math.sqrt(LV[l].px / Math.max(1, innerWidth * innerHeight)));
  const save = () => { if (q.set == 'auto') store.set('gq', { l: q.lvl, p: +(q.pr / top(q.lvl)).toFixed(2), b: q.base }); }, go = () => { q.v = LV[q.lvl]; T = []; seen = 0; good = 0; apply(q); save(); };
  q.choose = s => { q.set = QV.includes(s) ? s : 'auto'; lock = cap = 0; ref = 99; try_ = null; if (q.set != 'auto') { q.lvl = QV.indexOf(s); q.pr = top(q.lvl); } else { const o = store.get('gq', null); if (o && o.b === q.base && o.l >= 0 && o.l < 4) { q.lvl = o.l; q.pr = top(q.lvl) * clamp(o.p, .5, 1); } else { q.lvl = q.base; q.pr = top(q.lvl) * (mobile ? .7 : .9); } } go(); };
  q.fit = () => { q.pr = Math.min(q.pr, top(q.lvl)); };
  // called every frame with the time since the last one; calm = the picture stands still enough to change size unnoticed
  q.frame = (ms, calm) => {
    if (ms > 250) { T = []; return; } T.push(ms); if (T.length < 50) return; const m = T.sort((a, b) => a - b)[25]; T = []; if (seen++ < 1) return; ref = Math.min(ref, m);
    const slow = m > (cap ? 40 : 21.5), auto = q.set == 'auto', lo = top(q.lvl) * (auto ? .72 : .6);
    if (slow) {
      good = 0; if (!calm && m < 30) return;
      if (try_ && try_.up) { q.pr = try_.pr; q.lvl = try_.l; try_ = null; lock = 1; go(); return; }
      // a phone in low power mode holds 30 pictures a second whatever we draw: then give the sharpness back
      if (try_ && try_.n >= 2 && m > 31 && m < 35.5 && m > try_.m * .93) { q.pr = try_.pr; q.lvl = try_.l; cap = 1; try_ = null; go(); return; }
      try_ = try_ ? { ...try_, n: try_.n + 1 } : { pr: q.pr, l: q.lvl, m, n: 1 };
      if (q.pr > lo * 1.01) q.pr = Math.max(lo, q.pr * .85); else if (auto && q.lvl > 0) { q.lvl--; q.pr = Math.min(q.pr, top(q.lvl)); } else return; go(); return;
    }
    if (try_ && !try_.up) { try_ = null; if (!cap) lock = 1; } if (++good > 3 && try_) try_ = null;
    if (auto && !lock && calm && good >= (cap ? 2 : 5) && m < (cap ? 36 : Math.max(17.8, ref * 1.1))) { const t = top(q.lvl); if (q.pr < t * .99) { try_ = { up: 1, pr: q.pr, l: q.lvl }; q.pr = Math.min(t, q.pr * 1.15); go(); } else if (q.lvl < (mobile ? 2 : 3) && top(q.lvl + 1) >= q.pr) { try_ = { up: 1, pr: q.pr, l: q.lvl }; q.lvl++; go(); } }
  };
  if (LQ) { q.choose = s => { q.set = s; q.lvl = 1; q.pr = 1; q.v = LV[1]; apply(q); }; q.frame = () => { }; } return q;
}
