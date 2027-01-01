import numpy as np, json, pickle, os
TILT=[float(x) for x in os.environ.get('TILT','33,31').split(',')];SG=36;INX=float(os.environ.get('INX','.03'));ROLL=[float(x) for x in os.environ.get('ROLL','-10,-22').split(',')]
from body import body,M
from bvh import load
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d as gf
nrm=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
V,VT,F,FT,G,N,z=body()
sk=json.load(open(M+'rigs/default.mhskel'));jv=sk['joints'];B=sk['bones']
W=json.load(open(M+'rigs/default_weights.mhw'))['weights']
J=lambda n:V[jv[n]].mean(0)
ground=V[:13380,1].min(); V[:,1]-=ground
keep=['root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head']
for s in 'LR':
    keep+=[f'{b}.{s}' for b in ('clavicle','shoulder01','upperarm01','upperarm02','lowerarm01','lowerarm02','wrist')]
    keep+=[f'finger{i}-{k}.{s}' for i in range(1,6) for k in (1,2,3)]
    keep+=[f'{b}.{s}' for b in ('pelvis','upperleg01','upperleg02','lowerleg01','lowerleg02','foot')]+[f'toes.{s}']
def mapto(b):
    if b.startswith('toe'): return 'toes.'+b[-1]
    while b not in keep: b=B[b]['parent']
    return b
par={}
for b in keep:
    if b=='root': par[b]=None
    elif b.startswith('toes'): par[b]='foot.'+b[-1]
    else: par[b]=mapto(B[b]['parent'])
H={b:J(B['toe2-1.'+b[-1] if b.startswith('toes') else b]['head']) for b in keep}
T={b:J(B['toe2-1.'+b[-1] if b.startswith('toes') else b]['tail']) for b in keep}
idx={b:i for i,b in enumerate(keep)}
wm=np.zeros((len(V),len(keep)))
for b,l in W.items():
    for i,w in l: wm[i,idx[mapto(b)]]+=w
wm/=np.maximum(wm.sum(1,keepdims=True),1e-9)
# --- mocap
TAKE=10
n,p,o,R,P=load('/home/claude/una-dinosauria/cmu-mocap/data/064/64_%02d.bvh'%TAKE);g=n.index
f0,f1=120,len(P); P=P[f0:f1]*.05644;R=R[f0:f1];n_f=len(P)
P=gf(P,1.5,axis=0)
Rs=lambda a:np.stack([np.linalg.svd(x)[0]@np.linalg.svd(x)[2] for x in gf(R[:,g(a)],2.0,axis=0)])
top,imp=297-f0,353-f0
addr=5
legT=np.linalg.norm(H['upperleg01.L']-H['lowerleg01.L'])+np.linalg.norm(H['lowerleg01.L']-H['foot.L'])
legS=np.linalg.norm(np.array(o[g('LeftLeg')]))*.05644+np.linalg.norm(np.array(o[g('LeftFoot')]))*.05644
s=legT/legS;print('leg scale',s)
P=P*s
O=np.zeros((n_f,len(keep),3,3));X=np.zeros((n_f,len(keep),3))
hip=(H['upperleg01.L']+H['upperleg01.R'])/2
src={'root':'Hips','spine05':'LowerBack','spine04':'LowerBack','spine03':'Spine','spine02':'Spine','spine01':'Spine1','neck01':'Neck','neck02':'Neck1','neck03':'Neck1','head':'Head','clavicle.L':'LeftShoulder','clavicle.R':'RightShoulder'}
S={k:Rs(v) for k,v in {(v):v for v in src.values()}.items()}
legsrc=(P[:,g('LeftUpLeg')]+P[:,g('RightUpLeg')])/2
def half(A,Bm,t=.5):
    return np.stack([ (Ro.from_matrix(a)*Ro.from_rotvec((Ro.from_matrix(a).inv()*Ro.from_matrix(b)).as_rotvec()*t)).as_matrix() for a,b in zip(A,Bm)])
