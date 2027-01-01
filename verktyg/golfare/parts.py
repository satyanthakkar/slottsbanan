from prev import *
import bmesh,cv2
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
exec(open('cloth.py').read().split("us,Fs=region")[0].split("AD=d['addr']")[1].join(["d=pickle.load(open('rt.pkl','rb'));V=d['V'];wm=d['wm'];H=d['H'];T=d['T'];G=np.array(d['G']);N=d['N'];keep=d['keep'];idx={b:i for i,b in enumerate(keep)}\nAD=d['addr']",""]))
cl=pickle.load(open('cloth.pkl','rb'));Hm=np.array([H[b] for b in keep])
parts={}
def unskin(P,W):
    A=np.einsum('vj,jab->vab',W,d['O'][AD]);t=W@(d['X'][AD]-np.einsum('jab,jb->ja',d['O'][AD],Hm));return np.linalg.solve(A,(P-t)[...,None])[...,0]
def tri(F): 
    o=[]
    for f in F:
        for i in range(1,len(f)-1): o.append((f[0],f[i],f[i+1]))
    return np.array(o)
def vn(P,T_):
    n=np.zeros_like(P);c=np.cross(P[T_[:,1]]-P[T_[:,0]],P[T_[:,2]]-P[T_[:,0]])
    for k in range(3): np.add.at(n,T_[:,k],c)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def add(name,P,F,W,uv=None):
    T_=tri(F);parts[name]=dict(P=P,T=T_,W=W,uv=uv,F=F)
    print(name,len(P),len(T_))
tk=cKDTree(V[tv]);bk=cKDTree(V[:13380])
def tw(P,tree=tk,ids=np.array(tv),k=4):
    D,I=tree.query(P,k);w=1/(D+1e-4)**2;w/=w.sum(1,keepdims=True);W=np.einsum('vk,vkj->vj',w,wm[ids[I]]);return W/W.sum(1,keepdims=True)
bw=lambda P:tw(P,bk,np.arange(13380))
S,Fs,Ws,Rst=cl['shirt'];S=unskin(S,Ws);Tt,Ft,Wt,_=cl['trs'];Tt=unskin(Tt,Wt);waist=cl['waist']
# keep shirt/trousers separated at waist
Fs_=[f for f in Fs if max(S[v][1] for v in f)>waist-.012];add('shirt',S,Fs_,Ws,np.c_[Rst[:,0]/2+.5,Rst[:,1]/2]);add('trousers',Tt,Ft,Wt)
sN=vn(S,tri(Fs))
def subd(P,F,uv,lv):
    me=bpy.data.meshes.new('x');me.from_pydata(P.tolist(),[],F);
    if uv is not None:
        l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',np.array([c for f in uv for t in f for c in t]).ravel())
    o=bpy.data.objects.new('x',me);bpy.context.scene.collection.objects.link(o);m=o.modifiers.new('s','SUBSURF');m.levels=lv
    dg=bpy.context.evaluated_depsgraph_get();dg.update();e=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
    P2=np.array([v.co[:] for v in e.vertices]);F2=[list(p.vertices) for p in e.polygons];u=None
    if uv is not None:
        a=np.zeros(len(e.loops)*2);e.uv_layers[0].data.foreach_get('uv',a);a=a.reshape(-1,2);u=[a[p.loop_start:p.loop_start+p.loop_total] for p in e.polygons]
    return P2,F2,u
bpy.ops.wm.read_factory_settings(use_empty=True)
# ---- skin
nk=H['neck01'][1]
def vis(p):
    if p[1]>nk-.045 and abs(p[0])<.16: return 'h'
    if abs(p[0])>.2:
        t,s=armt(p)
        if t>.9 and fore(p)>.74: return 'a'
    return None
kind=[vis(p) for p in V[:13380]]
VT=d['VT'];sf=[];su=[]
for f,ft,g in zip(d['F'],d['FT'],G):
    if g==0 and all(kind[v] for v in f): sf.append(f);su.append([VT[t] for t in ft])
