# looks for flicker: the same place getting brighter and darker again from one frame to the next
import tryck,sys
from playwright.sync_api import sync_playwright
H=tryck.H+"""
const cv=document.createElement('canvas');cv.width=52;cv.height=88;const cx=cv.getContext('2d',{willReadFrequently:true});let T=5000;
window.blink=(n,f,ms=16.7)=>{const g=G_,F=[],I=[],mid=[];for(let i=0;i<n;i++){f&&f(i);T+=ms;g.tick(T);cx.drawImage(g.R.domElement,0,0,52,88);const d=cx.getImageData(0,0,52,88).data,a=new Float32Array(52*88);let m=0;for(let k=0;k<a.length;k++){a[k]=(d[k*4]*.3+d[k*4+1]*.59+d[k*4+2]*.11)/255;m+=a[k]}mid.push(m/a.length);F.push(a)}
let W=[];for(let t=1;t<n-1;t++){let s=0,mx=0,at=0;for(let k=0;k<F[t].length;k++){const u=F[t][k]-F[t-1][k],v=F[t+1][k]-F[t][k];if(u*v<0){const q=Math.min(Math.abs(u),Math.abs(v));s+=q;if(q>mx){mx=q;at=k}}}W.push([t,s/F[t].length,mx,at%52,at/52|0])}const a=[...W].sort((x,y)=>y[1]-x[1])[0],b=[...W].sort((x,y)=>y[2]-x[2])[0];const med=k=>[...W].map(w=>w[k]).sort((x,y)=>x-y)[W.length>>1];return `hela ${(a[1]*100).toFixed(2)}% (ruta ${a[0]}, median ${(med(1)*100).toFixed(2)})  lokalt ${(b[2]*100).toFixed(0)}% (ruta ${b[0]} vid ${b[3]},${b[4]}, median ${(med(2)*100).toFixed(0)})  mörkast ${(Math.min(...mid)*100).toFixed(0)} ljusast ${(Math.max(...mid)*100).toFixed(0)}`};
window.P=n=>{for(let i=0;i<n;i++)G_.step(.033)};"""
S=[('start',"clean();P(40)","null"),('sikta',"clean();G_.startPlay();P(20);G_.snap()","null"),('svaj+slag',"clean();G_.startPlay();P(20);G_.snap();G_.tap()","i=>{if(i==14)G_.tap();if(i==30)G_.tap()}"),('skärpebyte',"clean();G_.startPlay();P(20);G_.snap()","i=>{if(i==8){G_.gq.pr*=.9;G_.gq.touch()}}"),
('bollflykt',"clean();G_.startPlay();P(9);G_.launchT(.9,.1);P(30)","null"),('kameraflyg',"clean();G_.startPlay();slag();G_.go();P(6)","null"),('kör vid dammen',"clean();G_.roam();P(5);G_.cart.set(-30,420,.3);G_.snap();G_.joy.y=1","null"),('kör slottet',"clean();G_.roam();P(5);G_.joy.y=1;G_.joy.x=.25","null"),('drönare',"clean();G_.fly();P(9);G_.stick.r=[0,1]","null"),('drönare högt',"clean();G_.fly();P(5);G_.drone.place(620,150,50,.4);G_.stick.r=[0,1];P(5)","null"),
('puttgreen',"clean();G_.setCourse(3);G_.startPlay();P(20);G_.snap()","null"),('range',"clean();G_.startRange();P(20);G_.snap()","null"),('dammhål',"clean();G_.setCourse(0);G_.startPlay();G_.startHole(12);P(20);G_.snap()","null")]
N=[('natt slottet',"clean();G_.fly();P(9);G_.stick.r=[0,.6]","null"),('natt tee',"clean();G_.startPlay();P(20);G_.snap()","null"),('natt bil',"clean();G_.roam();P(5);G_.joy.y=1","null")]
def run(names=None,n=36):
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        c=b.new_context(viewport={'width':260,'height':440},device_scale_factor=2,has_touch=True,is_mobile=True,user_agent=tryck.IP);pg=c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.on('console',lambda m:er.append(m.text[:200]) if m.type in('error','warning') and 'GPU stall' not in m.text else None);pg.set_default_timeout(400000)
        pg.goto('file:///home/claude/golf/out/haninge-slottsbanan.html?still');pg.wait_for_function('window.G_&&G_.ready');pg.evaluate('()=>{'+H+"G_.choose('gfx','hog');G_.gq.pr=1;G_.gq.frame=()=>{};G_.gq.touch=()=>{const q=G_.gq,o=q.set;q.choose(o)};}")
        pg.evaluate("()=>{const q=G_.gq;const c0=q.choose;q.touch=()=>{c0('mellan')}}")
        for L,pre in((S,None),(N,"natt")):
            if pre: pg.evaluate("()=>{clean();G_.G.set.tod='natt';return G_.applyWx()}");pg.evaluate("()=>{window.clean=()=>{G_.joy.x=G_.joy.y=0;G_.stick.r=[0,0];G_.home()}}")
            for nm,js,f in L:
                if names and nm not in names: continue
                pg.evaluate("()=>{G_.joy.x=G_.joy.y=0;G_.stick.r=[0,0];"+js+"}");print(f'{nm:16}',pg.evaluate(f"()=>blink({n},{f})"),flush=True)
        print('FEL',list(dict.fromkeys(er))[:5]);b.close()
if __name__=='__main__': run(sys.argv[1:])