R0=S['Hips']; 
glob={'root':R0,'spine05':half(R0,S['LowerBack'],.5),'spine04':S['LowerBack'],'spine03':half(S['LowerBack'],S['Spine']),'spine02':S['Spine'],'spine01':S['Spine1'],
 'neck01':half(S['Spine1'],S['Neck1'],.4),'neck02':half(S['Spine1'],S['Neck1'],.8),'neck03':half(S['Neck1'],S['Head'],.5),'head':S['Head'],
 'clavicle.L':half(S['Spine1'],S['LeftShoulder'],.6),'clavicle.R':half(S['Spine1'],S['RightShoulder'],.6)}
def fk(b):
    q=par[b];i=idx[b]
    if q is None: X[:,i]=legsrc+np.einsum('nij,j->ni',R0,H[b]-hip)
    else: X[:,i]=X[:,idx[q]]+np.einsum('nij,j->ni',O[:,idx[q]],H[b]-H[q])
def frame(a,b):  # columns a, b-orth, cross
    a=nrm(a);b=nrm(b-np.sum(a*b,-1,keepdims=True)*a);return np.stack([a,b,np.cross(a,b)],-1)
def aim(rest_dir,rest_pole,d,pole): return frame(d,pole)@frame(rest_dir,rest_pole).T
drop=np.zeros(n_f)
for sd,L in(('L','Left'),('R','Right')):
    an=P[:,g(L+'Foot')].copy();an[:,1]+=H['foot.'+sd][1]-an[addr:addr+40,1].mean()
    if sd=='L': an[:,1]=H['foot.L'][1]
    hp_=legsrc+np.einsum('nij,j->ni',R0,H['upperleg01.'+sd]-hip); LL=legT*.99
    hz=np.linalg.norm((hp_-an)[:,[0,2]],axis=1); need=hp_[:,1]-an[:,1]-np.sqrt(np.maximum(LL**2-hz**2,.01)); 
    if sd=='R': need[top+5:]=0
    drop=np.maximum(drop,need)
drop=gf(np.maximum(drop,0),6); print('drop',drop[::20].round(3)); legsrc[:,1]-=drop
for b in keep:
    if b in glob: O[:,idx[b]]=glob[b]; fk(b)
# legs ---------------------------------------------------
def ik(A,C,L1,L2,pole):
    v=C-A;d=np.linalg.norm(v,axis=1,keepdims=True);dc=np.minimum(d,(L1+L2)*.9985);u=v/d
    a=(L1**2-L2**2+dc**2)/(2*dc);h=np.sqrt(np.maximum(L1**2-a**2,1e-8))
    q=pole-A;q=nrm(q-np.sum(q*u,1,keepdims=True)*u)
    return A+u*a+q*h, A+u*dc
