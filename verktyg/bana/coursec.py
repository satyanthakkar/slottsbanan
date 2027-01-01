import numpy as np,cv2,json,zlib,pickle
from trace import *
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import spsolve
X0,X1,Z0,Z1=-870.4,1230.4,-640,1040;SX,SZ=4096,3276;PXM=(X1-X0)/SX
st=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
def spl(p,n=10):
    p=np.array(p);o=[]
    for i in range(len(p)):
        a,b,c,d=p[i-1],p[i],p[(i+1)%len(p)],p[(i+2)%len(p)]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
def osp(p,n=10):
    p=np.array([p[0]]+list(p)+[p[-1]],float);o=[]
    for i in range(1,len(p)-2):
        a,b,c,d=p[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-2]])
px=lambda p:(np.asarray(p,float)-[X0,Z0])/PXM
def sdf(polys,blur=0):
    m=np.zeros((SZ*2,SX*2),np.uint8)
    for p in polys: cv2.fillPoly(m,[np.round(px(p)*32).astype(np.int32)],255,cv2.LINE_8,4)
    d=cv2.distanceTransform(m,cv2.DIST_L2,5)-cv2.distanceTransform(255-m,cv2.DIST_L2,5)
    d=cv2.resize(d,(SX,SZ),interpolation=cv2.INTER_AREA)/2*PXM
    return cv2.GaussianBlur(d,(0,0),blur) if blur else d
def lines(l):
    o=np.full((SZ,SX),-99.,np.float32)
    for w,p in l:
        m=np.full((SZ,SX),255,np.uint8);cv2.polylines(m,[np.round(px(osp(p))*16).astype(np.int32)],False,0,1,cv2.LINE_8,4);o=np.maximum(o,w/2+.2-cv2.distanceTransform(m,cv2.DIST_L2,5)*PXM)
    return cv2.GaussianBlur(o,(0,0),2)
fw=sdf([spl(p) for p in list(FW.values())+XFW],2);gr=sdf([spl(GREEN[k]) for k in GREEN]+[spl(p) for p in XGR],1.5)
bk=[b for i,b in enumerate(pickle.load(open('bunk.pkl','rb'))) if not any(np.hypot(*(np.mean(b,0)-np.mean(q,0)))<15 for q in BKA)]+BKA
circ=lambda x,z,a,b,r:[(x+a*np.cos(t)*np.cos(r)-b*np.sin(t)*np.sin(r),z+a*np.cos(t)*np.sin(r)+b*np.sin(t)*np.cos(r)) for t in np.linspace(0,6.28,20,endpoint=False)]
bk+=[circ(198,221,3.4,2.6,0),circ(-304,-64,5,9,.2)]
bun=sdf(bk,2.2)+.25
TL={1:[327,376,433,463,502],2:[88,102,131,145,145],3:[264,300,339,393,397],4:[237,290,300,335,340],5:[362,453,459,476,482],6:[202,221,250,274,302],7:[254,295,345,387,392],8:[80,113,127,136,155],9:[254,281,305,351,400],10:[229,291,323,381,381],11:[352,391,421,454,506],12:[71,102,128,156,180],13:[303,330,360,392,444],14:[220,255,290,313,387],15:[242,282,333,345,350],16:[75,107,113,129,142],17:[268,313,362,367,389],18:[358,393,444,477,523],
19:[271,312,326,374],20:[407,407,463,482],21:[259,308,318,336],22:[140,148,158,168],23:[432,436,505,543],24:[116,126,141,162],25:[311,311,359,377],26:[369,425,460,489],27:[240,340,350,427]}
TC={};NEW={}
for k in TEE:
    pin=np.array(px2w(k,[P[k][0]])[0]);am=np.array(AIM[k]) if k in AIM else None;w0=np.array(px2w(k,[P[k][-1]])[0])
    pl=lambda q:np.hypot(*(am-q))+np.hypot(*(pin-am)) if am is not None and np.hypot(*(am-q))>30 and np.hypot(*(q-pin))>np.hypot(*(am-pin)) else np.hypot(*(pin-q))
    ph=[np.array(t,float) for t in TEE[k]];red=ph[0];way=sorted(ph+([w0] if min(np.hypot(*(w0-t)) for t in ph)>9 else []),key=pl);way=[t for t in way if pl(t)>=pl(red)-1e-6]
    d=way[-1]-(am if am is not None and len(way)>1 else pin);d/=np.hypot(*d);way.append(way[-1]+d*80);dense_=np.array([a+(b-a)*u for a,b in zip(way[:-1],way[1:]) for u in np.linspace(0,1,120,endpoint=False)]);L=np.array([pl(q) for q in dense_]);out=[red.tolist()];NEW[k]=[]
    for l in TL[k][1:]:
        q=dense_[np.argmin(np.abs(L-l))];c=min(ph+NEW[k],key=lambda t:np.hypot(*(t-q)))
        if np.hypot(*(c-q))<9: q=c
        else: NEW[k].append(q)
        out.append([float(q[0]),float(q[1])])
    TC[k]=out;print(k,[round(float(pl(np.array(q))-l)) for q,l in zip(out,TL[k])],'new',len(NEW[k]))