u=sorted({v for f in sf for v in f});r={v:i for i,v in enumerate(u)};P,F2,U2=subd(V[u],[[r[v] for v in f] for f in sf],su,1)
P=P+0
# split verts by uv
key={};nP=[];nU=[];nF=[]
src=[]
for f,uu in zip(F2,U2):
    q=[]
    for v,t in zip(f,uu):
        k=(v,round(t[0],5),round(t[1],5))
        if k not in key: key[k]=len(nP);nP.append(P[v]);nU.append(t);src.append(v)
        q.append(key[k])
    nF.append(q)
nP=np.array(nP);n0=vn(P,tri(F2))[src]
add('skin',nP,nF,bw(nP),np.array(nU));parts['skin']['N']=n0
skP,skF=P,F2
# ---- glove (left hand)
sel=[f for f in F2 if all(P[v][0]>0 and (P[v]-H['wrist.L'])@(H['finger3-1.L']-H['wrist.L'])>-.0012 and abs(P[v][0])>.4 for v in f)]
u=sorted({v for f in sel for v in f});r={v:i for i,v in enumerate(u)};gf=[[r[v] for v in f] for f in sel];gp=P[u]+vn(P,tri(F2))[u]*.0016;add('glove',gp,gf,bw(P[u]))
# ---- shoes
for sd in 'LR':
    sg=1 if sd=='L' else -1
    m=[v for v in range(13380) if V[v][0]*sg>0 and V[v][1]<.105]
    p=V[m];hd=bpy.data.meshes.new('h');bm=bmesh.new()
    for c in p: bm.verts.new(c.tolist())
    bmesh.ops.convex_hull(bm,input=bm.verts);bm.to_mesh(hd);o=bpy.data.objects.new('h',hd);bpy.context.scene.collection.objects.link(o)
    md=o.modifiers.new('r','REMESH');md.mode='VOXEL';md.voxel_size=.0075;sm=o.modifiers.new('s','SMOOTH');sm.iterations=6;sm.factor=.5
    dg=bpy.context.evaluated_depsgraph_get();dg.update();e=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o)
    Q=np.array([v.co[:] for v in e.vertices]);QF=[list(x.vertices) for x in e.polygons];n=vn(Q,tri(QF));Q=Q+n*.0055
    # toe spring + concave instep between ankle & toe
    ank=H['foot.'+sd];to=H['toes.'+sd];ax=(to-ank)*[1,0,1];ln=np.linalg.norm(ax);ax/=ln
    al=(Q-ank)@ax; k=np.clip(al/(ln*1.0),0,1); lim=.108-.062*k**.8; hi=Q[:,1]>lim; Q[hi,1]=lim[hi]+(Q[hi,1]-lim[hi])*.15
    Q[:,1]=np.maximum(Q[:,1],-.004)
    fw=np.clip((al-ln*.75)/(ln*.5),0,1);W=np.zeros((len(Q),len(keep)));W[:,idx['foot.'+sd]]=1-fw;W[:,idx['toes.'+sd]]=fw
    lo=np.clip((Q[:,1]-.075)/.04,0,1)*(al<ln*.45);W*=1-lo[:,None]*.5;W[:,idx['lowerleg02.'+sd]]+=lo*.5
    add('shoe'+sd,Q,QF,W)
    from scipy.spatial import ConvexHull
    xz=Q[Q[:,1]<.03][:,[0,2]];h=ConvexHull(xz);o2=xz[h.vertices];
    t=np.linspace(0,1,49)[:-1];sgl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([o2,o2[:1]]),axis=0),axis=1))];oo=np.vstack([o2,o2[:1]]);R_=np.stack([np.interp(t*sgl[-1],sgl,oo[:,i]) for i in(0,1)],1)
    c=R_.mean(0);nn=(R_-c)/np.linalg.norm(R_-c,axis=1,keepdims=True)
    L=[(R_+nn*a,y) for a,y in((-.004,-.014),(.002,-.0125),(.0045,-.004),(.0035,.007),(-.002,.012))]
    SP=np.array([[x[0],y,x[1]] for ring,y in L for x in ring]+[[c[0],-.014,c[1]]]);n=48
    SF=[[a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i] for a in range(4) for i in range(n)]+[[4*n+n,(i+1)%n,i] for i in range(n)]
    T_=tri(SF); 
    if ((vn(SP,T_)[n*2]*[1,0,1])@np.array([nn[0][0],0,nn[0][1]]))<0: SF=[f[::-1] for f in SF]
    al=(SP-ank)@ax;fw=np.clip((al-ln*.75)/(ln*.5),0,1);W=np.zeros((len(SP),len(keep)));W[:,idx['foot.'+sd]]=1-fw;W[:,idx['toes.'+sd]]=fw;add('sole'+sd,SP,SF,W)
