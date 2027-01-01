from playwright.sync_api import sync_playwright
import base64,time
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True,is_mobile=True,user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Mobile');pg=c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)));pg.on('console',lambda m:er.append(m.text[:300]) if m.type=='error' else None)
    pg.set_default_timeout(290000);pg.goto('file:///home/claude/golf/out/haninge-slottsbanan.html?still');pg.wait_for_function('window.G_&&G_.ready')
    M="const m=()=>{G_.R.info.autoReset=false;G_.R.info.reset();G_.finishCam();G_.post.render();const r=G_.R.info.render;return [r.calls,Math.round(r.triangles/1000)+'k']};"
    print('triangles',pg.evaluate("()=>{"+M+"const o={};G_.startPlay();for(const h of [1,5,13,15]){G_.startHole(h);G_.step(.016);G_.snap();o[h]=m();}return JSON.stringify(o)}"))
    print('drive',pg.evaluate("""()=>{const o=[];for(const h of [1,3,5,8,11,13,15,18]){G_.startHole(h);const g=G_.G,q=G_.HX[h-1],a=q.aim||q.pin,d=Math.hypot(a[0]-q.tee[0],a[1]-q.tee[1]),k=Math.min(1,140/d);g.pos=[q.tee[0]+(a[0]-q.tee[0])*k,q.tee[1]+(a[1]-q.tee[1])*k];g.lie=G_.lie(...g.pos);g.n=1;G_.drive('ball');let i=0;const c=G_.cart;for(;i<2500&&!g.dn;i++){let y=Math.atan2(g.pos[0]-c.x,-(g.pos[1]-c.z))-c.yaw;y=Math.atan2(Math.sin(y),Math.cos(y));G_.joy.x=Math.max(-1,Math.min(1,y*2));G_.joy.y=.9;G_.step(.033);}o.push(h+':'+(g.dn?Math.round(i*.033)+'s':'ej '+Math.round(Math.hypot(g.pos[0]-c.x,g.pos[1]-c.z))+'m '+c.msg));G_.joy.x=G_.joy.y=0;G_.arrive();}return o.join(' ')}"""))
    pg.evaluate("()=>{G_.startHole(12);G_.step(.016);G_.snap();G_.step(.1)}");t=time.time()
    u=pg.evaluate("async()=>{const u=await G_.photo(7680);if(!u)return null;const b=await(await fetch(u)).blob();const a=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<a.length;i+=32768)s+=String.fromCharCode(...a.subarray(i,i+32768));return btoa(s)}")
    if u: open('buildc/ph.jpg','wb').write(base64.b64decode(u))
    print('foto',round(time.time()-t),pg.inner_text('#pht'),er);b.close()