for k in TEE: TEE[k]=list(TEE[k])+[tuple(q) for q in NEW[k]]
tq=[]
for k in TEE:
    pin=np.mean(GREEN[k],0);a=np.array(AIM.get(k,pin))
    for i,t in enumerate(TEE[k]):
        t=np.array(t,float);d=(a if np.hypot(*(a-t))>30 else pin)-t;d/=np.hypot(*d);n=np.array([-d[1],d[0]]);L,Wd=(5.2,4.2) if i<3 or i>=len(TEE[k])-len(NEW[k]) else (6.5,4.4);tq.append((k,i,t,[t+d*L*u+n*Wd*v for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]))
tee=sdf([q[3] for q in tq]);wat=sdf([spl(p) for p in WAT.values()],1.5)
pth=np.maximum(lines(PATH),sdf([spl(p) for p in WASTE],4));asph=lines([(7.4,ASPH)]);ditch=lines([(2.4,d) for d in DITCH]);field=sdf([np.array(p) for p in FIELD],4)
forest=sdf([np.array(p) for p,_ in FOREST])
# corridors
cor=[]
for k in TEE:
    t=np.array(TEE[k][0]);pin=np.mean(GREEN[k],0);cor.append((30,[tuple(t)]+([tuple(AIM[k])] if k in AIM else [])+[tuple(pin)]))
    cor.append((15,[tuple(np.mean(TEE[k],0)+(np.array(TEE[k][-1])-np.mean(TEE[k],0))),tuple(t)]))
cor=lines(cor)
clear=np.maximum.reduce([fw+9,gr+11,tee+5,pth+1.6,wat+3.5,asph+5,cor,bun+5,field+1]);forest=np.minimum(forest,-clear);forest=cv2.GaussianBlur(forest,(0,0),3)
# ------------------------------------------------ heights from the printed elevation profiles
prof={}
for k in P:
    I=cv2.imread(f'h{k}.png' if k<19 else f'ang{k-18}.png').astype(int)[436:532,86:393];g=(I[...,1]-I[...,2]>45)&(I[...,1]-I[...,0]>10)&(I[...,1]<175)
    ys=[];xs=[]
    for x in range(307):
        y=np.nonzero(g[:,x])[0]
        if len(y): ys.append(y[:3].mean() if len(y)<12 else y[0]+1);xs.append(x)
    xs=np.array(xs,float);ys=np.array(ys);ys=np.interp(np.arange(307),xs,ys);ys=cv2.GaussianBlur(ys.astype(np.float32).reshape(1,-1),(0,0),3)[0];ys=ys[5:302];prof[k]=-(ys-ys[0])
lab={1:6,2:3,3:-7,4:4,5:5,6:-2,7:-5,8:-5,9:-4,10:0,11:4,12:0,13:-2,14:-3,15:-7,16:0,17:-4,18:-7,19:0,20:5,21:7,22:3,23:-8,24:0,25:-1,26:-10,27:-2}
e=np.array([prof[k][-1] for k in P]);l=np.array([lab[k] for k in P]);s=(e@e)/(e@l);print('px/m',s,{k:round(prof[k][-1]/s,1) for k in P})
GS=8;nx,nz=int((X1-X0)/GS)+2,int((Z1-Z0)/GS)+2;N=nx*nz
r_,c_,v_,b_=[],[],[],[];eq=0
def add(cs,vs,rhs,w):
    global eq
    for c,v in zip(cs,vs): r_.append(eq);c_.append(c);v_.append(v*w)
    b_.append(rhs*w);eq+=1