# ---- grid helper
def grid(fn,nu,nv,close=False):
    P=np.array([fn(i/(nu if close else nu-1),j/(nv-1)) for j in range(nv) for i in range(nu)])
    F=[[j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i] for j in range(nv-1) for i in range(nu if close else nu-1)];return P,F
def outward(P,F,c):
    n=vn(P,tri(F)); return F if np.sum(n*(P-c))>0 else [f[::-1] for f in F]
# ---- belt
a_=np.linspace(0,2*np.pi,97)[:-1];tb=Tt[(Tt[:,1]>waist-.03)&(Tt[:,1]<waist+.012)];c=tb.mean(0)
def rad(a,arr_a,arr_r,w=.12):
    q=np.abs(np.angle(np.exp(1j*(arr_a-a))))<w
    while not q.any(): w*=1.5;q=np.abs(np.angle(np.exp(1j*(arr_a-a))))<w
    return np.percentile(arr_r[q],80)
RB=[]
for y0,y1 in((-.034,-.017),(-.017,-.001),(-.004,.013)):
    tb=Tt[(Tt[:,1]>waist+y0)&(Tt[:,1]<waist+y1)];an=np.arctan2(tb[:,0]-c[0],tb[:,2]-c[2]);rr=np.hypot(tb[:,0]-c[0],tb[:,2]-c[2]);q=np.array([rad(a,an,rr) for a in a_])
    for _ in range(4): q=(np.roll(q,1)+q*2+np.roll(q,-1))/4
    RB.append(q)
Rb=RB[1]
def bf(u,v):
    i=int(round(u*96))%96;k=int(round(v*5));pr=[(-.019,-.001),(-.0185,.004),(-.016,.0052),(.016,.0052),(.0185,.004),(.019,-.002)][k];R_=np.interp(pr[0],[-.019,-.003,.013],[RB[0][i],RB[1][i],RB[2][i]])
    return [c[0]+np.sin(a_[i])*(R_+pr[1]),waist-.006+pr[0],c[2]+np.cos(a_[i])*(R_+pr[1])]
