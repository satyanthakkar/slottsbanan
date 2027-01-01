from prev import *
import bmesh, cv2
d=pickle.load(open('rt.pkl','rb'));V=d['V'];wm=d['wm'];H=d['H'];T=d['T'];G=np.array(d['G']);N=d['N'];keep=d['keep'];idx={b:i for i,b in enumerate(keep)}
AD=d['addr']
tf=[f for f,g in zip(d['F'],G) if N[g]=='helper-tights']
tv=sorted({v for f in tf for v in f})
print({k:H[k].round(3).tolist() for k in('root','spine05','spine03','upperleg01.L','lowerleg01.L','foot.L','upperarm01.L','lowerarm01.L','wrist.L','neck01','head')})
waist=H['spine05'][1]+.045; print('waist',waist)
def armt(p):
    s='L' if p[0]>0 else 'R';a=H['upperarm01.'+s];b=H['lowerarm01.'+s];e=b-a;return (p-a)@e/(e@e),s
def leg(p):
    s='L' if p[0]>0 else 'R';return s
def smooth(P,F,it,lam=.5,fix=None):
    n=len(P);A=[set() for _ in range(n)]
    for f in F:
        for i in range(len(f)): a,b=f[i],f[(i+1)%len(f)];A[a].add(b);A[b].add(a)
    P=P.copy()
    for _ in range(it):
        Q=np.array([P[list(a)].mean(0) if a else P[i] for i,a in enumerate(A)]);m=np.full((n,1),lam)
        if fix is not None: m[fix]=0
        P=P+(Q-P)*m
    return P
def normals(P,F):
    Nn=np.zeros_like(P)
    for f in F:
        q=P[f];n=np.cross(q[2]-q[0],q[3]-q[1]) if len(f)==4 else np.cross(q[1]-q[0],q[2]-q[0]);Nn[f]+=n
    return Nn/np.maximum(np.linalg.norm(Nn,axis=1,keepdims=True),1e-9)
def region(sel):
    F=[f for f in tf if all(sel(V[v]) for v in f)];u=sorted({v for f in F for v in f});r={v:i for i,v in enumerate(u)}
    return np.array(u),[[r[v] for v in f] for f in F]
def border(F):
    from collections import Counter
    c=Counter(tuple(sorted((f[i],f[(i+1)%len(f)]))) for f in F for i in range(len(f)));return sorted({v for e,k in c.items() if k==1 for v in e})
def fore(p):
    s='L' if p[0]>0 else 'R';a=H['lowerarm01.'+s];b=H['wrist.'+s];e=b-a;return (p-a)@e/(e@e)
def is_shirt(p):
    t,s=armt(p); arm=abs(p[0])>.17 and p[1]>1.0
    if abs(p[0])>.20 and t>.9 and fore(p)>.93 : return False
    if p[1]>H['neck01'][1]+.03: return False
    return p[1]>waist-.055 
us,Fs=region(is_shirt); Ps=V[us].copy(); bs=border(Fs)
Ps=smooth(Ps,Fs,6,.5,bs); Ns=normals(Ps,Fs); 
off=np.full(len(us),.012)
for i,p in enumerate(Ps):
    t,s=armt(p)
    if abs(p[0])>.19 and t>0: off[i]=.006+.012*min(max(t,0)/.6,1)
    elif p[1]>H['neck01'][1]-.05: off[i]=.006
    elif p[1]<waist+.012: off[i]=.011
    elif p[1]<waist+.22: off[i]=.013+.014*np.sin(np.pi*min(1,(p[1]-waist-.02)/.2)*.5)
    else: off[i]=.016
for i,p in enumerate(Ps):
    if abs(p[0])>.2 and fore(p)>.70: off[i]=.018-.0125*min(1,(fore(p)-.70)/.16)
Ps=Ps+Ns*off[:,None]
for i in bs:   # straight ribbed cuff
    p=Ps[i]
    if abs(p[0])>.25:
        s='L' if p[0]>0 else 'R';e=H['wrist.'+s]-H['lowerarm01.'+s];Ps[i]=p+e*(.93-fore(p))
