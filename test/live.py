import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True,is_mobile=True,user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605 Mobile');pg=c.new_page();er=[];net=[]
    pg.on('pageerror',lambda e:er.append(str(e)));pg.on('console',lambda m:er.append(m.text[:300]) if m.type=='error' else None);pg.on('request',lambda r:net.append(r.url[:80]) if not r.url.startswith(('file','data','blob')) else None)
    pg.set_default_timeout(60000);pg.goto('file:///home/claude/golf/out/haninge-slottsbanan.html?lq');pg.wait_for_function('window.G_&&G_.ready')
    st=lambda:pg.evaluate('G_.G.st');ev=pg.evaluate
    print(st(),ev('document.documentElement.scrollWidth'))
    pg.tap('#sc');time.sleep(.5);pg.screenshot(path='buildc/l0.png');pg.tap('#cb tr[data-h="2"]');time.sleep(1.5);print('hål',ev('G_.G.hole'),st())
    pg.touchscreen.tap(195,400);
    pg.tap('#club');time.sleep(.6);pg.screenshot(path='buildc/l1.png');pg.tap('#clubs button:nth-child(8)');time.sleep(.6);print('klubba',ev('G_.G.club'),st())
    # swing: wait until power sits in green, then sweet spot
    def swing():
        pg.tap('#go');pg.wait_for_function('G_.G.st=="back"&&G_.G.p>=(G_.G.ok[0]+G_.G.ok[1])/2-.03',polling=5);pg.touchscreen.tap(195,300);t=ev('G_.CLUBS[G_.G.club].kind=="putter"?.62:.78');pg.wait_for_function(f'G_.G.st!="down"||G_.G.t>{t}-.06',polling=5);pg.touchscreen.tap(195,300)
        pg.wait_for_function('["res","done"].includes(G_.G.st)');print('p',ev('+G_.G.pt.toFixed(2)'),'ok',ev('G_.G.ok.map(x=>+x.toFixed(2))'),'err',ev('G_.G.err'),ev('G_.flying().lie'),ev('+G_.flying().toPin.toFixed(1)'),st())
    n=0
    while st()!='done' and n<9:
        swing();n+=1
        if st()=='done': break
        time.sleep(.5);pg.tap('#next');time.sleep(.7);print(' ->',st())
        if st()=='drive':
            bb=pg.locator('#joy').bounding_box();x,y=bb['x']+74,bb['y']+74;pg.mouse.move(x,y);pg.mouse.down();
            for i in range(60):
                a=ev('(()=>{const c=G_.cart,p=G_.G.pos;let a=Math.atan2(p[0]-c.x,-(p[1]-c.z))-c.yaw;a=Math.atan2(Math.sin(a),Math.cos(a));return [a,G_.G.dn?1:0,Math.hypot(p[0]-c.x,p[1]-c.z)]})()')
                if a[1]: break
                pg.mouse.move(x+max(-45,min(45,a[0]*70)),y-40);time.sleep(.35)
            if i==0 or n==1: pg.screenshot(path='buildc/l2.png')
            pg.mouse.up();print('  körde fram',a);
            if a[1]: pg.tap('#walk')
            else: pg.tap('#jump')
            time.sleep(.6);print('  ',st())
    time.sleep(2);pg.screenshot(path='buildc/l3.png');pg.tap('#dn');time.sleep(1);print('nästa',ev('G_.G.hole'),st(),ev('G_.G.dst'));pg.screenshot(path='buildc/l4.png')
    print('ERR',er[:5],'NET',net[:3]);b.close()
