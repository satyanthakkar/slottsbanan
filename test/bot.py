from shotc import run
B="""const g=G_,G=g.G,out=[];g.startPlay();let seed=7;const rn=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
for(let h=1;h<=18;h++){G.sc[h-1]=0;g.startHole(h);const log=[];let t0=performance.now();for(let k=0;k<16&&G.st!='done';k++){const d0=Math.hypot(G.pos[0]-g.HX[h-1].pin[0],G.pos[1]-g.HX[h-1].pin[1]);const c=g.CLUBS[G.club].id,l=G.lie;const p=(G.ok[0]+G.ok[1])/2+(rn()-.5)*.05,e=rn()<.45?0:(rn()-.5)*1.4;g.launchT(p,e);let i=0;while(G.st=='fly'&&i++<4000)g.step(.05);const f=g.flying();log.push(c+'/'+l[0]+l[1]+' '+d0.toFixed(d0<20?1:0)+'>'+f.lie.slice(0,5));if(G.st=='res'){g.go();if(G.st=='drive')g.jump();}}
out.push(h+' par'+g.HX[h-1].par+' = '+G.n+' '+G.st+' | '+log.join(', ')+' '+Math.round(performance.now()-t0)+'ms');}return out.join('\\n');"""
run([('_b',B)],w=640,h=360,lq=True)