def is_tr(p): return p[1]<waist+.012 and p[1]>H['foot.L'][1]+.005 and not(abs(p[0])>.25 and p[1]>.7)
ut,Ft=region(is_tr); Pt=V[ut].copy();bt=border(Ft)
Pt=smooth(Pt,Ft,3,.5,bt);Nt=normals(Pt,Ft);Pt=Pt+Nt*(.009+.008*np.clip((Pt[:,1]-H['upperleg01.L'][1]+.05)/.12,0,1))[:,None]
kn=H['lowerleg01.L'][1]
for i,p in enumerate(Pt):
    s=leg(p);a=H['upperleg01.'+s];b=H['lowerleg01.'+s];c=H['foot.'+s]
    if p[1]<a[1]-.12:
        if p[1]>b[1]: k=(p[1]-b[1])/(a[1]-b[1]);ax=b+(a-b)*k;R=.084+.02*k*2
        else: k=(p[1]-c[1])/(b[1]-c[1]);ax=c+(b-c)*k;ax=ax+np.array([0,0,.004]);R=.074+.010*k
        q=p-ax;q[1]=0;r=np.linalg.norm(q);w=min(1,(a[1]-.12-p[1])/.12)
        if r<R: Pt[i]=p+q/r*(R-r)*w
Pt=smooth(Pt,Ft,2,.5,bt)
print('shirt',len(us),len(Fs),'trs',len(ut),len(Ft))
PRE={}
def sim(name,P,F,u,pinf,frames,scale,stiff,body):
    posed=np.einsum('vj,jab,vb->va',wm[u],d['O'][AD],P)+np.einsum('vj,ja->va',wm[u],d['X'][AD]-np.einsum('jab,jb->ja',d['O'][AD],np.array([H[b] for b in keep])))
    o=mesh(name,P*1,F,(.2,.3,.6)); me=o.data
    for b in keep: o.vertex_groups.new(name=b)
    pg=o.vertex_groups.new(name='PIN')
    for i,v in enumerate(u):
        for j in np.nonzero(wm[v]>1e-4)[0]: o.vertex_groups[int(j)].add([i],float(wm[v,j]),'REPLACE')
        w=pinf(P[i]); 
        if w>0: pg.add([i],w,'REPLACE')
    o.shape_key_add(name='rest');k=o.shape_key_add(name='pose')
    cen=P.mean(0)
    for i,c in enumerate(C(posed)): k.data[i].co=c
    # apply subsurf on both shapes separately
    out={}
    for nm in('rest','pose'):
        o.active_shape_key_index=0; k.value=1. if nm=='pose' else 0.
        if not o.modifiers: m=o.modifiers.new('s','SUBSURF');m.levels=2;m.render_levels=2
        dg=bpy.context.evaluated_depsgraph_get();dg.update();e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg)
        out[nm]=me
    co={nm:np.array([v.co[:] for v in out[nm].vertices]) for nm in out}
    me=out['pose']; W=np.zeros((len(me.vertices),len(keep)));pin=np.zeros(len(me.vertices))
    for v in me.vertices:
        for g in v.groups:
            if g.group<len(keep): W[v.index,g.group]=g.weight
            else: pin[v.index]=g.weight
    W/=W.sum(1,keepdims=True); Fq=[list(p.vertices) for p in me.polygons]
    bpy.data.objects.remove(o)
    U=lambda c:np.stack([c[:,0],c[:,2],-c[:,1]],1)
    o=mesh(name+'s',U(co['pose']),Fq,(.2,.3,.6));o.shape_key_add(name='B');r=o.shape_key_add(name='R');rc=co['rest'];rc=(rc-rc.mean(0))*scale+rc.mean(0)
    for i,c in enumerate(rc): r.data[i].co=c
    r.value=0
    pg=o.vertex_groups.new(name='PIN')
    for i,w in enumerate(pin): 
        if w>0: pg.add([i],w,'REPLACE')
    m=o.modifiers.new('c','CLOTH');s=m.settings;s.quality=8;s.mass=.18;s.tension_stiffness=stiff;s.compression_stiffness=stiff;s.shear_stiffness=stiff*.4;s.bending_stiffness=.35;s.air_damping=2;s.vertex_group_mass='PIN';s.pin_stiffness=5;s.rest_shape_key=r
    cs=m.collision_settings;cs.collision_quality=3;cs.distance_min=.003;cs.use_self_collision=False
    m.point_cache.frame_start=1;m.point_cache.frame_end=frames
    sc=bpy.context.scene
    for f in range(1,frames+1): sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);R=U(np.array([v.co[:] for v in e.to_mesh().vertices]))
    bpy.data.objects.remove(o)
    print(name,len(R),'moved',np.linalg.norm(R-U(co['pose']),axis=1).max())
    PRE[name]=U(co['pose']);return R,Fq,W,U(co['rest'])
