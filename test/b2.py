import tryck,blink,sys,base64
from playwright.sync_api import sync_playwright
def sess(fn,w=260,h=440,gfx='hog'):
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True,user_agent=tryck.IP);pg=c.new_page();pg.set_default_timeout(400000)
        pg.goto('file:///home/claude/golf/out/haninge-slottsbanan.html?still');pg.wait_for_function('window.G_&&G_.ready');pg.evaluate('()=>{'+blink.H+"G_.choose('gfx','"+gfx+"');G_.gq.pr=1;G_.gq.frame=()=>{};let TT=9000;window.fr=()=>{TT+=16.7;G_.tick(TT);return G_.R.domElement.toDataURL('image/png')}}")
        fn(pg);b.close()
def f(pg):
    pg.evaluate("()=>{clean();G_.roam();P(5);G_.cart.set(-30,420,.3);G_.snap();G_.joy.y=1}")
    for i in range(6): open(f'buildc/b{i}.png','wb').write(base64.b64decode(pg.evaluate("fr()").split(',')[1]));print(pg.evaluate("[G_.cart.x,G_.cart.z,G_.cart.v,G_.sdf.wat(G_.cart.x,G_.cart.z),G_.cp.x,G_.cp.y,G_.cp.z].map(v=>v.toFixed(2)).join()"))
if __name__=='__main__': sess(f)
