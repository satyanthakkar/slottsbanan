from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True);g=c.new_page();er=[]
    g.on('pageerror',lambda e:er.append(str(e)));g.on('console',lambda m:er.append(m.text[:300]) if m.type=='error' else None);g.set_default_timeout(90000)
    g.goto('file:///home/claude/golf/out/haninge-slottsbanan.html?lq');g.wait_for_function('window.G_&&G_.ready')
    S=lambda n:g.screenshot(path=f'buildc/{n}.png')
    st=lambda:g.evaluate("[G_.G.st,G_.G.crs,G_.G.hole,G_.G.n,!!G_.G.range,G_.G.pos.map(Math.round).join(),document.querySelector('#play').textContent,!document.querySelector('#start').hidden]")
    w=lambda t=1200:g.wait_for_timeout(t)
    def hit():
        g.evaluate("(()=>{const g=G_,G=g.G;g.launchT((G.ok[0]+G.ok[1])/2,0)})()");g.evaluate("(()=>{let i=0;while(G_.G.st=='fly'&&i++<4000)G_.step(.05)})()");w(500)
    g.tap('#play');w(2500);S('n0');hit();print('efter slag',st());S('n1')
    g.locator('#side .home').tap();w();print('hem från resultat',st());S('n2');g.tap('#play');w(2000);print('fortsatt',st());S('n3')
    g.tap('#hole');w(600);S('n4');g.locator('#card .home').tap();w();print('hem från kort',st());g.tap('#sr');w(2500);S('n5');print('range',st());g.locator('#side .home').tap();w();print('hem från range',st())
    g.tap('#play');w(2000);g.tap('#gear');w(600);g.locator('#set .home').tap();w();print('hem från inst',st())
    g.evaluate("G_.G.set.cart=1");g.tap('#play');w(1500);hit();
    if g.evaluate("G_.G.st")=='res': g.tap('#next');w(1500)
    print('bil?',st());g.locator('#side .home').tap();w();print('hem från bil',st());g.evaluate("G_.G.set.cart=0")
    g.evaluate("G_.setCourse(0);G_.G.hole=12");g.tap('#play');w(2000);g.tap('#netb');g.wait_for_function("G_.hunt.H&&G_.hunt.H.s=='play'");w(600);g.tap('#dvx');w();print('hem från dyk',st(),g.evaluate("document.querySelector('#dive').hidden"))
    g.tap('#play');w(1500);g.evaluate("(()=>{const g=G_,G=g.G;g.launchT(.9,0)})()");w(700);print(st());g.locator('#side .home').tap();w();print('hem i luften',st())
    g.reload();g.wait_for_function('window.G_&&G_.ready');w(500);print('omladdad',st())
    print('ERR',er);b.close()
