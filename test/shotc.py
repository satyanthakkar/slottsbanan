import sys,asyncio,json,base64,time
from playwright.sync_api import sync_playwright
def run(jobs,w=1280,h=720,lq=False,dpr=1):
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=b.new_page(viewport={'width':w,'height':h},device_scale_factor=dpr);errs=[]
        pg.on('console',lambda m:(errs.append(m.text[:1500]) if m.type in('error','warning') and 'GPU stall' not in m.text else None));pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.set_default_timeout(280000);pg.goto('file:///home/claude/golf/out/haninge-slottsbanan.html?still'+('&lq' if lq else ''));t=time.time()
        try: pg.wait_for_function('window.G_&&G_.ready',timeout=280000)
        except Exception as e: print('TIMEOUT',pg.inner_text('#ltxt'),errs[:4]);return
        print('ready',round(time.time()-t,1))
        for n,js in jobs:
            r=pg.evaluate('()=>{'+js+'}');
            if r is not None: print(n,r)
            if n[0]!='_': pg.screenshot(path=f'/home/claude/golf/buildc/{n}.png');print(n,round(time.time()-t,1))
        print('ERR',list(dict.fromkeys(errs))[:6]);b.close()

