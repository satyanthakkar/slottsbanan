import tryck
from playwright.sync_api import sync_playwright
J="""()=>{const o=[],g=G_;const sim=(n,phoneGpu,cost,hz,cap)=>{const ap=[];const st={};const q=g.makeQuality({gpu:phoneGpu,store:{get:(k,d)=>st[k]??d,set:(k,v)=>{st[k]=v}},apply:x=>ap.push(x.lvl+':'+x.pr.toFixed(2))});q.choose('auto');const fr=1000/hz;let j=0;const px=innerWidth*innerHeight/1e6;let ms=0;for(let i=0;i<9000;i++){const c=cost(q.lvl,q.pr*q.pr*px);ms=Math.max(fr,Math.ceil(c/fr-.02)*fr);if(cap)ms=Math.max(ms,33.3);if(i%97==0)ms+=60;q.frame(ms+(i*7%5)*.1,i%400<250);}const a=ap.length;q.choose('auto');o.push(n+': '+ap.slice(0,14).join(' ')+' | slut nivå '+q.lvl+' pr '+q.pr.toFixed(2)+' ms '+ms.toFixed(0)+' byten '+a)};
const C=(a,b)=>(l,p)=>a*[.45,.7,1,1.15][l]+b*p;
sim('snabb mobil 60','Apple GPU',C(6,4),60);sim('mobil 120 Hz','Apple GPU',C(4,3),120);sim('iPhone 13 pressad','Apple GPU',C(11,9),60);sim('strömsparläge','Apple GPU',C(6,4),60,1);sim('gammal mobil','Adreno (TM) 506',C(40,30),60);
o.push(['Apple GPU|1','Adreno (TM) 740|1','Adreno (TM) 610|1','Mali-G57|1','ANGLE (Intel, Intel(R) UHD Graphics 620)|0','ANGLE (NVIDIA GeForce RTX 3060)|0','ANGLE (Apple, ANGLE Metal Renderer: Apple M1)|0','Google SwiftShader|0','Apple GPU|0','AMD Radeon RX 6600|0'].map(s=>{const[a,b]=s.split('|');return a+' '+(+b?'mobil':'dator')+' -> '+g.guess(a,!!+b)}).join('\\n'));return o.join('\\n')}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for ua,vw,vh,dpr in((tryck.IP,390,664,3),(None,1440,860,1),(None,1920,1080,2)):
        c=b.new_context(viewport={'width':vw,'height':vh},device_scale_factor=dpr,has_touch=bool(ua),**({'user_agent':ua,'is_mobile':True} if ua else {}));pg=c.new_page();pg.goto('file:///home/claude/golf/out/haninge-slottsbanan.html?still');pg.set_default_timeout(200000);pg.wait_for_function('window.G_&&G_.ready');print('##',vw,vh,dpr,pg.evaluate("[G_.gq.lvl,G_.gq.pr,document.querySelector('#gnote').textContent,Math.round(G_.G.warm)+' ms värm']"));print(pg.evaluate(J));
        if ua: 
            for l in('lag','hog','max'): pg.evaluate(f"()=>{{G_.choose('gfx','{l}');G_.G.tip=1;G_.setCourse(1);G_.startPlay();for(let i=0;i<9;i++)G_.step(.05);G_.snap();G_.post.fade.value=1;G_.finishCam();G_.post.render()}}");pg.wait_for_timeout(500);pg.screenshot(path=f'buildc/g_{l}.png')
        c.close()
    b.close()