for sd,L in(('L','Left'),('R','Right')):
    for b in ('pelvis','upperleg01'): O[:,idx[f'{b}.{sd}']]=R0; fk(f'{b}.{sd}')
    A=X[:,idx['upperleg01.'+sd]]; an=P[:,g(L+'Foot')].copy()
    Fs=Rs(L+'Foot'); toe=nrm(P[:,g(L+'ToeBase')]-an)
    # calibrate ground: address ankle height = rest ankle height
    an[:,1]+=H['foot.'+sd][1]-an[addr:addr+40,1].mean()
    an[:,1]=np.maximum(an[:,1],H['foot.'+sd][1])
    if sd=='L': # plant lead foot
        k=np.clip((np.arange(n_f)-(imp+25))/30,0,1)[:,None]; an=an*.35*k+an[addr]*(1-.35*k)
        an[:,1]=H['foot.L'][1]
    kn=P[:,g(L+'Leg')]
    f_a=toe[addr:addr+20].mean(0);f_a[1]=0;f_a=nrm(f_a);f_r=(H['toes.'+sd]-H['foot.'+sd])*[1,0,1]
    base=aim(f_r,np.array([0,1.,0]),f_a,np.array([0,1.,0]))
    if sd=='R':
        dq=np.einsum('nij,kj->nik',Fs,Fs[addr]); ty=an[:,1]+np.einsum('nij,j->ni',dq@base,H['toes.R']-H['foot.R'])[:,1]
        an[:,1]-=gf(ty-H['toes.R'][1],2)
    L1=np.linalg.norm(H['lowerleg01.'+sd]-H['upperleg01.'+sd]);L2=np.linalg.norm(H['foot.'+sd]-H['lowerleg01.'+sd])
    K,C=ik(A,an,L1,L2,kn+(kn-(A+an)/2)*3)
    rp=np.array([0,0,1.]) # knee forward in rest
    pol=nrm(K-(A+C)/2); 
    up=aim(H['lowerleg01.'+sd]-H['upperleg01.'+sd],rp,K-A,pol); lo=aim(H['foot.'+sd]-H['lowerleg01.'+sd],rp,C-K,pol)
    for b,q in (('upperleg01',up),('upperleg02',up),('lowerleg01',lo),('lowerleg02',lo)): O[:,idx[f'{b}.{sd}']]=q
    for b in ('upperleg02','lowerleg01','lowerleg02'): fk(f'{b}.{sd}')
    f_a=toe[addr:addr+20].mean(0);f_a[1]=0;f_a=nrm(f_a);f_r=H['toes.'+sd]-H['foot.'+sd];f_r=f_r*[1,0,1]
    base=aim(f_r,np.array([0,1.,0]),f_a,np.array([0,1.,0]))
    d=np.einsum('nij,kj->nik',Fs,Fs[addr])
    if sd=='L': 
        rv=Ro.from_matrix(d).as_rotvec()*np.array([.0,.25,.0]);d=Ro.from_rotvec(rv).as_matrix()
    ft=d@base; O[:,idx['foot.'+sd]]=ft; fk('foot.'+sd)
    if sd=='R': # keep toe ball on ground when heel lifts
        rel=H['toes.R']-H['foot.R']; ball=X[:,idx['foot.R']]+np.einsum('nij,j->ni',ft,rel)
    O[:,idx['toes.'+sd]]=base if sd=='L' else half(ft,np.tile(base,(n_f,1,1)),.7); fk('toes.'+sd)
print('lowest toe R',X[:,idx['toes.R'],1].min(),X[::25,idx['toes.R'],1].round(3),'rest',H['toes.R'][1]); print('ankleR',X[::25,idx['foot.R'],1].round(3))
# arms ---------------------------------------------------
for sd in 'LR':
    O[:,idx['shoulder01.'+sd]]=O[:,idx['clavicle.'+sd]]; fk('shoulder01.'+sd); fk('upperarm01.'+sd)
