from shotc import run
B="const g=G_,G=g.G;let sd=7;const rn=()=>(sd=sd*16807%2147483647)/2147483647;const hit=(p,e)=>{g.launchT(p,e);let i=0;while(G.st=='fly'&&i++<4000)g.step(.05);};const fin=()=>{g.post.fade.value=1;g.snap();g.finishCam();g.post.render()};const T=q=>document.querySelector(q).textContent;"
ALL=B+"""g.startRange();const o=[];for(let c=0;c<g.CLUBS.length;c++){if(g.CLUBS[c].kind=='putter')continue;G.club=c;const a=G.aim=3.1+c*.01;const r=[];for(let k=0;k<4;k++){hit(.975+(rn()-.5)*.04,(rn()-.5)*1.5);if(G.st!='res')return 'STUCK '+c+G.st;r.push(T('#rd')+'/'+T('#rl'));g.go();if(G.st!='aim'||G.club!=c||Math.abs(G.aim-a)>1e-6)r.push('TAPPAD '+G.st+G.club+G.aim);}o.push(g.CLUBS[c].id+': '+r.join(', ')+' ('+T('#hp')+')');}
return o.join('\\n')+'\\nsc '+JSON.stringify(G.sc)+' '+T('#rt')"""
def go(js): return B+js+";fin()"
run([("_all",ALL),("w1",go("G.club=6;G.aim=3.147;g.step(.01)")),
("_t",B+"const o=[];for(let i=0;i<6;i++){g.setTarget();const p=(G.ok[0]+G.ok[1])/2;const k=g.CLUBS[G.club].id;hit(p,0);o.push(T('#tgt')+' '+k+' '+p.toFixed(2)+' -> '+T('#rl')+' '+T('#rd')+' '+T('#rt'));g.go();}return o.join('\\n')"),
("w2",go("g.setTarget();g.setTarget();g.step(.01)")),
("w3",go("G.set.wx='kvall';g.applyWx();G.view=0;g.goBay(38);g.step(.01)")),
("_ex",B+"g.startHole(5);const r=[G.range,document.body.dataset.range||'-',T('#hn'),G.st,G.pos.map(Math.round),g.CLUBS[G.club].id];hit(.9,0);return JSON.stringify(r)+G.st+T('#rl')+T('#rt')+T('#next')"),
("w4",go("G.set.wx='regn';g.applyWx();g.startRange();g.step(.01)"))],900,500,False)