P,F=grid(bf,96,6,True);F=outward(P,F,np.array([c[0],waist,c[2]]));add('belt',P,F,tw(P,k=8))
bz=c[2]+Rb[0]+.0065;bx=[]
P=np.array([[x,waist-.006+y,bz+z] for z in(0,.005) for y in(-.021,.021) for x in(-.022,.022)]);F=[[4,5,7,6],[0,2,3,1],[0,1,5,4],[2,6,7,3],[0,4,6,2],[1,3,7,5]];add('buckle',P[[i for f in F for i in f]],[[4*k+i for i in range(4)] for k in range(6)],tw(np.tile([[0,waist,c[2]+Rb[0]]],(24,1)),k=8))
# ---- collar
nb=[v for v in border(Fs) if S[v][1]>nk-.06 and abs(S[v][0])<.13];nb=S[nb];cc=nb.mean(0);ca=np.arctan2(nb[:,0]-cc[0],nb[:,2]-cc[2]);cr=np.hypot(nb[:,0]-cc[0],nb[:,2]-cc[2]);
hv=V[:13380];hv=hv[(np.abs(hv[:,1]-nk-.04)<.02)&(np.abs(hv[:,0])<.1)];ha=np.arctan2(hv[:,0]-cc[0],hv[:,2]-cc[2]);hr=np.hypot(hv[:,0]-cc[0],hv[:,2]-cc[2])
st=cKDTree(S)
def col(u,v):
    a=(.13+u*(2*np.pi-.26)); q=np.exp(-(np.angle(np.exp(1j*(ca-a)))/.15)**2);y0=(nb[:,1]@q)/q.sum();r0=(cr@q)/q.sum();rn=max(rad(a,ha,hr,.2)+.008,.045)
    fr=max(0,np.cos(a))
    b=np.array([np.sin(a),0,np.cos(a)]);B0=np.array([cc[0],y0-.006,cc[2]])+b*(r0+.004);top=np.array([cc[0],y0+.028-.014*fr,cc[2]])+b*(rn+.004)
    drop=.036+.010*fr**4; out=top+b*(.008+.016)+np.array([0,-drop,0])
    if v<=.4: k=v/.4;p=B0*(1-k)+top*k
    else:
        k=(v-.4)/.6;p=top*(1-k)+out*k+(b*.005+np.array([0,.004,0]))*np.sin(np.pi*min(k*1.2,1))
        dd,i=st.query(p);n=sN[i];h=(p-S[i])@n
        if h<.006: p=p+n*(.006-h)
    return p
P,F=grid(col,72,14)
PP=P.reshape(14,72,3)
for _ in range(14):
    PP[:,1:-1]=(PP[:,:-2]+2*PP[:,1:-1]+PP[:,2:])/4
    PP[6:-1]=(PP[5:-2]+2*PP[6:-1]+PP[7:])/4
