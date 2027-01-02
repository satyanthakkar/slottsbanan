from shotc import run
from dr import S
F=[(f"f{i}",S+(f"g.home();g.fly();g.dpick(4);" if i==0 else "")+f"go({0 if i==0 else 250});fin();return [document.querySelector('#hs').textContent,G.pl,g.drone.why?.()].join()") for i in range(12)]
J=[("_z",S+"g.fly();let lo=9,hi=0,out=0,bad=0,bu=0;const d=g.drone;let R=7;const r=()=>(R=R*16807%2147483647)/2147483647;for(let k=0;k<11;k++){g.flyTo2(k);d.cam(k%2);for(let i=0;i<500;i++){if(i%50==0){g.stick.l=[r()*2-1,r()*2-1.1];g.stick.r=[r()*2-1,r()*1.4-.4]}g.step(.05);const h=d.p.y-g.height(d.p.x,d.p.z);lo=Math.min(lo,h);hi=Math.max(hi,h);if(!isFinite(h))bad++;if(d.bump)bu++;}}g.stick.l=[0,0];g.stick.r=[0,0];return [lo,hi,bad,bu].join()")]+F
run(J,640,400,True)