def bil(p):
    u,v=(p[0]-X0)/GS,(p[1]-Z0)/GS;i,j=int(u),int(v);a,b=u-i,v-j;q=j*nx+i;return [q,q+1,q+nx,q+nx+1],[(1-a)*(1-b),a*(1-b),(1-a)*b,a*b]
for k in P:
    W=np.array(px2w(k,P[k]));sg=np.r_[0,np.cumsum(np.hypot(*np.diff(W,axis=0).T))];n=int(sg[-1]/8);h0=None
    base=N+list(P).index(k)
    for i in range(n+1):
        t=i/n;p=[np.interp(t*sg[-1],sg,W[:,j]) for j in(0,1)];cs,vs=bil(p);add(cs+[base],vs+[-1],float(np.interp(t*296,np.arange(297),prof[k]))/s,1.)
j,i=np.mgrid[0:nz,1:nx-1];q=(j*nx+i).ravel()
def bulk(cols,co,w):
    global eq
    n=len(cols[0]);
    for c,v in zip(cols,co): r_.append(np.arange(eq,eq+n));c_.append(c);v_.append(np.full(n,v*w))
    b_.append(np.zeros(n));eq+=n
R1=[];
import itertools
rows=[np.array(r_)];cols=[np.array(c_)];vals=[np.array(v_)];bs=[np.array(b_)];r_,c_,v_,b_=[],[],[],[]
bulk([q-1,q,q+1],[1,-2,1],.35);j,i=np.mgrid[1:nz-1,0:nx];q=(j*nx+i).ravel();bulk([q-nx,q,q+nx],[1,-2,1],.35);j,i=np.mgrid[0:nz,0:nx-1];q=(j*nx+i).ravel();bulk([q,q+1],[-1,1],.02);j,i=np.mgrid[0:nz-1,0:nx];q=(j*nx+i).ravel();bulk([q,q+nx],[-1,1],.02)
# level ponds
gx=X0+np.arange(nx)*GS;gz=Z0+np.arange(nz)*GS
for nm,p in WAT.items():
    ins=[jj*nx+ii for jj in range(nz) for ii in range(nx) if cv2.pointPolygonTest(np.float32(p).reshape(-1,1,2),(float(gx[ii]),float(gz[jj])),True)>-5]
    if len(ins)>1: ins=np.array(ins);bulk([ins[:-1],ins[1:]],[-1,1],1.2)