SL=X[:,idx['upperarm01.L']];SR=X[:,idx['upperarm01.R']]
extw=1/(1+np.exp((np.arange(n_f)-(imp+16))/3.))[:,None]
G0=None
for PASS in range(4):
    sc=(P[:,g('LeftArm')]+P[:,g('RightArm')])/2; mid=(P[:,g('LeftHand')]+P[:,g('RightHand')])/2
    LA=[np.linalg.norm(H['lowerarm01.L']-H['upperarm01.L']),np.linalg.norm(H['wrist.L']-H['lowerarm01.L'])]
    G0=(SL+SR)/2+(mid-sc)*1.02 if PASS==0 else G0
    if PASS==0: G0=G0-np.array([INX,0,0])*np.maximum(1/(1+np.exp((np.arange(n_f)-(SG+22))/6.)),np.exp(-((np.arange(n_f)-imp)/15.)**2))[:,None]
    G0=gf(G0,2,axis=0)
    t=np.arange(n_f)
    CL=1.02 # butt->head
    dd=np.array([0,0,-1.])  # target
    butt_a=G0[addr:addr+20].mean(0)
    sb=(butt_a[1]+.105-.03)/CL; beta=np.arcsin(min(sb,.93)); (lambda *a:0)('lie deg',np.degrees(beta),'hands y',butt_a[1])
    d0=np.array([np.cos(beta),-np.sin(beta),0]); 
    av=G0-SL; al=np.unwrap(np.arctan2(-(av@dd),av@d0)); al-=al[addr]
    (lambda *a:0)('arm angle',np.degrees(al[::12]).round(0), 'top',top,'imp',imp)
    def key(ks): 
        from scipy.interpolate import PchipInterpolator
        a=np.array(ks,float);return PchipInterpolator(a[:,0],a[:,1])(t)
    start=int(np.argmax(np.abs(al-al[addr])>np.radians(4)));(lambda *a:0)('start',start)
    cock=key([(0,0),(start,0),(start+(top-start)*.35,38),(start+(top-start)*.7,86),(top,100),(top+12,108),(imp-22,102),(imp-12,72),(imp-5,28),(imp,2),(imp+6,-18),(imp+16,-52),(imp+30,-88),(imp+45,-100),(n_f-1,-100)])
    phi=np.degrees(al)*key([(0,0),(start,1),(imp-8,1),(imp-1,.0),(imp+1,.0),(imp+10,1),(n_f-1,1)])+cock
    phi=gf(phi,1.5);(lambda *a:0)('phi',phi[::12].round(0))
    ph=np.radians(phi)[:,None]; D=np.cos(ph)*d0+np.sin(ph)*(-dd)
    # finish: wrap behind back
    k=key([(0,0),(imp+28,0),(imp+62,1),(n_f-1,1)])[:,None]; fin=nrm(np.array([-.55,-.35,.75])); D=nrm(D*(1-k)+fin*k)
    Nn=np.cross(d0,-dd) # plane normal
    FA=nrm(np.cross(np.gradient(D,axis=0)*0+Nn,D)); 
    sgn=np.sign(FA[addr]@dd); FA=FA*sgn
    FA=nrm(FA-np.sum(FA*D,1,keepdims=True)*D)
    sG=.115
    ball=G0[addr]-d0*sG+d0*CL+np.array([0,0,-.02]); ball[1]=.030
    # impact fit
    w=np.exp(-((t-imp)/7.)**2)[:,None]; w2=np.exp(-((t-addr)/200.)**8)[:,None]*(t<start)[:,None]
    for it in range(3):
        hd=G0+D*(CL-sG); e=hd[imp]-ball; G0=G0-w*e*.6; Dn=nrm(ball-(G0[imp]-D[imp]*sG)); D=nrm(D+w*(Dn-D[imp]))
    FA=nrm(FA-np.sum(FA*D,1,keepdims=True)*D)
    (lambda *a:0)('impact err',(G0+D*(CL-sG))[imp]-ball)
    # hands: neutral golf grip, shaft lies diagonally across the fingers
    from scipy.optimize import least_squares
    if PASS==0: hand={};HQ={}
    GR_R={'L':.0128,'R':.0118}
    def segdist(a,b,c,d,n=9):
        t=np.linspace(0,1,n)[:,None];p=a+(b-a)*t-c;return np.linalg.norm(p-(p@d)[:,None]*d,axis=1)
    for sd in ('LR' if PASS==0 else ''):
        k1=np.array([H[f'finger{i}-1.{sd}'] for i in (2,3,4,5)]); wr=H['wrist.'+sd]
        fd=nrm(k1.mean(0)-wr); ac=k1[0]-k1[3]; ac=nrm(ac-(ac@fd)*fd); pn=nrm(np.cross(fd,ac))
        tip=T[f'finger3-3.{sd}']
        if (tip-k1[1]-((tip-k1[1])@fd)*fd)@pn<0: pn=-pn
        r=GR_R[sd]
        axis_=lambda t_:nrm(np.cos(np.radians(t_))*ac+np.sin(np.radians(t_))*fd)
        FR=[.0090,.0080,.0070]
        def finger(i,c,ds):
            J=[H[f'finger{i}-{q}.{sd}'] for q in (1,2,3)]+[T[f'finger{i}-3.{sd}']]; f0=nrm(J[1]-J[0]); up_=np.cross(f0,pn)
            def fw(x):
                S=Ro.from_rotvec(pn*x[3]).as_matrix(); ax=nrm(np.cross(S@f0,pn)); p=J[0];P_=[p];Q=[]
                for q in range(3): Rr=Ro.from_rotvec(ax*x[:q+1].sum()).as_matrix()@S; Q.append(Rr); p=p+Rr@(J[q+1]-J[q]); P_.append(p)
                return P_,Q
            dl=lambda p:np.linalg.norm(p-c-((p-c)@ds)*ds)
            x0=np.radians([48,62,38,0.])
            def cost(x):
                P_,_=fw(x);o=[]
                for q in range(3):
                    m=(P_[q]+P_[q+1])/2;o.append((dl(m)-r-FR[q])*(140 if q else 90));s=segdist(P_[q]*.8+P_[q+1]*.2,P_[q+1],c,ds).min();o.append(min(0,s-r-FR[q]+.0008)*320)
                o.append((dl(P_[3])-r-FR[2])*140); return np.r_[o,(x[:3]-x0[:3])*.30,x[3]*.6,(x[1]-1.5*x[2])*.25]
            s=min((least_squares(cost,np.radians(g_),bounds=(np.radians([-8,8,8,-13]),np.radians([88,98,72,13])),max_nfev=40) for g_ in ([45,60,38,0],[20,48,45,0],[65,40,30,0])),key=lambda q_:q_.cost);return s.cost,s.x,fw(s.x)[1]
        best=(1e9,)
        for tl in ((TILT[0],) if sd=='L' else (TILT[1],)):
            ds=axis_(tl)
            for ap in np.arange(.021,.037,.003):
                for af in np.arange(-.002,.034,.006):
                    cc=k1.mean(0)+pn*ap+fd*af; res=[finger(i,cc,ds) for i in range(2,6)]
                    # shaft must also rest in the palm without cutting through the knuckles
                    pal=min(np.linalg.norm(k-cc-((k-cc)@ds)*ds) for k in k1); t_=sum(q[0] for q in res)+(max(0,r+.0115-pal)*90)**2+((af-(.010 if sd=='L' else .015))*14)**2
                    if t_<best[0]: best=(t_,cc,res,ap,af,ds,tl)
        c=best[1];ds=best[5];pf=nrm(fd-(fd@ds)*ds); hand[sd]=dict(fd=fd,ac=ac,pn=pn,ds=ds,c=c,wr=wr); print(sd,'fit',round(best[0],3),'palm',round(best[3],3),round(best[4],3),'tilt',best[6])
        for i,q in zip(range(2,6),best[2]):
            print(sd,i,'curl',np.degrees(q[1]).round(0),round(q[0],3))
            for k_ in range(3): HQ[f'finger{i}-{k_+1}.{sd}']=q[2][k_]
        J=[H[f'finger1-{q}.{sd}'] for q in (1,2,3)]+[T[f'finger1-3.{sd}']]
        side=nrm(-pf*.55+pn*.84); reach=.050 if sd=='L' else .046
        tgt=c+ds*reach+side*(r+.0085); mid=c+ds*(reach-.030)+side*(r+.0105)
        def chain(x):
            Rr=np.eye(3);p=J[0];P_=[p];Qs=[]
            for q in range(3):
                Rr=Rr@Ro.from_rotvec(x[q*3:q*3+3]).as_matrix();p=p+Rr@(J[q+1]-J[q]);P_.append(p);Qs.append(Rr)
            return P_,Qs
        def cost(x):
            P_,Qs=chain(x);pen=[max(0,r+.0095-segdist(P_[q],P_[q+1],c,ds).min())*60 for q in (1,2)]
            return np.r_[(P_[3]-tgt)*55,(P_[2]-mid)*28,pen,x[:3]*.09,x[3:6]*.12,x[6:9]*.12]
        s_=least_squares(cost,np.zeros(9)+1e-3);P_,Qs=chain(s_.x);print(sd,'thumb err mm',np.linalg.norm(P_[3]-tgt)*1e3,np.degrees(s_.x).round(0))
        for q in range(3): HQ[f'finger1-{q+1}.{sd}']=Qs[q]
    RH={}
    along={'L':sG-.050,'R':sG+.026}
    TOPV=nrm(np.cross(D,FA)); TOPV=TOPV*np.sign(TOPV[addr][1])
    wt={}
    def handpos(G):
        for sd in 'LR':
            h=hand[sd]; b=np.radians(ROLL[0] if sd=='L' else ROLL[1])
            tgtn=(-FA if sd=='L' else FA)*np.cos(b)-TOPV*np.sin(b)
            Rr=frame(D,tgtn)@frame(h['ds'],h['pn']).T; RH[sd]=Rr
            pt=G+D*(along[sd]-sG); wt[sd]=pt-np.einsum('nij,j->ni',Rr,h['c']-h['wr'])
    Lmax=sum(LA)*.997
    for it in range(25):
        handpos(G0);corr=np.zeros_like(G0)
        for sd,Sx in(('L',SL),('R',SR)):
            v=wt[sd]-Sx;d=np.linalg.norm(v,axis=1,keepdims=True);corr-=v/d*np.maximum(d-Lmax,0)
            if sd=='L': corr+=v/d*np.maximum(sum(LA)*.965-d,0)*extw*.7
        G0=G0+gf(corr,1.5,axis=0)*.8
    handpos(G0)

