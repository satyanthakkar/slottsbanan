from shotc import run
S="const g=G_,G=g.G;const go=(n,f)=>{for(let i=0;i<n;i++)g.step(.05,f)};const fin=()=>{g.post.fade.value=1;g.finishCam();g.post.render()};document.querySelector('#start').style.visibility='';"
J=[("d0",S+"g.home();fin()"),
("d1",S+"document.querySelector('#dr').click();g.stick.r=[0,.5];go(20);g.stick.r=[0,0];fin();return G.st+' '+G.pl+' '+document.querySelector('#hs').textContent"),
("d2",S+"g.dpick(1);go(30);fin();return g.drone.h"),
("d3",S+"g.dpick(2);go(30);fin()"),
("d4",S+"g.dpick(0);g.flyTo2(0);go(4);g.dpick(3);go(60);fin()"),
("d5",S+"g.dpick(4);go(300);fin();return document.querySelector('#hs').textContent+G.pl"),
("_n","const g=G_;g.G.set.tod='natt';return g.applyWx().then(()=>g.wea.k)"),
("d6",S+"go(200);fin();return document.querySelector('#hs').textContent+G.pl"),
("d7",S+"g.dpick(1);go(30);document.querySelector('#dt2').click();fin()"),
("d8",S+"g.home();g.setCourse(1);g.startPlay();g.startHole(1);go(60);g.snap();fin()")]
if __name__=='__main__':run(J,390,800,False)
