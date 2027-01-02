# the game running by itself (no test clock), started with real taps
import tryck
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    c=b.new_context(viewport={'width':300,'height':520},has_touch=True,is_mobile=True,user_agent=tryck.IP);pg=c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.on('console',lambda m:er.append(m.text[:200]) if m.type in('error','warning') and 'GPU stall' not in m.text else None);pg.set_default_timeout(200000)
    pg.goto('file:///home/claude/golf/out/haninge-slottsbanan.html?lq');pg.wait_for_function('window.G_&&G_.ready')
    def tap(q):
        r=pg.evaluate(f"()=>{{const e=document.querySelector('{q}');e.scrollIntoView({{block:'nearest'}});const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}}");pg.touchscreen.tap(*r);pg.wait_for_timeout(1500);print(q,pg.evaluate("[G_.G.st,G_.G.roam||0,document.querySelector('#hp').textContent,G_.jobs.length,G_.R.info.render.frame]"))
    for q in('#ro','#dcam','.home','#dr','#dk','.home','#sr','.home','#play','#go','.home','#sg','#sx','#sc','#cx','#ro'): tap(q)
    print('FEL',list(dict.fromkeys(er))[:5]);b.close()
