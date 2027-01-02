# good manners: while you aim, hit and watch, nobody moves near the ball or the flag, and nobody stands or walks in the line
import tryck
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    c=b.new_context(viewport={'width':390,'height':664},has_touch=True,is_mobile=True,user_agent=tryck.IP);pg=c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.set_default_timeout(500000);pg.goto('file:///home/claude/golf/out/haninge-slottsbanan.html?still');pg.wait_for_function('window.G_&&G_.ready');pg.evaluate('()=>{'+tryck.H+'}')
    for crs,n in((1,9),(2,9),(0,18),(3,9)):
        print(crs,pg.evaluate('''([crs,n])=>{clean();const L=G_.life,G=G_.G;let sh=0,moved=0,inl=0,onG=0,hid=0,beh=0,worst=0,near=1e9,ex=[];G_.setCourse(crs);G_.startPlay();
        const seg=(x,z,a,b)=>{const dx=b[0]-a[0],dz=b[1]-a[1],q=dx*dx+dz*dz||1,t=Math.max(0,Math.min(1,((x-a[0])*dx+(z-a[1])*dz)/q));return Math.hypot(x-a[0]-dx*t,z-a[1]-dz*t)};
        for(let h=1;h<=n;h++){G_.startHole(h);for(let k=0;k<14&&G.st!='done';k++){let i=0;while(G.st!='aim'&&i++<300)G_.step(.05);if(G.st!='aim')break;G_.step(.05);sh++;const pin=G_.H().pin,ball=[...G.pos],putt=G_.sdf.gr(...ball)>0;const F=L.folk.filter(p=>!p.hide&&p.bay===undefined),P0=F.map(p=>[p.x,p.z]);const look=()=>{F.forEach((p,j)=>{if(p.hide)return;const d=Math.hypot(p.x-P0[j][0],p.z-P0[j][1]),r=Math.min(Math.hypot(p.x-ball[0],p.z-ball[1]),Math.hypot(p.x-pin[0],p.z-pin[1]));if(d>.3&&d<20&&r<42){moved++;worst=Math.max(worst,d)}if(L.inLane(p.x,p.z)&&!p.mate){inl++;if(ex.length<4)ex.push([h,k,p.mate,L.folk.indexOf(p),p.st,d.toFixed(1)])}if(putt){if(G_.sdf.gr(p.x,p.z)>0&&r<40)onG++;near=Math.min(near,seg(p.x,p.z,ball,pin))}})};for(let i=0;i<160;i++){G_.step(.05);if(i%20==0)look()}hid+=L.mates.filter(p=>p.hide).length;G_.launchT((G.ok[0]+G.ok[1])/2,(k%3-1)*.05);i=0;while(G.st=='fly'&&i++<3000){G_.step(.05);if(i%10==0)look()}if(G.st=='res')G_.go()}}
        return JSON.stringify({slag:sh,rörelserNära:moved,värst:worst,iLinjen:inl,påGreenen:onG,närmastPuttlinjen:near.toFixed(1),medspelareSaknas:hid,ex})}''',[crs,n]),flush=True)
    print(er);b.close()
