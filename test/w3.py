from playwright.sync_api import sync_playwright
import json,time,cv2,numpy as np
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    c=b.new_context(viewport={'width':390,'height':700},has_touch=True,is_mobile=True);pg=c.new_page();er=[];mode={'v':'ok'}
    def h(r):
        if mode['v']=='fail': r.abort()
        else: r.fulfill(status=200,headers={'access-control-allow-origin':'*'},content_type='application/json',body=json.dumps({'current':{'temperature_2m':1.3,'weather_code':63,'cloud_cover':100,'wind_speed_10m':6.2,'wind_direction_10m':213,'is_day':1}}))
    pg.route('**/api.open-meteo.com/**',h);pg.on('pageerror',lambda e:er.append(str(e)));pg.set_default_timeout(90000)
    pg.goto('file:///home/claude/golf/out/haninge-slottsbanan.html?lq');pg.wait_for_function('window.G_&&G_.ready');ev=pg.evaluate;st=lambda:ev('G_.G.st')
    pg.wait_for_timeout(800);pg.screenshot(path='buildc/x0.png');pg.tap('#sg');pg.wait_for_timeout(400);pg.tap('[data-v=live]');pg.wait_for_timeout(2500);print('live:',pg.inner_text('#wnote'),'|',ev('G_.wea.k'),pg.inner_text('#ws'));pg.screenshot(path='buildc/x1.png')
    mode['v']='fail';pg.tap('[data-v=moln]');pg.wait_for_timeout(1500);pg.tap('[data-v=live]');pg.wait_for_timeout(2500);print('fel:',pg.inner_text('#wnote'),ev('G_.wea.k'))
    pg.tap('[data-v=kvall]');pg.wait_for_timeout(1500);pg.tap('#sx');pg.tap('#play');pg.wait_for_timeout(1000);print(st())
    F='(()=>{let i=0;while(G_.G.st=="fly"&&i++<1500)G_.step(.03);return G_.G.st})()'
    ev('G_.startHole(2)');ev('G_.launchT((G_.G.ok[0]+G_.G.ok[1])/2,0)');print(ev(F),pg.inner_text('#next'));pg.wait_for_timeout(300);pg.tap('#next');pg.wait_for_timeout(200);print('efter',st());ev('(()=>{let i=0;while(G_.G.st=="move"&&i++<400)G_.step(.03)})()');print(st())
    for k in range(8):
        if st()=='done':break
        ev('G_.launchT((G_.G.ok[0]+G_.G.ok[1])/2,0)');ev(F)
        if st()=='res': ev('G_.go()');ev('(()=>{let i=0;while(G_.G.st=="move"&&i++<400)G_.step(.03)})()')
    print(st(),pg.inner_text('#dn'));pg.wait_for_timeout(300);pg.tap('#dn');pg.wait_for_timeout(200);print(st(),ev('G_.G.hole'));ims=[]
    for k in range(3): ev('(()=>{for(let i=0;i<34;i++)if(G_.G.st=="move")G_.step(.03)})()');pg.screenshot(path=f'buildc/x{k+2}.png')
    pg.touchscreen.tap(190,300);pg.wait_for_timeout(300);print('tryck hoppar över:',st());pg.tap('#gear');pg.wait_for_timeout(300);pg.tap('[data-k=cart][data-v="1"]');pg.tap('#sx');ev('G_.launchT(.95,0)');ev(F);print(st(),pg.inner_text('#next'));ev('G_.go()');print(st());pg.reload();pg.wait_for_function('window.G_&&G_.ready');print('sparat',ev('JSON.stringify(G_.G.set)'),ev('G_.wea.k'),er);b.close()
I=[cv2.imread(f'buildc/x{k}.png') for k in range(5)];cv2.imwrite('buildc/a.jpg',np.hstack(I))