for e,i1,i2 in((0,1,2),(-1,-2,-3)): PP[:,e]=2*PP[:,i1]-PP[:,i2]
P=PP.reshape(-1,3)
_d,_i=st.query(P);_h=np.einsum('ij,ij->i',P-S[_i],sN[_i]);_m=(np.arange(len(P))//72>=6);_p=np.where(_m,np.clip(.007-_h,0,.03),0).reshape(14,72)
for _ in range(6): _p[:,1:-1]=np.maximum(_p[:,1:-1],(_p[:,:-2]+_p[:,2:])/2)*.5+(_p[:,:-2]+_p[:,2:])/4
P=P+sN[_i]*_p.reshape(-1,1);F=outward(P,F,cc);add('collar',P,F,tw(P,k=8))
# placket & buttons
fz=lambda y:S[(np.abs(S[:,1]-y)<.012)&(np.abs(S[:,0])<.02)][:,2].max()
yt=nk-.03
def pl(u,v): y=yt-v*.15;x=(u-.5)*.03;return [x,y,fz(y)+.003-.002*(abs(u-.5)*2)**4]
P,F=grid(pl,7,16);F=outward(P,F,np.array([0,1.3,0]));add('placket',P,F,tw(P,k=8))
bp=[];bfz=[]
for y in(yt-.045,yt-.085,yt-.125):
    k=len(bp);z=fz(y)+.0045
    for i in range(12): bp.append([.0055*np.cos(i*np.pi/6),y+.0055*np.sin(i*np.pi/6),z])
    bp.append([0,y,z+.001]);bfz+=[[k+i,k+(i+1)%12,k+12] for i in range(12)]
add('buttons',np.array(bp),bfz,tw(np.array(bp),k=8))
# ---- cap
hc=np.array([0,H['head'][1]+.115,.028]);top=V[:13380][:,1].max();print('head top',top,'hc',hc)
hp=V[:13380];hp=hp[(hp[:,1]>H['head'][1]+.02)&(np.abs(hp[:,0])<.1)]
ears=(np.abs(hp[:,0])>.07)&(hp[:,1]<hc[1]+.0); hp=hp[~ears]
hd=hp-hc;hl=np.linalg.norm(hd,axis=1);hdn=hd/hl[:,None]
def sup(dr): 
    w=np.exp((hdn@dr-1)*28);return (hl*w).sum()/w.sum()
brow=max(p[1] for p in V[14598:14670]);print('eye top',brow)
def rimy(a): f=(1+np.cos(a))/2;return (brow+.043)*f+(brow+.007)*(1-f)
def capf(u,v,ex=.0085):
    a=u*2*np.pi;b=np.array([np.sin(a),0,np.cos(a)])
    # find elevation at rim
    el0=np.arctan2(rimy(a)-hc[1],.095);el=el0+(np.pi/2-el0)*v
    dr=b*np.cos(el)+np.array([0,np.sin(el),0]);R=sup(dr)+ex+.010*np.sin(np.pi*min(1,v*1.15))**1.0
    seam=-.0012*np.exp(-(np.angle(np.exp(1j*(a*6)))/.22)**2)*(v>.02)*min(1,(1-v)*6)
    return hc+dr*(R+seam)
P,F=grid(capf,96,22,True);F=outward(P,F,hc);W=np.zeros((len(P),len(keep)));W[:,idx['head']]=1;add('cap',P,F,W)
def brim(u,v):
    a=(u-.5)*2*1.12;p=capf((a/(2*np.pi))%1,0.0,.0075);L=.078*np.cos(a*1.36)**.75 if abs(a*1.36)<np.pi/2 else 0
    vv=min(v,1-v)*2 if False else v
    q=p+np.array([np.sin(a)*.25,0,1])*L*vv; q[1]-=.030*vv*vv*.8+.012*vv+ .55*(q[0]**2)*(.5+3.0*vv)-.55*(p[0]**2)*.5; return q
P1,F1=grid(brim,41,10);n=vn(P1,tri(F1));n=n if n[200][1]>0 else -n;P2=P1-n*.0022;k=len(P1)
F=[f for f in F1]+[[k+i for i in f[::-1]] for f in F1]+[[9*41+i,9*41+i+1,k+9*41+i+1,k+9*41+i] for i in range(40)]
P=np.vstack([P1,P2]); 
if vn(P1,tri(F1))[200][1]<0: F=[f[::-1] for f in F]
W=np.zeros((len(P),len(keep)));W[:,idx['head']]=1;add('brim',P,F,W)
# ---- hair region
sn=vn(skP,tri(skF))
def hair(p):
    if p[1]<H['head'][1]-.005 or abs(p[0])>.11: return False
    y=p[1]-brow; z=p[2]-H['head'][2]
    if z>.075: return y>.055
    if z>.045: return y>-.005 if abs(p[0])>.055 else y>.055
    if z>-.002 : return y>.012 and abs(p[0])<.079+.0
    return y>-.055+.05*max(0,(z+.03)/.03)
sel=[f for f in skF if all(hair(skP[v]) for v in f)];u=sorted({v for f in sel for v in f});r={v:i for i,v in enumerate(u)};P=skP[u];W=np.zeros((len(P),len(keep)));W[:,idx['head']]=1;add('hair',P,[[r[v] for v in f] for f in sel],W);parts['hair']['N']=sn[u]
# ---- eyes
for sd,a in(('L',14598),('R',14670)):
    e=V[a:a+72];c=(e.min(0)+e.max(0))/2;R=(e.max(0)-e.min(0))[:2].mean()/2
    P,F=grid(lambda u,v:c+R*np.array([np.sin(v*1.9)*np.cos(u*2*np.pi),np.sin(v*1.9)*np.sin(u*2*np.pi),np.cos(v*1.9)]),24,16,True);F=outward(P,F,c)
    uv=np.array([[.5+.5*v*np.cos(u*2*np.pi),.5+.5*v*np.sin(u*2*np.pi)] for v in np.linspace(0,1,16) for u in np.arange(24)/24]);W=np.zeros((len(P),len(keep)));W[:,idx['head']]=1;add('eye'+sd,P,F,W,uv)
# ---- sunglasses
def lens(sd,ring):
    sg=1 if sd=='L' else -1;a=14598 if sd=='L' else 14670;e=V[a:a+72];c=(e.min(0)+e.max(0))/2;zf=e[:,2].max()+.0150
    n=48;P=[];F=[]
    def pt(t,k,dz):
        q=np.cos(t),np.sin(t);p=.42;x=np.sign(q[0])*abs(q[0])**p*.0255*k;y=np.sign(q[1])*abs(q[1])**p*.0195*k
        x*=1+.10*y/.0195*(1); y+=.0022*(x*1/.0255)*(y>0)
        X=c[0]+sg*(x+.0015);return [X,c[1]-.002+y,zf+dz-2.6*max(0,abs(X)-.02)**2]
    T_=np.linspace(0,2*np.pi,n,endpoint=False)
    if ring:
        L=[(1.02,.0025),(1.0,.0035),(1.19,.0035),(1.21,.0020),(1.21,-.0015),(1.19,-.0025),(1.0,-.0025),(1.02,.0025)]
        P=[pt(t,k,dz) for k,dz in L[:-1] for t in T_];m=7;F=[[j*n+i,j*n+(i+1)%n,((j+1)%m)*n+(i+1)%n,((j+1)%m)*n+i] for j in range(m) for i in range(n)]
    else:
        P=[pt(t,k,.0012+.0012*(1-k*k)) for k in(1.03,.6,.25) for t in T_]+[[c[0]+sg*.0015,c[1]-.002,zf+.0024-2.6*max(0,abs(c[0])-.02)**2]]
        F=[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(2) for i in range(n)]+[[2*n+i,2*n+(i+1)%n,3*n] for i in range(n)]
    P=np.array(P)
    if sg<0: F=[f[::-1] for f in F]
    return P,F,c,zf
def boxm(a,b,w,h):
    a,b=np.array(a),np.array(b);dd=(b-a)/np.linalg.norm(b-a);u=np.array([0,1.,0]);u-=dd*(u@dd);u/=np.linalg.norm(u);r_=np.cross(dd,u);P=[p+r_*sx*w/2+u*sy*h/2 for p in(a,b) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
    F=[[0,1,2,3],[7,6,5,4],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]];P=np.array(P);F=outward(P[[i for f in F for i in f]],[[4*k+i for i in range(4)] for k in range(6)],P.mean(0));return P[[i for f in [[0,1,2,3],[7,6,5,4],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]] for i in f]],F
