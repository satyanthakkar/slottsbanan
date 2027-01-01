from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True);g=c.new_page();er=[]
    g.on('pageerror',lambda e:er.append(str(e)));g.on('console',lambda m:er.append(m.text[:300]) if m.type=='error' else None);g.set_default_timeout(60000)
    g.goto('file:///home/claude/golf/out/haninge-slottsbanan.html?lq');g.wait_for_function('window.G_&&G_.ready');w=lambda t=1000:g.wait_for_timeout(t)
    print('ljud',g.evaluate("""async()=>{const A=G_.lab,o=[];for(const[n,a]of[['thunder',[300,.4]],['thunder',[1500,0]],['lid',[1]],['cap',[]],['gulp',[]],['munch',[1]],['honk',[.5]],['far',[.5]]]){const c=new OfflineAudioContext(2,44100*7,44100);A.graph(c);try{A.S[n](...a);const b=await c.startRendering(),d=b.getChannelData(0);let m=0,e=0;for(let i=0;i<d.length;i++){const v=Math.abs(d[i]);if(v>m)m=v;if(v>.004)e=i}o.push(n+' topp '+m.toFixed(2)+' längd '+(e/44100).toFixed(1))}catch(x){o.push(n+' FEL '+x)}}return o.join(' | ')}"""))
    g.reload();g.wait_for_function('window.G_&&G_.ready')
    g.tap('#sg');w(500);g.tap('[data-k=cart][data-v="1"]');g.tap('[data-k=wx][data-v=aska]');w(1500);print('not',g.inner_text('#wnote'));g.screenshot(path='buildc/n0.png');g.evaluate("document.querySelector('#sx').scrollIntoView()");g.tap('#sx')
    g.tap('#play');w(1500);g.evaluate("(()=>{const g=G_,G=g.G;g.launchT(.8,0);let i=0;while(G.st=='fly'&&i++<4000)g.step(.05)})()");w(500);print(g.evaluate("G_.G.st"));g.tap('#next');w(4500)
    print('knapp',g.evaluate("!document.querySelector('#barb').hidden"));g.tap('#barb');w(1200)
    print('öppen',g.evaluate("G_.bar.on"));out=[]
    for k in ['beer','soda','water','coffee','choc','shrimp','egg','bun']:
        g.tap(f'[data-b={k}]');w(150);out.append(k+':'+str(g.evaluate("G_.bar.cur&&G_.bar.cur.id")));g.evaluate("(()=>{for(let i=0;i<220&&G_.bar.cur;i++)G_.step(.05)})()")
        if k in('shrimp','egg','bun'):
            g.evaluate(f"document.querySelector('[data-b={k}]').click();for(let i=0;i<37;i++)G_.step(.05)");g.screenshot(path=f"buildc/n{['shrimp','egg','bun'].index(k)+1}.png");g.evaluate("(()=>{for(let i=0;i<220&&G_.bar.cur;i++)G_.step(.05)})()")
    print(out,g.inner_text('#mbt'));g.tap('#mbx');w(900);print('stängd',g.evaluate("[G_.bar.on,G_.G.st,document.querySelector('#mb').hidden]"))
    w(1500);g.tap('#barb');w(900);g.locator('#side .home').tap();w();print('hem',g.evaluate("[G_.G.st,G_.bar.on,document.querySelector('#mb').hidden,!document.querySelector('#start').hidden]"))
    g.evaluate("G_.choose('lang','en')");g.tap('#play');w(1500);print(g.evaluate("[...document.querySelectorAll('#mb button,#barb')].map(b=>b.textContent).join(',')"))
    print('ERR',er);b.close()
