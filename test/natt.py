from shotc import run
B="const g=G_,G=g.G;const fin=()=>{g.post.fade.value=1;g.finishCam();g.post.render()};const P=(u,v)=>[52.8+.6895*u+.7243*v,551.8-.7243*u+.6895*v];const at=(u,v,y,u2,v2,y2,f=50)=>{const[a,b]=P(u,v),[c,d]=P(u2,v2),k=g.cam();document.querySelectorAll('.hud,#start').forEach(e=>e.style.visibility='hidden');g.cp.set(a,g.height(a,b)+y,b);g.ct.set(c,g.height(c,d)+y2,d);k.fov=f;g.U.foc.value.set(c,d);g.site().step(g.cp);g.wood.near((a+c)/2,(b+d)/2,true);fin()};"
J=[("_n","const g=G_;g.G.set.tod='natt';return g.applyWx().then(()=>g.wea.k+' lampor '+g.lamps.n+' ljus '+g.lamps.lights)"),
("n1",B+"at(2,62,5,0,8,8,52)"),("n2",B+"at(-20,110,26,20,0,4,55)"),("n3",B+"document.querySelectorAll('.hud').forEach(e=>e.style.visibility='');G.tip=1;g.setCourse(1);g.startPlay();g.startHole(1);for(let i=0;i<20;i++)g.step(.05);g.snap();fin()"),
("n4",B+"g.home();g.startRange();for(let i=0;i<20;i++)g.step(.05);g.snap();fin()"),
("_m","const g=G_;g.G.set.tod='morgon';return g.applyWx().then(()=>g.wea.k)"),("n5",B+"at(2,62,5,0,8,8,52)"),
("_e","const g=G_;g.G.set.tod='kvall';return g.applyWx().then(()=>g.wea.k)"),("n6",B+"at(-20,110,26,20,0,4,55)")]
if __name__=='__main__': run(J,900,620,False)