fP=[];fF=[];o_=0;lP=[];lF=[];lo_=0
def ad(P,F):
    global o_;fP.append(P);fF.extend([[i+o_ for i in f] for f in F]);o_+=len(P)
hx=max(abs(p[0]) for p in V[:13380] if abs(p[1]-(V[14598:14670,1].mean()))<.006 and -.01<p[2]-H['head'][2]<.05 and abs(p[0])<.1)
for sd in 'LR':
    P,F,c,zf=lens(sd,True);ad(P,F);P,F,_,_=lens(sd,False);lP.append(P);lF.extend([[i+lo_ for i in f] for f in F]);lo_+=len(P)
    sg=1 if sd=='L' else -1;xo=c[0]+sg*.034;zo=zf-2.6*max(0,abs(xo)-.02)**2;ex=sg*(hx+.004)
    ad(*boxm([xo-sg*.004,c[1]+.006,zo],[ex,c[1]+.006,zo-.014],.004,.010));ad(*boxm([ex,c[1]+.006,zo-.012],[ex,c[1]+.008,H['head'][2]+.004],.0035,.0075));ad(*boxm([ex,c[1]+.010,H['head'][2]+.006],[ex-sg*.002,c[1]-.012,H['head'][2]-.022],.0035,.006))
ad(*boxm([-.0085,c[1]+.007,zf+.001],[.0085,c[1]+.007,zf+.001],.004,.006))
for nm,PP_,FF_ in(('frame',np.vstack(fP),fF),('lens',np.vstack(lP),lF)):
    W_=np.zeros((len(PP_),len(keep)));W_[:,idx['head']]=1;add(nm,PP_,FF_,W_)
d['brow']=brow
pickle.dump((parts,d),open('parts.pkl','wb'))