print('phi',phi[::12].round(0),'lie',np.degrees(beta),'gripY',G0[addr])
# club/forearm rotation through the swing: keep the lead wrist flat and the trail wrist inside its range
def rotD(th): c_,s_=np.cos(th)[:,None],np.sin(th)[:,None];return FA0*c_+np.cross(D,FA0)*s_
FA0=FA.copy();TOP0=TOPV.copy();G1=G0.copy();grid=np.radians(np.arange(-130,131,5.))
def reach_fix(n):
    global G0
    for it in range(n):
        handpos(G0);corr=np.zeros_like(G0)
        for sd,Sx in(('L',SL),('R',SR)):
            v=wt[sd]-Sx;d_=np.linalg.norm(v,axis=1,keepdims=True);corr-=v/d_*np.maximum(d_-Lmax,0)
        G0=G0+gf(corr,1.5,axis=0)*.8
    handpos(G0)
def bends():
    o=[]
    for sd,L,Sx in(('L','Left',SL),('R','Right',SR)):
        el=P[:,g(L+'ForeArm')]-P[:,g(L+'Arm')]+Sx+np.array([-.10,-.35,0])+(np.array([.05,-.55,0]) if sd=='R' else 0)*np.exp(-((np.arange(n_f)-top)/40.)**2)[:,None]
        E_,C_=ik(Sx,wt[sd],LA[0],LA[1],gf(el,3,axis=0));o.append(np.degrees(np.arccos(np.clip(np.sum(nrm(C_-E_)*(RH[sd]@hand[sd]['fd']),1),-1,1))))
    return o
