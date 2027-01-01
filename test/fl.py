from playwright.sync_api import sync_playwright
import numpy as np,base64,json
J="""async(h)=>{const A=G_.lab,g=G_,G=g.G,ev=[];let T=0;const sv={};for(const k in A.S){sv[k]=A.S[k];A.S[k]=(...a)=>ev.push([T,k,a]);}
const c0=new OfflineAudioContext(2,44100,44100);A.graph(c0);g.startPlay();A.graph(c0);g.startHole(h);ev.length=0;g.launchT((G.ok[0]+G.ok[1])/2,0);const spd=[];while(G.st=='fly'&&T<20){T+=.02;g.step(.02);const f=g.flying();if(f)spd.push(f.state)}
for(const k in sv)A.S[k]=sv[k];const c=new OfflineAudioContext(2,44100*16,44100);A.graph(c);const by={};for(const e of ev){const t=Math.round(Math.max(.02,e[0])*44100/128)*128/44100;(by[t]=by[t]||[]).push(e);}for(const t in by)if(+t<15.5)c.suspend(+t).then(()=>{for(const e of by[t])A.S[e[1]](...e[2]);c.resume();});
const b=await c.startRendering(),d=b.getChannelData(0);let s='';const u=new Uint8Array(d.buffer.slice(0));for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return {t:T,ev:ev.map(e=>[+e[0].toFixed(2),e[1],e[1]=='bounce'?+e[2][1].toFixed(1):0]),a:btoa(s)}}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for h in (1,8):
        pg=b.new_page(viewport={'width':320,'height':300});er=[];pg.on('pageerror',lambda e:er.append(str(e)));pg.set_default_timeout(200000);pg.goto('file:///home/claude/golf/out/haninge-slottsbanan.html?still&lq');pg.wait_for_function('window.G_&&G_.ready');o=pg.evaluate(J,h)
        x=np.frombuffer(base64.b64decode(o['a']),np.float32);print('hål',h,'längd',round(o['t'],1),o['ev'],er)
        print(' '.join(f"{i*.25:.2f}:{20*np.log10(np.sqrt((x[int(i*11025):int((i+1)*11025)]**2).mean())+1e-6):.0f}" for i in range(int(o['t']*4)+1)));pg.close()
    b.close()
