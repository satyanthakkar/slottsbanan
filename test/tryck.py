# real finger taps on every button in every state, on several screens
import sys,json,time
from playwright.sync_api import sync_playwright
IP='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'
DEV={'iphone13':(390,664,IP,True),'iphoneSE':(375,548,IP,True),'liggande':(750,342,IP,True),'ipad':(820,1100,IP.replace('iPhone;','iPad;'),True),'dator':(1440,860,None,False)}
H="""window.Q=q=>document.querySelector(q);window.go=n=>{for(let i=0;i<n;i++)G_.step(.05)};window.clean=()=>{const g=G_,G=g.G;if(Q('#ph'))Q('#ph').hidden=true;Q('#card').hidden=true;Q('#set').hidden=true;G.tip=1;G.set.cart=0;G.set.pro=0;G.set.wx='moln';G.set.tod='dag';g.choose('lang','sv');g.home();g.setCourse(1);G.hole=1;localStorage.removeItem('hgk18.res');G.sc.fill(0);if(G.st!='menu')throw 'ej meny '+G.st;};
window.slag=()=>{const g=G_;g.launchT(.8,.1);let i=0;while(g.G.st=='fly'&&i++<4000)g.step(.05)};
window.sig=()=>{const s=[G_.G.st,JSON.stringify(G_.G.set),G_.G.view,G_.G.club,G_.G.tg,G_.G.bay,G_.orbit.on,G_.G.mu,JSON.stringify(G_.G.sh),G_.G.hole,G_.G.crs,G_.G.pl,G_.drone.mode,G_.drone.p.x.toFixed(1),G_.cart.x.toFixed(1)];document.querySelectorAll('[id]').forEach(e=>{if(e.hidden)s.push(e.id)});document.querySelectorAll('button').forEach(b=>s.push(b.textContent+(b.getAttribute('aria-pressed')||'')+(b.getAttribute('aria-expanded')||'')));s.push(Q('#mbt').textContent,Q('#toast').textContent,[...document.querySelectorAll('#side .ic')].map(b=>b.outerHTML).join(),document.body.className);return s.join('|')};
window.list=()=>{const o=[];document.querySelectorAll('button,a.btn,#cb tr.h').forEach((b,i)=>{b.dataset.i=i;if(b.tagName=='TR'&&!b.matches(':first-child'))return;const r=b.getBoundingClientRect(),c=getComputedStyle(b);if(!b.checkVisibility({visibilityProperty:true})||r.width<2)return;let p=b,op=1;while(p&&p.nodeType==1){op*=+getComputedStyle(p).opacity;if(getComputedStyle(p).pointerEvents=='none'&&p!==b&&0)op=0;p=p.parentNode}o.push({i,n:(b.getAttribute('aria-label')||b.textContent||b.id).trim().slice(0,26),id:b.id})});return o};
window.at=i=>{document.querySelectorAll('button,a.btn,#cb tr.h').forEach((b,k)=>b.dataset.i=k);const b=document.querySelector('[data-i="'+i+'"]');b.scrollIntoView({block:'nearest'});const r=b.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,e=document.elementFromPoint(x,y);return {x,y,w:r.width,h:r.height,ok:!!e&&(b.contains(e)||e===b),by:e?(e.id||e.className||e.tagName)+'<'+(e.parentNode.id||''):'utanför',out:r.left<0||r.right>innerWidth+.5||r.top<0||r.bottom>innerHeight+.5,clip:b.scrollWidth>b.clientWidth+2}};"""
ST=[('start',"clean()"),('scorekort',"clean();Q('#sc').click()"),('inställningar',"clean();Q('#sg').click()"),('proffsinst',"clean();G_.choose('pro','1');Q('#sg').click()"),('sikta',"clean();G_.startPlay();go(3)"),('sikta proffs',"clean();G_.choose('pro','1');G_.startPlay();go(3)"),('forma slag',"clean();G_.choose('pro','1');G_.startPlay();go(3);Q('#shb').click()"),
('kameror',"clean();G_.startPlay();go(3);Q('#view').click()"),('klubbor',"clean();G_.startPlay();go(3);Q('#club').click()"),('resultat',"clean();G_.startPlay();slag()"),('puttgreen',"clean();G_.setCourse(3);G_.startPlay();go(3)"),('klart hål',"clean();G_.setCourse(3);G_.startPlay();go(3);for(let k=0;k<14&&G_.G.st!='done';k++){G_.launchT((G_.G.ok[0]+G_.G.ok[1])/2,0);let i=0;while(G_.G.st=='fly'&&i++<4000)G_.step(.05);if(G_.G.st=='res'){G_.go();go(60)}}go(40)"),
('range',"clean();G_.startRange();go(3)"),('rangeresultat',"clean();G_.startRange();slag()"),('kör bil',"clean();G_.G.set.cart=1;G_.startPlay();slag();G_.go();go(3)"),('åk golfbil',"clean();G_.roam();go(5)"),('åk till-meny',"clean();G_.roam();go(5);Q('#jump').click()"),('minibar',"clean();G_.roam();go(5);G_.openBar();go(20)"),
('drönare',"clean();G_.fly();go(3)"),('drönarkamera',"clean();G_.fly();go(3);Q('#dk').click()"),('flyg till',"clean();G_.fly();go(3);Q('#dt2').click()"),('bollhåv',"clean();G_.setCourse(0);Q('#start').hidden=true;G_.startHole(12);(()=>{for(let a=0;a<9000;a++){const x=-60+(a%90)*3,z=330+(a/90|0)*3,w=G_.sdf.wat(x,z);if(w>-2&&w<-.6&&G_.hunt.open(x,z,null))return}})();go(90)")]
def main(devs):
    bad=0
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for d in devs:
            w,h,ua,t=DEV[d];c=b.new_context(viewport={'width':w,'height':h},has_touch=t,is_mobile=t,**({'user_agent':ua} if ua else {}));pg=c.new_page();errs=[]
            pg.on('pageerror',lambda e:errs.append(str(e)[:300]));pg.on('console',lambda m:errs.append(m.text[:300]) if m.type=='error' and 'open-meteo' not in m.text and 'ERR_' not in m.text else None)
            pg.set_default_timeout(200000);pg.goto('file:///home/claude/golf/out/haninge-slottsbanan.html?still&lq');pg.wait_for_function('window.G_&&G_.ready');pg.evaluate('()=>{'+H+'}');n=0;t0=time.time()
            for s,js in ST:
                try: pg.evaluate('()=>{'+js+'}')
                except Exception as e: print(d,s,'UPPSTÄLLNING',str(e)[:200]);bad+=1;continue
                pg.wait_for_timeout(450);L=pg.evaluate('list()');fl=[]
                for q in L:
                    pg.evaluate('()=>{'+js+'}');pg.wait_for_timeout(30);a=pg.evaluate(f"at({q['i']})");n+=1;nm=q['n'] or q['id']
                    if a['out']: fl.append(f"{nm}: utanför skärmen")
                    if not a['ok'] and (s in('scorekort','inställningar','proffsinst','forma slag','kameror','klubbor','åk till-meny','drönarkamera','flyg till') ): continue
                    if not a['ok']: fl.append(f"{nm}: TÄCKS av {a['by']}");continue
                    if min(a['w'],a['h'])<40: fl.append(f"{nm}: liten {a['w']:.0f}x{a['h']:.0f}")
                    if a['clip']: fl.append(f"{nm}: text klipps")
                    if q['id'] in('phd','cam'): continue
                    x=pg.evaluate('sig()');(pg.touchscreen.tap if t else pg.mouse.click)(a['x'],a['y']);y=x
                    for _ in range(8):
                        pg.wait_for_timeout(25);pg.evaluate('()=>{go(1)}');y=pg.evaluate('sig()')
                        if y!=x: break
                    if x==y:
                        pr=pg.evaluate(f"document.querySelector('[data-i=\"{q['i']}\"]')?.getAttribute('aria-pressed')")
                        if pr!='true': fl.append(f"{nm}: INGET HÄNDER")
                    if q['id']=='cam': pg.evaluate("()=>{}");pg.wait_for_function('!G_.G.busy')
                print(d,s,len(L),'knappar',('| '+' | '.join(fl)) if fl else 'ok',flush=True);bad+=len(fl)
            print('==',d,n,'tryck',round(time.time()-t0),'s fel',list(dict.fromkeys(errs))[:5],flush=True);c.close()
        b.close()
    print('ANMÄRKNINGAR',bad)
if __name__=='__main__': main(sys.argv[1:] or DEV)