for rnd in range(2):
    cst=[]
    for th in grid:
        FA=rotD(np.full(n_f,th));TOPV=nrm(np.cross(D,FA))*np.sign(np.sum(np.cross(D,FA)*(TOP0*np.cos(th)+0),1,keepdims=True)) if False else None
        TOPV=TOP0*np.cos(th)+np.cross(D,TOP0)*np.sin(th);handpos(G0);bl,br=bends();cst.append((np.maximum(bl-20,0)/22)**2+(np.maximum(br-45,0)/26)**2+(np.degrees(th)/110)**2*.4)
    cst=np.array(cst).T;ng=len(grid);ph0=ng//2
    fixd=np.zeros(n_f);tt_=np.arange(n_f);fixd[(tt_<start)|(np.abs(tt_-imp)<=2)]=1
    cst[fixd>0]+=1e4*(np.arange(ng)!=ph0);W_=.55*(np.arange(ng)[:,None]-np.arange(ng)[None])**2
    acc=cst[0].copy();bk=[]
    for t_ in range(1,n_f): m_=acc[None]+W_;bk.append(m_.argmin(1));acc=m_.min(1)+cst[t_]
    k_=int(acc.argmin());pa_=[k_]
    for b_ in bk[::-1]: k_=int(b_[k_]);pa_.append(k_)
    th=gf(grid[np.array(pa_[::-1])],3.);th=np.where(fixd>0,th*0,th);th=gf(th,1.2)
    FA=rotD(th);TOPV=TOP0*np.cos(th)[:,None]+np.cross(D,TOP0)*np.sin(th)[:,None];reach_fix(12)