rows+=r_;cols+=c_;vals+=v_;bs+=b_
rows.append(np.array([eq]));cols.append(np.array([0]));vals.append(np.array([1e-3]));bs.append(np.array([0.]));eq+=1
A=coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(eq,N+27)).tocsr();b=np.concatenate(bs)
x=spsolve((A.T@A+diags(np.full(N+27,1e-9))).tocsc(),A.T@b);H8=x[:N].reshape(nz,nx);H8-=np.median(H8)
print('height range',H8.min(),H8.max(),'profile rms',np.sqrt(np.mean((A@x-b)[:sum(1 for _ in rows[0])//5]**2)))
HW,HH=2101,1681;XX,ZZ=np.meshgrid(X0+(np.arange(HW)+.5)*(X1-X0)/HW,Z0+(np.arange(HH)+.5)*(Z1-Z0)/HH)
h=cv2.remap(H8.astype(np.float32),((XX-X0)/GS).astype(np.float32),((ZZ-Z0)/GS).astype(np.float32),cv2.INTER_CUBIC);h=cv2.GaussianBlur(h,(0,0),7)
dn=lambda a:cv2.resize(a.astype(np.float32),(HW,HH),interpolation=cv2.INTER_AREA)
Fw,Gr,Bn,Te,Wa,Pa,As,Di,Fo,Fi=map(dn,(fw,gr,bun,tee,wat,pth,asph,ditch,forest,field))
def ns(sc,seed,amp):
    r=np.random.default_rng(seed).standard_normal((int(1680/sc)+3,int(2101/sc)+3)).astype(np.float32);return cv2.resize(r,(HW,HH),interpolation=cv2.INTER_CUBIC)*amp
u=ns(60,1,.32)+ns(26,2,.20)+ns(11,3,.06);u+=st(0,25,Fo)*(ns(45,8,.9)+ns(18,9,.4)+.5)
sm=np.clip(1-st(-3,2,Gr)*.85-st(-4,1,Te)*.95-st(-2,0,Pa)*.5-st(-4,0,As)*.9-st(-6,0,Fi)*.7,0,1);h=h+u*sm
WL={}
for nm,p in WAT.items():
    m=np.zeros((HH,HW),np.uint8);cv2.fillPoly(m,[np.int32(np.c_[(np.array(p)[:,0]-X0),(np.array(p)[:,1]-Z0)])],1);dst=cv2.distanceTransform(1-m,cv2.DIST_L2,5);ring=(dst>1)&(dst<9);lv=float(np.percentile(h[ring],25))-.75;WL[nm]=lv
    fl=np.where(dst<9,lv-.15+.095*dst,lv+.70);h=np.where((dst>.5)&(dst<70),np.maximum(h,fl*(1-st(45,70,dst))+h*st(45,70,dst)),h)
    near=(dst<14);B=st(-9,.5,Wa)*near;h=h*(1-B)+(lv-.12)*B;h=np.where((Wa>0)&near,lv-.12-np.minimum(Wa*.35,1.7),h)
h-=.75*st(-2.2,.6,Di)*(Wa<-3)
for k,i,t,p in tq:
    dd=np.full(h.shape,-99.,np.float32);x0,z0=int(t[0]-X0)-20,int(t[1]-Z0)-20;sl=np.s_[max(z0,0):z0+40,max(x0,0):x0+40]
    m=np.zeros(h.shape,np.uint8);cv2.fillPoly(m,[np.int32((np.array(p)-[X0,Z0])*16)],1,cv2.LINE_8,4);d=cv2.distanceTransform(m,cv2.DIST_L2,5)-cv2.distanceTransform(1-m,cv2.DIST_L2,5)
    lv=float(h[sl][d[sl]>-1].mean())+.22;w=st(-3.2,.3,d);h=h*(1-w)+lv*w
BY,_=bays();m=np.full(h.shape,255,np.uint8);cv2.polylines(m,[np.int32((np.array(ARC)-[X0,Z0])*16)],False,0,1,cv2.LINE_8,4);d=cv2.distanceTransform(m,cv2.DIST_L2,5);lv=float(h[d<3].mean())+.35;w=1-st(5,15,d);h=h*(1-w)+lv*w;print('range',lv,h[int(900-Z0),int(40-X0)])
PIN={}
for k in GREEN:
    pin=np.array(px2w(k,[P[k][0]])[0]);PIN[k]=pin.tolist();c=np.mean(GREEN[k],0)
    f=FALL[k];pct=min(f[0]*.5,3.)/100;W=px2w(k,[(0,0),(f[1]*100,f[2]*100)]);d=W[1]-W[0];d/=np.hypot(*d)
    m=np.zeros(h.shape,np.uint8);cv2.fillPoly(m,[np.int32((spl(GREEN[k])-[X0,Z0])*16)],1,cv2.LINE_8,4);D=cv2.distanceTransform(m,cv2.DIST_L2,5)-cv2.distanceTransform(1-m,cv2.DIST_L2,5)
    lv=float(h[D>0].mean())+.25;rng=np.random.default_rng(k);a,b_2=rng.uniform(0,6.28,2)
    g=lv-((XX-c[0])*d[0]+(ZZ-c[1])*d[1])*pct+.05*np.sin((XX*np.cos(a)+ZZ*np.sin(a))*.27+b_2)+.035*np.sin((XX*np.sin(a)-ZZ*np.cos(a))*.35+a)
    w=st(-7,1.2,D);h=h*(1-w)+g*w
w=st(-1.8,.2,np.maximum(Pa,As))*(Te<-1)*(Gr<-1)*(Wa<-2.5);hb=cv2.GaussianBlur(h.astype(np.float32),(0,0),5);h=h*(1-w)+(hb-.03)*w
w=st(-2.8,-.2,Bn);bh=cv2.GaussianBlur(h.astype(np.float32),(0,0),4);h=h*(1-w)+bh*w;h=h+.32*st(-2.8,-.1,Bn)*(1-st(-.2,1.7,Bn))-.82*st(-.1,1.9,Bn)
h=np.where(st(-3,-1,Gr)>.5,h,cv2.GaussianBlur(h.astype(np.float32),(0,0),.7));print('h',h.min(),h.max(),WL)
HS=1000;Hi=np.round(h*HS).astype(np.int32);d=np.diff(np.diff(Hi,axis=1,prepend=0),axis=0,prepend=0).astype(np.int16);by=d.tobytes();a=np.frombuffer(by,np.uint8);by=a[0::2].tobytes()+a[1::2].tobytes()
c=zlib.compress(by,9);open('height.zz','wb').write(c);print('height bytes',len(c))
e8=lambda d,r:np.clip(np.round(d/r*127+128),0,255).astype(np.uint8)
cv2.imwrite('mapA.png',np.dstack([e8(bun,6),e8(gr,12),e8(fw,12)]));cv2.imwrite('mapB.png',np.dstack([e8(np.maximum(pth,asph),6),e8(tee,12),e8(wat,12)]))
S2=lambda a:cv2.resize(a.astype(np.float32),(SX//2,SZ//2),interpolation=cv2.INTER_AREA);cv2.imwrite('mapC.png',np.dstack([e8(S2(asph),12),e8(S2(forest),24),e8(S2(field),24)]))
# trees
rng=np.random.default_rng(7);TR=[];f1=dn(forest)
at=lambda a,x,z:a[int(np.clip(z-Z0,0,HH-1)),int(np.clip(x-X0,0,HW-1))]
cell={};COR=dn(cor)
def far(x,z,d):
    i,j=int(x//12),int(z//12)
    return all((x-a)**2+(z-b)**2>=d*d for ii in(i-1,i,i+1) for jj in(j-1,j,j+1) for a,b in cell.get((ii,jj),()))
def tr(x,z,k,s): TR.append((x,z,k,s));cell.setdefault((int(x//12),int(z//12)),[]).append((x,z))
for x,z in OAK: tr(x,z,int(rng.choice([0,2,1])),rng.uniform(.7,1.05))
for x,z in ALLE: tr(x,z,int(rng.choice([0,2,1,1])),rng.uniform(.6,.95))
for x,z in ISL: tr(x,z,3,rng.uniform(.32,.55))
for p,den in FOREST:
    p=np.float32(p);A_=cv2.contourArea(p);n=int(A_/28)
    for q in rng.uniform(p.min(0),p.max(0),(int(n*np.prod(p.max(0)-p.min(0))/A_),2)):
        if not(X0+2<q[0]<X1-2 and Z0+2<q[1]<Z1-2) or cv2.pointPolygonTest(p.reshape(-1,1,2),(float(q[0]),float(q[1])),False)<0: continue
        f=at(f1,*q)
        if f<1: continue
        d=(5.2 if f<14 else 7.5 if f<30 else 11)/den**.5
        if d<=12 and far(*q,d) or d>12 and far(*q,12) and rng.random()<.5: tr(q[0],q[1],int(rng.choice([4,4,4,1,2,0] if f>8 else [4,4,1,2,2,0,3])),rng.uniform(.68,1.28))
# scattered shrubs in rough
for q in rng.uniform([X0+20,Z0+20],[X1-20,Z1-20],(9000,2)):
    if at(Fw,*q)<-14 and at(Gr,*q)<-16 and at(Te,*q)<-11 and at(Pa,*q)<-4 and at(As,*q)<-8 and at(Wa,*q)<-5 and at(Fi,*q)<-3 and at(COR,*q)<-6 and at(Bn,*q)<-6 and far(*q,12) and rng.random()<.13: tr(q[0],q[1],int(rng.choice([3,3,3,1,0])),rng.uniform(.5,.9)) if True else 0
T_=np.array(TR);print('trees',len(TR),[int((T_[:,2]==k).sum()) for k in range(5)])
tb=np.c_[np.round(T_[:,0]*26),np.round(T_[:,1]*26),T_[:,2]*1000+np.round(T_[:,3]*100)].astype(np.int16);open('trees.zz','wb').write(zlib.compress(tb.tobytes(),9))
holes=[]
IDX=[7,15,17,11,3,13,9,5,1,14,4,12,2,10,18,16,8,6]+[11,5,9,17,1,15,3,13,7];PAR=[5,3,4,4,5,4,4,3,4,4,5,3,4,4,4,3,4,5]+[4,5,4,3,5,3,4,5,4]
for k in range(1,28): holes.append(dict(n=k,par=PAR[k-1],i=IDX[k-1],len=RED[k],tee=np.round(TEE[k][0],2).tolist(),T=np.round(TC[k],2).tolist(),pin=np.round(PIN[k],2).tolist(),aim=np.round(AIM[k],1).tolist() if k in AIM else None,g=np.round(GREEN[k],1).tolist()))
sun=np.array([-.445,.671,.593]);sun/=np.linalg.norm(sun)
wl=[dict(l=round(WL[k],3),b=np.round([*np.min(p,0),*np.max(p,0)],1).tolist()) for k,p in WAT.items()]
TG=[[t[0],round(t[1],2),round(t[2],2)] for t in TGT]
json.dump(dict(range=dict(bays=BY,tg=TG),b=[X0,X1,Z0,Z1],hw=HW,hh=HH,hs=HS,mw=SX,mh=SZ,sun=sun.tolist(),holes=holes,water=wl,tees=[[k,i,round(q[0],1),round(q[1],1)] for k in TC for i,q in enumerate(TC[k])]),open('course.json','w'))
v=np.zeros((HH,HW,3),np.float32);v[:]=(60,130,120);v[Fi>0]=(60,120,110);v[Fo>0]=(30,70,40);v[Fw>0]=(50,170,80);v[Gr>0]=(90,230,140);v[Te>0]=(80,220,80);v[Bn>0]=(180,225,240);v[Wa>0]=(130,90,50);v[Pa>0]=(160,170,175);v[As>0]=(80,80,80)
gy,gx_=np.gradient(h);v*=np.clip(1+(gx_*.6-gy*.5)[...,None]*4,.4,1.6)
v=np.clip(v,0,255).astype(np.uint8)
for x,z,k,s_ in TR: cv2.circle(v,(int(x-X0),int(z-Z0)),2,(20,60,25),-1)
for q in holes:
    a=[q['tee']]+([q['aim']] if q['aim'] else [])+[q['pin']];cv2.polylines(v,[np.int32(np.array(a)-[X0,Z0])],False,(255,255,255),1);cv2.putText(v,str(q['n']),(int(q['tee'][0]-X0),int(q['tee'][1]-Z0)),0,.9,(0,255,255),2)
cv2.imwrite('a.jpg',v)

# baked tree shadows, multiplied light 0..1
HT=[13,14,15,4.6,17];RD=[6.2,4.2,5.6,2.4,3.0];q=(X1-X0)/2048;sh=np.zeros((SZ//2,SX//2),np.float32);kx,kz=-sun[0]/sun[1],-sun[2]/sun[1]
for x,z,k,s_ in TR:
    H0,rr=HT[k]*s_,RD[k]*s_
    lay=np.zeros((1,1))
    for f in (.35,.5,.65,.8,.95):
        r=rr*(1-abs(f-.55)*1.1) if k!=4 else rr*(1.35-f);cx,cz=x+kx*H0*f,z+kz*H0*f
        i0,i1,j0,j1=[int(t) for t in((cx-r-X0)/q-1,(cx+r-X0)/q+2,(cz-r-Z0)/q-1,(cz+r-Z0)/q+2)];i0=max(i0,0);j0=max(j0,0);i1=min(i1,SX//2);j1=min(j1,SZ//2)
        if i1<=i0 or j1<=j0: continue
        a,b=np.meshgrid(X0+(np.arange(i0,i1)+.5)*q-cx,Z0+(np.arange(j0,j1)+.5)*q-cz);d=1-np.sqrt(a*a+b*b)/r
        sh[j0:j1,i0:i1]=np.maximum(sh[j0:j1,i0:i1],np.clip(d*3,0,1))
n=np.random.default_rng(3).random(sh.shape).astype(np.float32);n=cv2.GaussianBlur(n,(0,0),1.1);n=(n-n.mean())/n.std()
sh=sh*np.clip(.86+.16*n,0,1);cv2.imwrite('shadow.png',np.round((1-cv2.GaussianBlur(sh,(0,0),.6))*31).astype(np.uint8)*8)
