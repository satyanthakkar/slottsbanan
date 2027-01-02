import sys
from shotc import run
B="""const g=G_,G=g.G,$=q=>document.querySelector(q);const o=[];const T=(n,f)=>{const a=performance.now();f();const d=performance.now()-a;const p=g._prog(),m=g.R.info.memory.textures,ge=g.R.info.memory.geometries;g.post.fade.value=1;g.finishCam();g.post.render();o.push(n.padEnd(26)+d.toFixed(0).padStart(6)+' ms  nya program '+(g._prog()-p)+' texturer '+(g.R.info.memory.textures-m)+' geom '+(g.R.info.memory.geometries-ge))};
const S=(n,k,f)=>{const t=[];for(let i=0;i<k;i++){f&&f(i);const a=performance.now();g.step(.033);t.push(performance.now()-a)}const s=[...t].sort((a,b)=>b-a);o.push('   steg '+n.padEnd(20)+' snitt '+(t.reduce((a,b)=>a+b)/k).toFixed(2)+' p99 '+s[k/100|0].toFixed(1)+' max '+s.slice(0,4).map(v=>v.toFixed(1)).join(' '))};"""
run([("_lag",B+"""G.tip=1;
T('Spela',()=>g.startPlay());S('sikta',200);T('slag',()=>g.launchT(.9,.1));S('flyg',300);T('nästa',()=>{if(G.st=='res')g.go()});S('kamera till boll',200);
T('klubba',()=>$('#club').click());T('vy',()=>$('#view').click());T('hem',()=>g.home());S('meny',200);
T('golfbil',()=>$('#ro').click());S('kör',400,i=>{g.joy.y=1;g.joy.x=Math.sin(i/40)*.5});g.joy.x=g.joy.y=0;for(let i=0;i<8;i++)T('åk till '+i,()=>g.roamGo(i));T('minibar',()=>{g.cart.v=0;g.openBar()});T('stäng bar',()=>g.closeBar());T('hem',()=>g.home());
T('drönare',()=>$('#dr').click());S('flyg',400,i=>{g.stick.r=[Math.sin(i/50)*.4,1];g.stick.l=[.3,.2]});g.stick.r=[0,0];g.stick.l=[0,0];for(let i=0;i<5;i++)T('kamera '+i,()=>g.dpick(i));for(let i=0;i<11;i++)T('flyg till '+i,()=>g.flyTo2(i));T('hem',()=>g.home());
T('range',()=>$('#sr').click());S('range',150);T('byt mål',()=>g.setTarget());T('byt plats',()=>$('#bayb').click());T('hem',()=>g.home());
for(const c of[0,2,3,1]){T('bana '+c,()=>g.pickCourse(c));T('spela',()=>g.startPlay());S('sikta',60);T('hem',()=>g.home())}
T('scorekort',()=>$('#sc').click());T('stäng',()=>$('#cx').click());T('inställn',()=>$('#sg').click());T('klar',()=>$('#sx').click());T('proffs',()=>g.choose('pro','1'));T('senior',()=>g.choose('pro','0'));
g.setCourse(0);for(let h=1;h<=18;h+=3)T('hål '+h,()=>g.startHole(h));return '\\n'+o.join('\\n')""")],390,800,False)