sc=setup(700,900,12); sc.gravity=(0,0,-9.8)
fb=[f for f,g in zip(d['F'],G) if g==0]
Vp=lbs(d,V,wm,AD); bo=mesh('body',Vp[:13380],fb);
def colm(o):
    m=o.modifiers.new('col','COLLISION');o.collision.thickness_outer=.004;o.collision.cloth_friction=8
colm(bo)
nk=H['neck01'][1]
sh=sim('shirt',Ps,Fs,us,lambda p:1. if p[1]<waist+.004 or p[1]>nk-.012 else (.0 if abs(p[0])>.17 else max(0,(p[1]-(nk-.07))/.06)*.6),45,1.02,14,bo)
tr=sim('trs',Pt,Ft,ut,lambda p:1. if p[1]>waist-.05 else 0,45,1.0,18,bo)
Z=[b for b in keep]
AR=[idx[b] for b in keep if b.startswith(('upperarm','shoulder','lowerarm'))]
sw=np.clip(sh[2][:,AR].sum(1)*1.6,0,1)[:,None]
q=smooth(sh[0],sh[1],14,.6);q2=smooth(sh[0],sh[1],2,.5)
sw=np.clip((sh[2][:,[idx[b] for b in keep if b.startswith(('upperarm','lowerarm','wrist'))]].sum(1)-.12)/.35,0,1)
for _ in range(1): sw=smooth(np.repeat(sw[:,None],3,1),sh[1],25,.6)[:,:1]
pp=smooth(PRE['shirt'],sh[1],6,.5);pp[border(sh[1])]=PRE['shirt'][border(sh[1])];R_=q2*(1-sw)+pp*sw;sh=(smooth(R_,sh[1],1,.4),)+sh[1:]
tq=smooth(tr[0],tr[1],2,.5);tp=smooth(PRE['trs'],tr[1],10,.5);bt_=border(tr[1]);tp[bt_]=PRE['trs'][bt_];ry=tr[3][:,1];w_=np.clip((ry-(waist-.24))/.13,0,1);w_=(w_*w_*(3-2*w_))[:,None];tr=(tq*(1-w_)+tp*w_,)+tr[1:]
pickle.dump(dict(shirt=sh,trs=tr,waist=waist),open('cloth.pkl','wb'))
mesh('S',sh[0],sh[1],(.75,.75,.78));mesh('T',tr[0],tr[1],(.08,.1,.16));g=[[-3,0,-3],[3,0,-3],[3,0,3],[-3,0,3]];mesh('g',g,[[3,2,1,0]],(.1,.25,.05))
ims=[]
for p in((1.1,1.4,4.6),(4.5,1.2,-.8),(-3.5,1.4,2)):
    cam(p,(0,.85,0),24);sc.render.filepath='/tmp/p.png';bpy.ops.render.render(write_still=True);ims.append(cv2.imread('/tmp/p.png'))
cv2.imwrite('a.png',np.hstack(ims))