print('roll',np.degrees(th)[::12].round(0))
for sd,Sx in(('L',SL),('R',SR)): print(sd,'reach',(np.linalg.norm(wt[sd]-Sx,axis=1)[::20]/sum(LA)).round(2))
for sd,L,Sx in(('L','Left',SL),('R','Right',SR)):
    el=P[:,g(L+'ForeArm')]-P[:,g(L+'Arm')]+Sx
    # natural elbow hint: down & toward body
    E,C=ik(Sx,wt[sd],LA[0],LA[1],gf(el+np.array([-.10,-.35,0])+ (np.array([.05,-.55,.0]) if sd=='R' else 0)*np.exp(-((np.arange(n_f)-top)/40.)**2)[:,None],3,axis=0))
    ua=H['lowerarm01.'+sd]-H['upperarm01.'+sd];la=H['wrist.'+sd]-H['lowerarm01.'+sd]
    m=(H['upperarm01.'+sd]+H['wrist.'+sd])/2; rp=nrm(H['lowerarm01.'+sd]-m)
    pol=nrm(E-(Sx+C)/2)
    U=aim(ua,rp,E-Sx,pol);Lo=aim(la,rp,C-E,pol)
    # forearm twist from hand
    ax=nrm(C-E);h=hand[sd];pr=h['pn']-(h['pn']@nrm(la))*nrm(la)
    a=np.einsum('nij,j->ni',Lo,nrm(pr)); b=np.einsum('nij,j->ni',RH[sd],h['pn']); b=nrm(b-np.sum(b*ax,1,keepdims=True)*ax)
    tw=np.unwrap(np.arctan2(np.sum(np.cross(a,b)*ax,1),np.sum(a*b,1)));tw=gf(tw,2); tw-=2*np.pi*np.round(tw[addr:].mean()/(2*np.pi)); print(sd,'twist',np.degrees(tw[::20]).round(0))
    tr=lambda q,f:Ro.from_rotvec(ax*(tw*f)[:,None]).as_matrix()@q
    for bb,q in(('upperarm01',U),('upperarm02',U),('lowerarm01',tr(Lo,.3)),('lowerarm02',tr(Lo,.75)),('wrist',RH[sd])): O[:,idx[f'{bb}.{sd}']]=q
    for bb in('upperarm02','lowerarm01','lowerarm02','wrist'): fk(f'{bb}.{sd}')
    # fingers
    for i in range(1,6):
        for kk in (1,2,3): b_=f'finger{i}-{kk}.{sd}'; O[:,idx[b_]]=RH[sd]@HQ[b_]; fk(b_)
for sd in 'LR':
    fa=nrm(wt[sd]-X[:,idx['lowerarm01.'+sd]]);hf=RH[sd]@hand[sd]['fd'];print('BEND',sd,np.degrees(np.arccos(np.clip(np.sum(fa*hf,1),-1,1)))[[addr,(start+top)//2,top,(top+imp)//2,imp,imp+20]].round(0))
butt=G0-D*sG
print('butt addr',butt[addr],'head addr',(butt+D*CL)[addr],'ball',ball,'head imp',(butt+D*CL)[imp])
# overshoot guards & export
pickle.dump(dict(V=V,VT=VT,F=F,FT=FT,G=G,N=N,keep=keep,par=par,H=H,T=T,wm=wm,O=O,X=X,D=D,FA=FA,butt=butt,ball=ball,addr=addr,start=start,top=top,imp=imp,CL=CL,hand=hand),open('rt.pkl','wb'))
