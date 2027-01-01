import { HOLE, BX, BZ, CX, CZ, X0, X1, Z0, Z1, HGT, trees, THREE, U, uni, GLSL, height, normal, sdf, course, SUN, mobile, LQ, rng, tex, clamp, lerp, sst, loadImg, inMap } from './core.js';
import { Reflector } from 'three/examples/jsm/objects/Reflector.js';
import { Tree } from '../node_modules/@dgreenheck/ez-tree/src/lib/tree.js';
import presets from './presets.js';
import skyUrl from '../build/sky.jpg'; import skysUrl from '../build/skys.png'; import grassUrl from '../build/grass.jpg'; 
import lAsh from '../build/leaf_ash.webp'; import lAspen from '../build/leaf_aspen.webp'; import lOak from '../build/leaf_oak.webp'; import lPine from '../build/leaf_pine.webp';
import bBirch from '../build/bark_birch.jpg'; import bOak from '../build/bark_oak.jpg'; import bPine from '../build/bark_pine.jpg';
export { skyUrl };
export const HAZE = new THREE.Color(.50, .60, .74);
const Q = LQ ? .25 : mobile ? .36 : 1;
// ---------------------------------------------------------------- sky
const skyFrag = `varying vec3 vD;uniform sampler2D t;uniform float g,ro,sk;uniform vec4 ms;const float PI=3.14159265;
vec3 skyc(vec3 d){float el=asin(clamp(d.y,-1.,1.))*180./PI;float v=clamp((90.-el)/96.,0.,.996);float u=atan(d.x,-d.z)/(2.*PI)+.5+ro;vec3 c=pow(texture2D(t,vec2(u,v)).rgb,vec3(2.2));c=c/max(vec3(.02),1.-.35*c)*sk;float m=ms.w*mix(1.,smoothstep(.75,0.,d.y),.55);if(ms.w>.9)m=mix(.80,1.,smoothstep(.6,0.,d.y));else m*=smoothstep(.45,0.,d.y);return mix(c,ms.rgb,clamp(m,0.,1.));}
void main(){vec3 d=normalize(vD);vec3 c=skyc(d);if(g>.5&&d.y<0.)c=mix(c,vec3(.10,.13,.045),smoothstep(0.,-.12,d.y));gl_FragColor=vec4(c,1.);}`;
export const skyMat = (t, g) => new THREE.ShaderMaterial({ uniforms: { t: { value: t }, g: { value: g }, ro: { value: .6033 }, sk: { value: 1 }, ms: { value: new THREE.Vector4(0, 0, 0, 0) } }, vertexShader: `varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}`, fragmentShader: skyFrag, side: THREE.BackSide, depthWrite: false, toneMapped: false });
export async function makeSky(scene, renderer) {
  const max = Math.min(renderer.capabilities.maxTextureSize, mobile || LQ ? 4096 : 8192), img = await loadImg(skyUrl); let src = img;
  if (img.width > max) { const c = document.createElement('canvas'); c.width = max; c.height = img.height * max / img.width | 0; c.getContext('2d').drawImage(img, 0, 0, c.width, c.height); src = c; }
  const t = new THREE.Texture(src); t.flipY = false; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.wrapS = THREE.RepeatWrapping; t.needsUpdate = true;
  const m = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), skyMat(t, 0)); m.frustumCulled = false; m.renderOrder = 5; scene.add(m);
  const ts = await tex(skysUrl, { nomip: true }); ts.wrapS = THREE.RepeatWrapping; const es = new THREE.Scene(); const em = new THREE.Mesh(new THREE.SphereGeometry(10, 32, 24), skyMat(ts, 1)); es.add(em);
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(es, .01).texture; scene.environmentIntensity = .95; pm.dispose(); return m;
}
// ---------------------------------------------------------------- terrain
export async function makeTerrain(scene) {
  const n = LQ ? 20 : 32, P = [], I = []; for (let j = -1; j <= n + 1; j++) for (let i = -1; i <= n + 1; i++) { const e = i < 0 || j < 0 || i > n || j > n; P.push(clamp(i, 0, n) / n, e ? -1 : 0, clamp(j, 0, n) / n); }
  const W = n + 3; for (let j = 0; j < W - 1; j++) for (let i = 0; i < W - 1; i++) { const a = j * W + i; I.push(a, a + W, a + 1, a + 1, a + W, a + W + 1); }
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => i % 3 == 1 ? 1 : 0), 3)); g.setIndex(I); const MAXT = 900, ta = new THREE.InstancedBufferAttribute(new Float32Array(MAXT * 3), 3); ta.setUsage(THREE.DynamicDrawUsage); g.setAttribute('tl', ta);
  const tg = await tex(grassUrl, { srgb: true, repeat: true, aniso: 16 }); U.tG = { value: tg };
  const m = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 });
  m.onBeforeCompile = s => {
    uni(s); s.uniforms.tG = U.tG;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 tl;varying vec3 vW;' + GLSL + HGT).replace('#include <begin_vertex>', 'vec3 transformed;transformed.xz=tl.xy+position.xz*tl.z;transformed.y=hgt(transformed.xz)+position.y*tl.z*.06;vW=transformed;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vW; uniform sampler2D tG; float gRough; float gTreeSh; float gSpec;` + GLSL + GROUND)
      .replace('#include <color_fragment>', `vec3 gN; vec3 alb=ground(vW,gN); diffuseColor.rgb=alb;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gRough;')
      .replace('#include <normal_fragment_begin>', `vec3 normal=normalize((viewMatrix*vec4(gN,0.)).xyz); vec3 nonPerturbedNormal=normal;`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
 reflectedLight.directDiffuse*=gTreeSh; reflectedLight.directSpecular*=gTreeSh*.35; reflectedLight.indirectDiffuse*=mix(.72,1.,gTreeSh); reflectedLight.indirectSpecular*=mix(.35,1.0,gSpec); reflectedLight.directSpecular*=1.+gSpec;`);
  };
  const t = new THREE.Mesh(g, m); t.receiveShadow = true; t.frustumCulled = false; scene.add(t);
  // choose tiles by distance to the camera
  const fw = new THREE.Vector3(); let last = [1e9]; t.userData.lod = (cam, force) => { const c = cam.position; cam.getWorldDirection(fw); const key = [c.x, c.z, fw.x, fw.z, c.y]; if (!force && Math.hypot(key[0] - last[0], key[1] - last[1]) < 1.5 && Math.hypot(key[2] - last[2], key[3] - last[3]) < .03 && Math.abs(key[4] - last[4]) < 1.5) return; last = key; let k = 0; const a = ta.array, L = Math.hypot(fw.x, fw.z) || 1, fx = fw.x / L, fz = fw.z / L, flat = L > .75, K = LQ ? 1.2 : mobile ? 1.35 : 1.8;
    const rec = (x, z, s) => { const dx = Math.max(x - c.x, 0, c.x - x - s), dz = Math.max(z - c.z, 0, c.z - z - s), d = Math.hypot(dx, dz, c.y * .5); if (flat && d > 30) { const m = (x + s / 2 - c.x) * fx + (z + s / 2 - c.z) * fz; if (m < -s * .75 - 25) return; } if (s > 16 && d < s * K) { const h = s / 2; rec(x, z, h); rec(x + h, z, h); rec(x, z + h, h); rec(x + h, z + h, h); return; } if (k < MAXT) { a[k * 3] = x; a[k * 3 + 1] = z; a[k++ * 3 + 2] = s; } };
    for (let i = -2; i < 2; i++) for (let j = -2; j < 2; j++) rec(i * 1024, j * 1024, 1024); g.instanceCount = k; ta.needsUpdate = true; }; return t;
}
export const COL = `
const vec3 cFw=vec3(.098,.150,.036); const vec3 cTee=vec3(.088,.146,.034); const vec3 cGr=vec3(.108,.178,.048); const vec3 cSemi=vec3(.076,.115,.028); const vec3 cFes=vec3(.300,.225,.092); const vec3 cField=vec3(.115,.170,.045);
float fescue(vec2 p,vec3 a,vec3 b){ float n=texture2D(tN,p*.011).r*.6+texture2D(tN,p*.043).g*.4; float f=smoothstep(4.5,8.5,-a.r+(n-.5)*7.)*smoothstep(3.,6.,-a.g)*smoothstep(2.4,5.,-b.g)*smoothstep(.8,2.4,-b.b)*smoothstep(.6,3.2,-b.r)*(1.-smoothstep(-6.,1.,decC(p).g)); return f*smoothstep(.30,.52,n+.12); }
`;
const GROUND = COL + `
vec3 ground(vec3 w,out vec3 N){
 vec2 p=w.xz; float ins=inside(p); float dist=length(w-camP); vec4 h=texture2D(tH,muv(p)); vec2 sl=h.xy*ins;
 vec4 n1=texture2D(tN,p*.0071),n2=texture2D(tN,p*.061),n3=texture2D(tN,p*.53+.3),n4=texture2D(tN,p*3.1);
 float ed=(n3.b-.5)*.30+(n4.b-.5)*.12; vec3 A=decA(p),B=decB(p); A=mix(vec3(-12.,-12.,-6.),A,ins); B=mix(vec3(-12.,-12.,-6.),B,ins);
 vec3 gt=texture2D(tG,p*.55).rgb*.55+texture2D(tG,p.yx*.137+.37).rgb*.45; float gl=dot(gt,vec3(.3,.6,.1))/.062; gl=mix(1.,gl,.75); float fd=smoothstep(140.,8.,dist);
 float det=mix(1.,gl,.55*fd+.12); float macro=.80+.40*n1.r; float blot=.88+.24*n2.g;
 float fes=fescue(p,A,B);
 vec3 rough=mix(cSemi*vec3(1.18,1.0,.95),cSemi,n1.g)*macro*blot*det; vec3 fsc=mix(cFes,cFes*vec3(.72,.86,.7),n2.r)*(.62+.6*n3.g)*mix(1.,gl,.6*fd+.15)*(.82+.36*n1.b);
 vec3 c=mix(rough,fsc,fes*.92); gRough=1.; float rel=.35+.4*fes;
 // fields and woodland floor beyond
 vec3 C=mix(vec3(-12.,-24.,-24.),decC(p),ins); float fm=smoothstep(-.4,.4,C.b+ed*3.); float row=.93+.07*sin(p.x*5.2+p.y*1.1)*smoothstep(160.,20.,dist); c=mix(c,cField*(.85+.3*n1.r)*(.9+.2*n2.b)*row*mix(1.,det,.6),fm);
 {float fo=smoothstep(-2.,4.,C.g+(n2.g-.5)*7.);vec3 fl=mix(vec3(.055,.075,.022),vec3(.105,.080,.040),smoothstep(.35,.65,n2.r))*(.6+.7*n3.g)*mix(1.,gl,.5*fd);c=mix(c,fl,fo*.92);rel+=.25*fo;} float o=1.-ins; float pat=texture2D(tN,p*.00071+.2).r; vec3 fr=mix(vec3(.23,.21,.07),vec3(.075,.125,.030),smoothstep(.42,.5,pat)); fr=mix(fr,vec3(.12,.16,.045),smoothstep(.58,.62,pat)); c=mix(c,fr*(.85+.3*n1.g),o*.85);
 // mown surfaces
 float f=smoothstep(-.06,.06,A.r+ed); float st=sin((p.x*.98+p.y*.10)*1.05); float stripe=smoothstep(-.25,.25,st)*2.-1.; vec3 fw=cFw*(1.+.085*stripe*smoothstep(600.,60.,dist))*macro*mix(1.,blot,.6)*mix(1.,det,.75); fw=mix(fw,vec3(.17,.175,.055),smoothstep(.55,.85,n2.r*.6+n1.b*.4)*.35);
 float fr1=smoothstep(-2.6,-2.4,A.r+ed)*(1.-f); c=mix(c,cSemi*1.12*macro*det,fr1*.9); c=mix(c,fw,f); rel=mix(rel,.10,f);
 float te=smoothstep(-.05,.05,B.g+ed*.35); float ts=smoothstep(-.2,.2,sin(p.x*3.9))*2.-1.; vec3 tc=cTee*(1.+.06*ts)*(.9+.2*n2.g)*mix(1.,det,.85); float wear=smoothstep(.62,.9,n3.r*.6+n2.b*.5)*.35; tc=mix(tc,vec3(.14,.115,.055),wear*.5); c=mix(c,tc,te); rel=mix(rel,.06,te);
 float ap=smoothstep(-2.6,-2.4,A.g+ed)*(1.-smoothstep(-.05,.05,A.g)); c=mix(c,cFw*1.04*macro*det,ap); float g=smoothstep(-.05,.05,A.g+ed*.2); float gs=smoothstep(-.3,.3,sin((p.x*.8+p.y*.6)*2.6))*2.-1.; c=mix(c,cGr*(1.+.05*gs)*(.95+.1*n2.g)*mix(1.,det,.3),g); rel=mix(rel,.02,g);
 // sand
 float bk=smoothstep(-.07,.05,A.b+ed*.55); vec3 sand=vec3(.50,.415,.29)*(.90+.14*n2.g+.10*(n4.r-.5)+.05*sin(dot(p,vec2(8.,17.))+n2.r*14.)); float lip=smoothstep(-.42,-.05,A.b+ed)*(1.-bk); c=mix(c,vec3(.085,.075,.035),lip*.55); c=mix(c,sand,bk); rel=mix(rel,.12,bk);
 // gravel path & asphalt road
 float pa=smoothstep(-.18,.12,B.b+ed*.7); float road=smoothstep(3.0,3.4,B.b); vec3 grv=vec3(.33,.295,.24)*(.78+.30*n4.g+.22*n4.r)*(.9+.2*n2.r); float rut=smoothstep(.55,.2,abs(B.b-.62)); grv*=1.+.10*rut; float asp=smoothstep(-.15,.10,C.r+ed*.3); grv=mix(grv,vec3(.085,.088,.092)*(.85+.25*n4.g+.1*n2.r),asp); grv=mix(grv,vec3(.50),smoothstep(.16,.08,abs(C.r-.52))*asp*.75*smoothstep(120.,30.,dist)); c=mix(c,grv,max(pa,asp)); rel=mix(rel,.25,pa);
 // muddy bank + reeds line
 float mud=smoothstep(-1.5,-.1,B.r+ed*2.); vec3 md=mix(vec3(.12,.095,.05),vec3(.045,.05,.022),smoothstep(-.6,.3,B.r)); c=mix(c,md*(.75+.5*n3.r),mud*(1.-te));
 gTreeSh=mix(1.,texture2D(tS,muv(p)).r,ins); gTreeSh=smoothstep(.05,1.,gTreeSh)*cloudSh(p);
 vec2 mic=(vec2(n4.r-texture2D(tN,p*3.1+vec2(.012,0.)).r,n4.r-texture2D(tN,p*3.1+vec2(0.,.012)).r)*2.2+vec2(n3.r-texture2D(tN,p*.53+.3+vec2(.012,0.)).r,n3.r-texture2D(tN,p*.53+.3+vec2(0.,.012)).r)*2.2)*rel*fd;
 N=normalize(vec3(-sl.x+mic.x,1.,-sl.y+mic.y));
 float hard=max(pa,asp); float pud=smoothstep(.50,.62,n2.r*.6+n1.g*.5)*hard; gSpec=wx.y*(hard*.45+pud*.55); c*=1.-wx.y*mix(mix(.20,.10,g),.42,max(hard,bk)); gRough=mix(1.,mix(.55,.06,pud),wx.y*hard); gRough=mix(gRough,.78,wx.y*g); rel*=1.-.8*wx.y*pud;
 float gm=(1.-bk)*(1.-pa)*(1.-mud); vec3 V=normalize(camP-w); float back=pow(max(dot(-V,sun),0.),3.)*wx.z; c*=1.+gm*back*vec3(.55,.60,.2); return max(c,vec3(.004)); }
`;
// ---------------------------------------------------------------- grass
function bladeGeo(n, seg, w, bend, r, spread) {
  const p = [], idx = []; for (let b = 0; b < n; b++) { const a = r() * 6.283, ox = (r() - .5) * spread, oz = (r() - .5) * spread, h = .6 + .4 * r(), be = bend * (.4 + r()), ph = r(), dx = Math.cos(a), dz = Math.sin(a), o = p.length / 6; for (let s = 0; s <= seg; s++) { const t = s / seg, ww = w * (1 - t * t * .92) * .5; for (const k of (s == seg ? [0] : [-1, 1])) p.push(ox + dx * be * t * t - dz * ww * k, h * t, oz + dz * be * t * t + dx * ww * k, t, ph, k); } for (let s = 0; s < seg; s++) { const q = o + s * 2; if (s < seg - 1) idx.push(q, q + 1, q + 2, q + 2, q + 1, q + 3); else idx.push(q, q + 1, q + 2); } }
  const g = new THREE.InstancedBufferGeometry(), F = new Float32Array(p), ib = new THREE.InterleavedBuffer(F, 6); g.setAttribute('position', new THREE.InterleavedBufferAttribute(ib, 3, 0)); g.setAttribute('bl', new THREE.InterleavedBufferAttribute(ib, 3, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(F.length / 2).map((_, i) => i % 3 == 1 ? 1 : 0), 3)); g.setIndex(idx); return g;
}
export function makeGrass(scene) {
  const r = rng(11), out = [];
  const layer = (o) => {
    const g = bladeGeo(o.n, o.seg, 1, o.bend, r, o.spread), N = o.count * Q | 0, a = new Float32Array(N * 4); for (let i = 0; i < N * 4; i++) a[i] = r(); g.setAttribute('off', new THREE.InstancedBufferAttribute(a, 4)); g.instanceCount = N;
    const m = new THREE.MeshStandardMaterial({ roughness: .85, side: THREE.DoubleSide }); const L = { value: o.L };
    m.onBeforeCompile = s => {
      uni(s); s.uniforms.L = L; s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
attribute vec3 bl; attribute vec4 off; uniform float L; varying vec4 vG; varying vec3 vC;` + GLSL + HGT + COL).replace('#include <begin_vertex>', `
 vec2 c0=camP.xz+normalize(-vec2(viewMatrix[0][2],viewMatrix[2][2]))*L*${(o.fwd ?? .30).toFixed(2)}; vec2 p=mod(off.xy*L-c0+L*.5,L)-L*.5+c0; float d=length(p-camP.xz); float ins=inside(p);
 vec3 A=mix(vec3(-12.,-12.,-6.),decA(p),ins),B=mix(vec3(-12.,-12.,-6.),decB(p),ins); vec4 hh=texture2D(tH,muv(p)); float y=hgt(p); vec3 CC=decC(p); vec4 nn=texture2D(tN,p*.061); float n1r=texture2D(tN,p*.0071).r;
 float edge=1.-smoothstep(L*.34,L*.5,length(p-c0)); float ok=ins*step(B.r,-.25)*smoothstep(-.02,-.25,A.b)*smoothstep(.05,-.25,B.b)*step(CC.b,-.3)*(1.-smoothstep(1.,5.,CC.g)*.85); float fes=fescue(p,A,B);
 float te=step(0.,B.g),gr=step(0.,A.g),fw=step(0.,A.r),fr=step(-2.5,A.r)*(1.-fw); float S,wd; vec3 col; vec3 base;
 ${o.body}
 S*=edge*ok*(.65+.7*off.z); wd*=(.75+.5*off.w)*step(.004,S); float t=bl.x; float ang=off.w*6.283; mat2 R=mat2(cos(ang),sin(ang),-sin(ang),cos(ang));
 vec3 q=position; vec2 mid=q.xz; vec3 pos; pos.xz=R*(q.xz*wd); 
 float gust=texture2D(tN,p*.013-wind*time*.035).r; float sw=(gust*1.5+.25*sin(time*3.1+p.x*1.7+p.y*1.3+bl.y*6.))*S*t*t; pos.y=q.y*S; pos.xz+=normalize(wind+1e-3)*sw*${o.sway}*min(length(wind)*.22,1.3); pos.y-=sw*sw*.2;
 vec3 transformed=vec3(p.x+pos.x,y+pos.y-.004,p.y+pos.z);
 float sh=smoothstep(.05,1.,texture2D(tS,muv(p)).r)*cloudSh(p); vG=vec4(t,sh,fes,bl.y); vC=col*(.86+.28*bl.y)*(.80+.40*n1r);`)
        .replace('#include <beginnormal_vertex>', `vec3 objectNormal=normalize(vec3((bl.z)*.35*cos(off.w*6.283),1.,(bl.z)*.35*sin(off.w*6.283)));`)
        .replace('#include <project_vertex>', 'vec4 mvPosition=viewMatrix*vec4(transformed,1.); gl_Position=projectionMatrix*mvPosition;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vG; varying vec3 vC; uniform vec3 sun;uniform vec4 wx;').replace('#include <color_fragment>', 'diffuseColor.rgb=vC*(1.-.16*wx.y)*mix(.42,1.28,smoothstep(0.,.85,vG.x));')
        .replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal); vec3 nonPerturbedNormal=normal;')
        .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
 vec3 Vv=normalize(vViewPosition); float bk=pow(max(dot(-Vv,normalize((viewMatrix*vec4(sun,0.)).xyz)),0.),2.5)*wx.z; reflectedLight.directDiffuse*=(1.+bk*vec3(1.1,1.2,.35)*vG.x); reflectedLight.directDiffuse*=vG.y; reflectedLight.directSpecular*=vG.y*.35*vG.x; reflectedLight.indirectSpecular*=.25*vG.x; reflectedLight.indirectDiffuse*=mix(.70,1.,vG.y);`);
    };
    const e = new THREE.Mesh(g, m); e.frustumCulled = false; e.receiveShadow = o.recv; e.layers.set(1); scene.add(e); e.userData.L = L; e.userData.full = N; out.push(e);
  };
  // short turf close to camera
  layer({ n: 4, seg: 2, count: 64000, L: 8, spread: 5, bend: 2.2, sway: '.10', recv: true, fwd: .36, body: `S=mix(.030,.0125,max(te,gr));S=mix(S,.017,fw*(1.-te));S*=mix(1.,.0,step(.5,fes));wd=.0030+d*.00042; col=mix(cSemi*1.25,cTee*1.06*(1.+.06*(smoothstep(-.2,.2,sin(p.x*3.9))*2.-1.)),te);col=mix(col,cFw*1.05,fw*(1.-te));col=mix(col,cGr,gr);col*=mix(vec3(1.),vec3(1.35,1.12,.8),step(.86,bl.y));` });
  // semi rough
  layer({ n: 7, seg: 2, count: 30000, L: 44, spread: 26, bend: 9., sway: '.35', recv: true, body: `float sr=(1.-te)*(1.-gr)*(1.-fw);S=sr*mix(.075,.045,fr)*(.7+.7*nn.g);S*=1.-.6*fes;wd=.0055+d*.00030;col=mix(cSemi*1.30,cSemi*vec3(1.7,1.35,1.0),step(.70,bl.y)*nn.r);` });
  // tall golden fescue
  layer({ n: 8, seg: 2, count: 36000, L: 150, spread: 60, bend: 26., sway: '.42', recv: false, body: `S=step(.25,fes)*(.30+.34*nn.r)*mix(.6,1.,fes);wd=.0050+d*.00036;col=mix(cFes*1.35,cFes*vec3(.70,.90,.62),step(.72,bl.y)); col=mix(col,vec3(.42,.30,.15),step(.90,bl.y));` });
  // reeds at pond edges
  layer({ n: 6, seg: 3, count: 15000, L: 95, spread: 40, bend: 18., sway: '.25', recv: false, body: `float rn=texture2D(tN,p*.027+.4).g;ok=ins*smoothstep(-.9,-.5,B.r)*smoothstep(.9,.4,B.r)*smoothstep(.44,.58,rn)*step(B.g,-.6)*step(A.g,-1.5);S=(.55+.75*nn.r);wd=.0085+d*.00030;col=mix(vec3(.085,.135,.030),vec3(.26,.22,.09),step(.72,bl.y));` });
  return out;
}
// ---------------------------------------------------------------- water
export function makeWater(scene, renderer, hide) {

  const w = LQ ? 256 : mobile ? 512 : 1024, shape = new THREE.PlaneGeometry(1, 1);
  const sh = { name: 'W', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, tN: U.tN, time: U.time, sun: U.sun, tB: U.tB, wind: U.wind, wx: U.wx, sc: U.sc, splash: { value: new THREE.Vector4(0, 0, -1, 0) }, haze: { value: HAZE } },
    vertexShader: `uniform mat4 textureMatrix;varying vec4 vU;varying vec3 vW;void main(){vU=textureMatrix*vec4(position,1.);vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: `uniform sampler2D tDiffuse,tN,tB;uniform float time;uniform vec3 sun,haze,sc;uniform vec2 wind;uniform vec4 splash,wx;varying vec4 vU;varying vec3 vW;
float hgt(vec2 p){return texture2D(tN,p*.045+time*vec2(.011,.006)).g*.55+texture2D(tN,p*.16-time*vec2(.021,-.013)).b*.30+texture2D(tN,p*.55+time*vec2(-.03,.045)).a*.10;}
void main(){vec2 p=vW.xz;float d=length(cameraPosition-vW);float e=.06+d*.004;float sd=(texture2D(tB,vec2((p.x-(${X0.toFixed(1)}))/${(X1 - X0).toFixed(1)},(p.y-(${Z0.toFixed(1)}))/${(Z1 - Z0).toFixed(1)})).r*255.-128.)/127.*12.;if(sd<-1.6)discard;
 float h=hgt(p);vec2 g=vec2(hgt(p+vec2(e,0.))-h,hgt(p+vec2(0.,e))-h)/e*(.030+.011*length(wind))/(1.+d*.012);float cat=texture2D(tN,p*.008+time*.004).r;g*=.35+1.5*smoothstep(.35,.7,cat);
 if(splash.z>=0.){float r=length(p-splash.xy),q=splash.z;float env=exp(-q*.9)*smoothstep(q*3.2+.6,q*3.2-.3,r)*exp(-r*.10);g+=normalize(p-splash.xy+1e-3)*cos(r*7.-q*20.)*env*.32;}
 if(wx.w>0.&&d<60.){for(int k=0;k<2;k++){vec2 o=vec2(float(k)*.37,float(k)*.61);vec2 q=p*(2.2+float(k))+o*9.;vec2 ce=floor(q);float hs=fract(sin(dot(ce,vec2(12.99,78.23)))*43758.5);float ph=fract(time*1.25+hs);float n=floor(time*1.25+hs);vec2 of=fract(sin(vec2(dot(ce,vec2(41.,17.))+n*3.1,dot(ce,vec2(23.,71.))+n*5.7))*9341.7)*.6+.2;vec2 dl=q-ce-of;float r=length(dl);float ri=sin((r-ph*.42)*48.)*smoothstep(.09,0.,abs(r-ph*.42))*(1.-ph);g+=dl/max(r,.01)*ri*.55*smoothstep(60.,15.,d);}}
 vec3 N=normalize(vec3(-g.x,1.,-g.y));vec3 V=normalize(cameraPosition-vW);vec4 u=vU;u.xy+=N.xz*u.w*(.42*smoothstep(0.,14.,d)+.05);vec3 R=texture2DProj(tDiffuse,u).rgb;
 float F=.02+.98*pow(1.-max(dot(N,V),0.),5.);F=mix(F,1.,.06);vec3 deep=mix(vec3(.050,.055,.024),vec3(.014,.026,.018),smoothstep(0.,4.,sd));vec3 c=mix(deep,R,clamp(F*1.12,0.,1.));
 vec3 H=normalize(V+sun);float s=pow(max(dot(N,H),0.),900.)*14.+pow(max(dot(N,H),0.),120.)*.25;c+=sc*s*wx.z*wx.z;c=mix(haze*.9,c,exp(-d*.0007));gl_FragColor=vec4(c,1.);}` };
  const m = new Reflector(shape, { textureWidth: w, textureHeight: w, clipBias: .003, multisample: mobile ? 0 : 2, shader: sh }); m.rotation.x = -Math.PI / 2; 
  m.getRenderTarget().texture.type = THREE.HalfFloatType; const orig = m.onBeforeRender; m.onBeforeRender = function (r, s, c) { if (this.userData.skip) return; hide.forEach(g => g.visible = false); orig.call(this, r, s, c); hide.forEach(g => g.visible = true); };
  scene.add(m); m.userData.skip = true; m.visible = false;
  // the other ponds reflect a plain sky; the nearest one gets the real mirror
  const plain = new THREE.ShaderMaterial({ uniforms: { tN: U.tN, time: U.time, sun: U.sun, tB: U.tB, wind: U.wind, wx: U.wx, sc: U.sc, haze: { value: HAZE }, splash: { value: new THREE.Vector4(0, 0, -1, 0) } }, vertexShader: 'varying vec4 vU;varying vec3 vW;void main(){vU=vec4(0.);vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}', fragmentShader: sh.fragmentShader.replace('uniform sampler2D tDiffuse,', 'uniform sampler2D ').replace('vec3 R=texture2DProj(tDiffuse,u).rgb;', 'vec3 rd=reflect(-V,N);vec3 R=mix(haze*1.15,haze*mix(vec3(1.05),vec3(.42,.60,.92),step(.5,wx.z)),smoothstep(0.,.55,rd.y));R=mix(vec3(.10,.13,.06),R,smoothstep(.02,.14,rd.y));'), toneMapped: false });
  const ponds = course.water.map(p => { const b = p.b, q = new THREE.Mesh(shape, plain); q.rotation.x = -Math.PI / 2; q.scale.set(b[2] - b[0] + 5, b[3] - b[1] + 5, 1); q.position.set((b[0] + b[2]) / 2, p.l, (b[1] + b[3]) / 2); scene.add(q); return { ...p, q }; });
  m.userData.near = (x, z) => { let k = null, bd = 260; for (const p of ponds) { const d = Math.hypot(Math.max(p.b[0] - x, 0, x - p.b[2]), Math.max(p.b[1] - z, 0, z - p.b[3])); if (d < bd) { bd = d; k = p; } } if (k !== m.userData.k) { m.userData.k = k; for (const p of ponds) p.q.visible = p !== k; m.visible = !!k; m.userData.skip = !k; if (k) { m.position.copy(k.q.position); m.scale.copy(k.q.scale); m.updateMatrixWorld(); } } };
  m.userData.level = (x, z) => { let l = -99, bd = 9; for (const p of ponds) { const d = Math.hypot(Math.max(p.b[0] - x, 0, x - p.b[2]), Math.max(p.b[1] - z, 0, z - p.b[3])); if (d < bd) { bd = d; l = p.l; } } return l; }; return m;
}
// ---------------------------------------------------------------- trees
const KIND = [['oak_medium', lOak, bOak, 13, [.74, .92, .50]], ['aspen_medium', lAspen, bBirch, 14, [.48, .98, .62]], ['ash_medium', lAsh, bOak, 15, [.78, .98, .55]], ['bush_1', lAsh, bOak, 4.6, [.80, .95, .5]], ['pine_medium', lPine, bPine, 17, [.62, .82, .60]]];
export async function makeTrees(scene, renderer) {
  const NA = 8, R = LQ ? 192 : mobile ? 320 : 512, rtO = { type: THREE.UnsignedByteType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: 8, samples: 4 };
  const col = new THREE.WebGLRenderTarget(R * NA, R * KIND.length, rtO), nor = new THREE.WebGLRenderTarget(R * NA, R * KIND.length, rtO); const CAP = LQ ? 4 : mobile ? 4 : 14, pools = []; const info = [];
  const old = renderer.getRenderTarget(), oc = renderer.getClearColor(new THREE.Color()), oa = renderer.getClearAlpha(), oac = renderer.autoClear; renderer.autoClear = false;
  for (const rt of [col, nor]) { renderer.setRenderTarget(rt); renderer.setClearColor(rt === col ? 0x5d6e34 : 0x80ff80, 0); renderer.clear(); }
  for (let k = 0; k < KIND.length; k++) {
    const [pr, lu, bu, HT, tint] = KIND[k], t = new Tree(); t.options.copy(JSON.parse(JSON.stringify(presets[pr]))); if (k == 4) t.options.leaves.size *= 1.25; if (k == 1) { t.options.leaves.count = 16; t.options.branch.children[0] = 14; t.options.branch.start[1] = .38; } if (k == 0 || k == 2) t.options.branch.start[1] *= .75; if (k < 4) { t.options.leaves.count = t.options.leaves.count * (LQ ? 1 : mobile ? 1.3 : 1.7) | 0; t.options.leaves.size *= .80; } t.generate();
    const bg = t.branchesMesh.geometry, lg = t.leavesMesh.geometry; lg.computeBoundingBox(); bg.computeBoundingBox(); const bb = lg.boundingBox.clone().union(bg.boundingBox), sc = HT / bb.max.y; bg.scale(sc, sc, sc); lg.scale(sc, sc, sc); lg.computeBoundingBox(); const L = lg.boundingBox, cen = L.getCenter(new THREE.Vector3()), rad = Math.max(L.max.x - cen.x, L.max.z - cen.z, -L.min.x, -L.min.z), hs = L.getSize(new THREE.Vector3()).multiplyScalar(.5);
    // fluffy normals and crown self occlusion
    const lp = lg.attributes.position, ln = lg.attributes.normal, ao = new Float32Array(lp.count), v = new THREE.Vector3(), n = new THREE.Vector3(); for (let i = 0; i < lp.count; i++) { v.fromBufferAttribute(lp, i); n.set((v.x - cen.x) / hs.x, (v.y - cen.y) / hs.y, (v.z - cen.z) / hs.z); const d = n.length(); ao[i] = clamp(.26 + .74 * Math.pow(Math.min(d, 1), 1.7) + .12 * n.y, .18, 1.08); n.normalize(); n.x += ln.getX(i) * .45; n.y += ln.getY(i) * .45 + .15; n.z += ln.getZ(i) * .45; n.normalize(); ln.setXYZ(i, n.x, n.y, n.z); } lg.setAttribute('ao', new THREE.BufferAttribute(ao, 1));
    const lt = await tex(lu, { srgb: true, flipY: true }), bt = await tex(bu, { srgb: true, repeat: true, flipY: true }); const tc = new THREE.Color(...tint);
    const wind = s => { uni(s); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float ao;varying float vAO;uniform float time;uniform vec2 wind;uniform sampler2D tN;'); };
    const lm = new THREE.MeshStandardMaterial({ map: lt, color: tc, alphaTest: .42, alphaToCoverage: true, side: THREE.DoubleSide, roughness: .62, envMapIntensity: .8 }); lm.onBeforeCompile = s => { wind(s); s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
 vAO=ao; vec3 ip=vec3(instanceMatrix[3]); float ph=ip.x*.7+ip.z*.4; float g=texture2D(tN,ip.xz*.013-wind*time*.035).r; float hh=position.y/${HT.toFixed(1)}; transformed.x+=(sin(time*1.1+ph)*.10+g*.25)*hh*hh*length(wind)*.18; transformed+=.045*vec3(sin(time*4.3+position.y*3.+position.x*2.+ph),sin(time*5.1+position.x*3.),cos(time*3.7+position.z*2.6+ph))*min(length(wind)*.25,1.);`); leafFrag(s); };
    const bm = new THREE.MeshStandardMaterial({ map: bt, roughness: .95, bumpMap: bt, bumpScale: 1.5 }); bm.color.set(k == 1 ? 0xffffff : k == 4 ? 0xd8b8a0 : 0xb8aa98);
    pools.push([[lg, lm], [bg, bm]].map(([ge, ma]) => { const I = new THREE.InstancedMesh(ge, ma, CAP); I.count = 0; I.frustumCulled = false; I.layers.set(1); I.instanceMatrix.setUsage(THREE.DynamicDrawUsage); scene.add(I); return I; }));
    // bake impostor
    const hw = rad * 1.04, top = HT * 1.03; info.push([hw, top]); const cam = new THREE.OrthographicCamera(-hw, hw, top, -.02 * top, .1, 200), bs = new THREE.Scene(); const A = new THREE.Mesh(lg), Bm = new THREE.Mesh(bg); bs.add(A, Bm); bs.matrixWorldAutoUpdate = true;
    const mk = (map, at, normalPass) => new THREE.ShaderMaterial({ side: at ? THREE.DoubleSide : THREE.FrontSide, uniforms: { map: { value: map }, c: { value: at ? tc : bm.color } }, vertexShader: `${at ? 'attribute float ao;' : ''}varying vec2 u;varying float a;varying vec3 n;void main(){u=uv;a=${at ? 'ao' : 'smoothstep(-1.,1.,position.y*.15)*.7+.1'};n=normalize(mat3(modelViewMatrix)*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`, fragmentShader: `uniform sampler2D map;uniform vec3 c;varying vec2 u;varying float a;varying vec3 n;void main(){vec4 t=texture2D(map,u);${at ? 'if(t.a<.42)discard;' : ''}${normalPass ? 'gl_FragColor=vec4(normalize(n)*.5+.5,1.);' : 'gl_FragColor=vec4(sqrt(t.rgb*c*mix(.35,1.,a)),1.);'}}`, toneMapped: false });
    for (const [rt, np] of [[col, 0], [nor, 1]]) { A.material = mk(lt, 1, np); Bm.material = mk(bt, 0, np); for (let a = 0; a < NA; a++) { const th = a / NA * 6.28318; cam.position.set(Math.sin(th) * 60, 0, Math.cos(th) * 60); cam.lookAt(0, 0, 0); cam.updateMatrixWorld(); rt.viewport.set(a * R, k * R, R, R); rt.scissor.set(a * R, k * R, R, R); rt.scissorTest = true; renderer.setRenderTarget(rt); renderer.render(bs, cam); } }
  }
  renderer.setRenderTarget(old); renderer.setClearColor(oc, oa); renderer.autoClear = oac;
  // far trees
  const r = rng(77), list = trees.map(t => [...t]); const NF = LQ ? 1500 : mobile ? 3600 : 6500;
  for (let i = 0; i < NF; i++) { const x = CX + (r() - .5) * 2 * (BX + 760), z = CZ + (r() - .5) * 2 * (BZ + 760), o = Math.max(Math.abs(x - CX) - BX, Math.abs(z - CZ) - BZ); if (o < 5 || r() < o / 1100) continue; const field = z > 250 && x < -60 && x > -800, cl = Math.sin(x * .011 + 2) * Math.sin(z * .009 + 1) + .55 * Math.sin(x * .027 + z * .019), wall = field ? sst(300, 520, o) : .55 + sst(200, 420, o); if (cl + wall < .22) continue; if (Math.abs(x + 195 - (z + 460) * .25) < 14 && z < -460) continue; if (Math.abs(x + 412 + (z - 1180) * .18) < 14 && z > 900) continue; list.push([x, z, r() < .5 ? 4 : r() < .5 ? 1 : r() < .75 ? 2 : 0, .62 + Math.pow(r(), 1.4) * .85, r() * 6.283]); }
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
  const P = new Float32Array(list.length * 4), K = new Float32Array(list.length * 4); list.forEach((t, i) => { P.set([t[0], height(t[0], t[1]) - .15, t[1], t[4]], i * 4); K.set([t[2], t[3] * (t[2] == 3 ? 1 : 1), .82 + r() * .36, r()], i * 4); }); g.setAttribute('ip', new THREE.InstancedBufferAttribute(P, 4)); g.setAttribute('ik', new THREE.InstancedBufferAttribute(K, 4)); g.instanceCount = list.length;
  const m = new THREE.MeshStandardMaterial({ roughness: .8, alphaToCoverage: true, envMapIntensity: .8 }); m.onBeforeCompile = s => {
    uni(s); s.uniforms.tC = { value: col.texture }; s.uniforms.tNo = { value: nor.texture }; s.uniforms.dim = { value: info.map(a => new THREE.Vector2(...a)) };
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
attribute vec4 ip,ik;uniform vec2 dim[5];uniform vec2 wind,foc;uniform vec4 wx;uniform float time;uniform sampler2D tN;uniform vec3 camP;varying float vCl;varying vec2 vU;varying vec3 vX,vY,vZ;varying float vT;varying vec2 vQ;`).replace('#include <begin_vertex>', `
 vec2 to=cameraPosition.xz-ip.xz;float an=atan(to.x,to.y);vec3 X=vec3(cos(an),0.,-sin(an));int kk=int(ik.x+.5);vec2 dm=dim[kk]*ik.y;float fr=mod(floor((an-ip.w)/6.28318*8.+.5),8.);vec3 transformed=ip.xyz+X*position.x*dm.x+vec3(0.,1.,0.)*dm.y*(position.y*1.0194-.0194);vU=vec2((fr+position.x*.5+.5)/8.,(ik.x+.006+position.y*.988)/5.);vX=X;vZ=vec3(sin(an),0.,cos(an));{float n=texture2D(tN,ip.xz*.00125+vec2(.31,.12)-wind*time*.00016).r;vCl=1.-.55*wx.x*smoothstep(.52,.66,n)*smoothstep(60.,150.,length(ip.xz-foc));}vT=ik.z;vQ=vec2(ik.w,position.y);`)
      .replace('#include <project_vertex>', 'vec4 mvPosition=viewMatrix*vec4(transformed,1.);gl_Position=projectionMatrix*mvPosition;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tC,tNo;uniform vec3 sun,sc;uniform vec4 wx;varying float vCl;varying vec2 vU;varying vec3 vX,vZ;varying float vT;varying vec2 vQ;').replace('#include <color_fragment>', `vec4 tc=texture2D(tC,vU);tc.rgb/=max(tc.a,.02);vec2 dx=fwidth(vU*vec2(${(R * NA).toFixed(1)},${(R * 5).toFixed(1)}));tc.a*=1.+min(max(dx.x,dx.y)*.10,1.1);float ac=clamp((tc.a-.5)/max(fwidth(tc.a),.0001)+.5,0.,1.);if(ac<.05)discard;diffuseColor.a=ac;diffuseColor.rgb=tc.rgb*tc.rgb*vT*mix(vec3(1.),vec3(1.08,.98,.85),vQ.x*.6);`).replace('#include <alphatest_fragment>', '')
      .replace('#include <normal_fragment_begin>', `vec4 n4=texture2D(tNo,vU);vec3 nt=n4.xyz/max(n4.a,.02)*2.-1.;vec3 nw=normalize(vX*nt.x+vec3(0.,1.,0.)*nt.y+vZ*nt.z);vec3 normal=normalize((viewMatrix*vec4(nw,0.)).xyz);vec3 nonPerturbedNormal=normal;`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
 float bk=pow(max(dot(-normalize(vViewPosition),normalize((viewMatrix*vec4(sun,0.)).xyz)),0.),2.);reflectedLight.directDiffuse+=diffuseColor.rgb*(.10+bk*.8)*vec3(1.1,1.2,.5)*sc*wx.z;reflectedLight.directDiffuse*=vCl;`);
  }; const M = new THREE.Mesh(g, m); M.frustumCulled = false; scene.add(M);
  // swap impostors for full meshes around the player
  const ik = g.attributes.ik; ik.setUsage(THREE.DynamicDrawUsage); let hid = [], lx = 1e9, lz = 1e9; const mm = new THREE.Matrix4(), qq = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), RN = mobile ? 34 : 58, cells = new Map(); trees.forEach((t, i) => { const k = (t[0] >> 5) + ',' + (t[1] >> 5); cells.has(k) ? cells.get(k).push(i) : cells.set(k, [i]); });
  const around = (x, z, R) => { const o = [], a = x - R >> 5, b = x + R >> 5, c = z - R >> 5, d = z + R >> 5; for (let i = a; i <= b; i++) for (let j = c; j <= d; j++) for (const k of cells.get(i + ',' + j) || []) o.push(k); return o; };
  const near = (x, z, force) => { if (!force && Math.hypot(x - lx, z - lz) < 5) return; lx = x; lz = z; for (const i of hid) ik.setY(i, trees[i][3]); hid = []; const c = around(x, z, RN).map(i => [Math.hypot(trees[i][0] - x, trees[i][1] - z), i]).filter(a => a[0] < RN).sort((a, b) => a[0] - b[0]), cnt = [0, 0, 0, 0, 0]; for (const [, i] of c) { const t = trees[i], k = t[2]; if (cnt[k] >= CAP) continue; mm.compose(new THREE.Vector3(t[0], height(t[0], t[1]) - .1, t[1]), qq.setFromAxisAngle(up, t[4]), new THREE.Vector3(t[3], t[3], t[3])); for (const I of pools[k]) I.setMatrixAt(cnt[k], mm); cnt[k]++; ik.setY(i, 0); hid.push(i); } pools.forEach((p, k) => p.forEach(I => { I.count = cnt[k]; I.visible = cnt[k] > 0; I.instanceMatrix.needsUpdate = true; })); ik.needsUpdate = true; };
  return { near, around };
}
function leafFrag(s) { s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vAO;uniform vec3 sun,sc;uniform vec4 wx;').replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;').replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb*=mix(.35,1.,vAO);{vec2 q=fwidth(vMapUv*512.);diffuseColor.a*=1.+.40*max(0.,log2(max(max(q.x,q.y),1e-4)));}').replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
 float bk=pow(max(dot(-normalize(vViewPosition),normalize((viewMatrix*vec4(sun,0.)).xyz)),0.),2.);reflectedLight.directDiffuse*=vAO;reflectedLight.directDiffuse+=diffuseColor.rgb*(.12+bk*1.1)*vec3(1.1,1.25,.45)*sc*wx.z*vAO;reflectedLight.indirectDiffuse*=vAO;`); }
// ---------------------------------------------------------------- props
const box = (w, h, d, m, x, y, z, p) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; p.add(b); return b; };
const cv = (w, h, f, srgb = true) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
import { makePropsC } from './props.js';
export const makeProps = scene => makePropsC(scene, { box, cv, makeSlott });
function makeSlott(scene, S) {
  const g = new THREE.Group(); g.position.set(52.8, height(52.8, 551.8) - .1, 551.8); g.rotation.y = .81; const W = 38, D = 16, H = 11.5;
  const wall = cv(2048, 640, (c, w, h) => { c.fillStyle = '#ece7da'; c.fillRect(0, 0, w, h); const r = rng(8); for (let i = 0; i < 260; i++) { c.fillStyle = `rgba(120,110,90,${r() * .035})`; c.beginPath(); c.ellipse(r() * w, r() * h, 30 + r() * 90, 20 + r() * 60, 0, 0, 7); c.fill(); } c.fillStyle = '#d8d2c2'; c.fillRect(0, h - 40, w, 40); c.fillRect(0, 0, w, 14); for (let f = 0; f < 3; f++) for (let i = 0; i < 11; i++) { const x = 80 + i * 180, y = [48, 230, 425][f], ww = 74, hh = [120, 138, 128][f]; if (f == 2 && i == 5) { c.fillStyle = '#3a2a1c'; c.fillRect(x - 14, y - 8, ww + 28, 200); continue; } c.fillStyle = '#c9c2b0'; c.fillRect(x - 9, y - 9, ww + 18, hh + 18); c.fillStyle = '#f7f5ee'; c.fillRect(x, y, ww, hh); for (let a = 0; a < 2; a++) for (let b = 0; b < 3; b++) { const q = c.createLinearGradient(0, y, 0, y + hh); q.addColorStop(0, '#55708a'); q.addColorStop(1, '#1f2a33'); c.fillStyle = q; c.fillRect(x + 5 + a * 34, y + 5 + b * (hh - 6) / 3, 30, (hh - 6) / 3 - 5); } } });
  const wm = new THREE.MeshStandardMaterial({ map: wall, roughness: .9 }), side = wall.clone(); side.repeat.x = .43; side.offset.x = .02; side.needsUpdate = true; const sm = new THREE.MeshStandardMaterial({ map: side, roughness: .9 }), b = new THREE.Mesh(new THREE.BoxGeometry(W, H, D), [sm, sm, wm, wm, wm, wm]); b.position.y = H / 2; g.add(b);
  const rf = S(0x24262a, .55, .25), hip = (w, d, h, tw, td, y) => { const a = w / 2, e = d / 2, i = tw / 2, j = td / 2, P = [-a, 0, -e, a, 0, -e, a, 0, e, -a, 0, e, -i, h, -j, i, h, -j, i, h, j, -i, h, j], q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); q.setIndex([0, 4, 5, 0, 5, 1, 1, 5, 6, 1, 6, 2, 2, 6, 7, 2, 7, 3, 3, 7, 4, 3, 4, 0, 4, 7, 6, 4, 6, 5]); const n = q.toNonIndexed(); n.computeVertexNormals(); const m = new THREE.Mesh(n, rf); m.position.y = y; g.add(m); }; hip(W + 1.4, D + 1.4, 3.6, W - 7, D - 7, H); box(W - 7.6, 1.3, D - 7.6, wm.clone(), 0, H + 4.2, 0, g).material.map = null; hip(W - 6, D - 6, 2.6, W - 17, 1.2, H + 4.8); for (const x of [-7, 7]) box(1.5, 3, 1.1, S(0xe4dfd2), x, H + 7.4, 0, g); scene.add(g);
  // small buildings by the drive
  const bt_ = cv(512, 256, (c, w, h) => { const r = rng(4); for (let x = 0; x < w; x += 16) { const q = .82 + r() * .3; c.fillStyle = `rgb(${122 * q},${40 * q},${28 * q})`; c.fillRect(x, 0, 16, h); c.fillStyle = 'rgba(30,8,4,.55)'; c.fillRect(x, 0, 2, h); } for (let i = 0; i < 500; i++) { c.fillStyle = `rgba(40,12,8,${r() * .16})`; c.fillRect(r() * w, r() * h, 1.5, 10 + r() * 50); } }), red = new THREE.MeshStandardMaterial({ map: bt_, roughness: .95 }), wh = S(0xf0ece2, .8), dk = S(0x24262a, .8); for (const [x, z, w, d, a] of [[46.1, 459.2, 17, 7.5, .56], [31.3, 467.4, 9, 7, .54], [209.2, 579.7, 52, 11, -.59], [247.7, 583.7, 34, 10, -2.0], [182.2, 533.7, 40, 7, -2.22]]) { const h = new THREE.Group(); h.position.set(x, height(x, z) - .1, z); h.rotation.y = a; const T = Math.min(3, d * .45); box(w, T, d, red, 0, T / 2, 0, h); const sh = new THREE.Shape([new THREE.Vector2(-d / 2 - .4, 0), new THREE.Vector2(d / 2 + .4, 0), new THREE.Vector2(0, d * .36)]), rg = new THREE.ExtrudeGeometry(sh, { depth: w + .6, bevelEnabled: false }); rg.translate(0, 0, -w / 2 - .3); const rm = new THREE.Mesh(rg, dk); rm.rotation.y = Math.PI / 2; rm.position.y = T; h.add(rm); for (const s of [-1, 1]) for (const e of [-1, 1]) box(.16, T, .16, wh, s * w / 2, T / 2, e * d / 2, h); for (let i = 0; i < Math.max(1, w / 3 | 0); i++) for (const e of [-1, 1]) { const xx = -w / 2 + (i + .5) * w / Math.max(1, w / 3 | 0); box(1.05, 1.15, .06, wh, xx, T * .55, e * d / 2, h); box(.88, .98, .08, S(0x26343f, .2), xx, T * .55, e * d / 2, h); } scene.add(h); }
}
