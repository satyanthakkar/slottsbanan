import cv2,numpy as np,glob,itertools,pickle
from scipy.optimize import least_squares
D=glob.glob('/tmp/claude-tool-results/*/')[0]
M={2:('rf7qn8','mahzko'),1:('qisk6m','rwm318'),3:('fg0637','yb7q3x'),4:('u1zk9m','nrsv7t'),5:('ep7ou5','glagwn'),6:('vlfzfv','j5pvum'),7:('ojfp2f','xb21yw'),8:('o1w7ju','ufq3dl'),9:('fle4ck','y80z4m'),10:('vflv4h','zuhmzv'),11:('z0mj9k','6knw5u'),12:('1in0x9','qk99uz'),13:('z44pwh','vj5syy'),14:('rxhyr1','ffny0h'),15:('luc1yi','9tzrxk'),16:('etq16h','g88c53'),17:('whmc08','8cmiqx'),18:('yvhfgy','398gq0')}
im={}
for h,(a,b) in M.items():
    A,B=[cv2.imread(glob.glob(D+f'*-{q}-*')[0]) for q in(a,b)]
    # seam: find vertical offset
    im[h]=np.vstack([A[:996],B]);cv2.imwrite(f'h{h}.png',im[h])
def mask(h):
    I=im[h];m=np.full(I.shape[:2],255,np.uint8);m[:,:6]=0;m[:,-6:]=0;m[:1020,30:450]=0;cv2.circle(m,(967,237),205,0,-1);m[460:518,765:1170]=0;m[996+840:,:]=0
    g=I.astype(int);w=((g.min(2)>225)).astype(np.uint8);w=cv2.dilate(w,np.ones((9,9)));m[w>0]=0
    y=((g[...,2]>200)&(g[...,1]>150)&(g[...,0]<130)).astype(np.uint8);m[cv2.dilate(y,np.ones((11,11)))>0]=0
    d=(np.abs(g-np.array([28,35,18])).max(2)<14).astype(np.uint8);d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((21,21)));m[cv2.dilate(d,np.ones((25,25)))>0]=0
    return m
S=cv2.SIFT_create(9000,contrastThreshold=.012);cl=cv2.createCLAHE(3,(12,12));KP={}
for h in im:
    g=cl.apply(cv2.cvtColor(im[h],cv2.COLOR_BGR2GRAY));k,d=S.detectAndCompute(g,mask(h));KP[h]=(np.array([q.pt for q in k]),np.sqrt(d/(d.sum(1,keepdims=True)+1e-6)))
ed=[];bf=cv2.BFMatcher()
for a,b in itertools.combinations(sorted(im),2):
    m=[x[0] for x in bf.knnMatch(KP[a][1],KP[b][1],k=2) if x[0].distance<.8*x[1].distance]
    if len(m)<12: continue
    p=KP[a][0][[x.queryIdx for x in m]];q=KP[b][0][[x.trainIdx for x in m]]
    T,inl=cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=4,maxIters=20000,confidence=.9999)
    if T is None: continue
    i=inl[:,0]>0
    if i.sum()>=14: 
        ii=np.nonzero(i)[0]; ii=ii[np.random.default_rng(0).permutation(len(ii))[:150]]
        ed.append((a,b,p[ii],q[ii],T,i.sum()));print(a,b,i.sum(),'s %.3f r %.1f'%(np.hypot(T[0,0],T[1,0]),np.degrees(np.arctan2(T[1,0],T[0,0]))))
# global: X = [a -b;b a]x + t  per hole ; init by BFS
from collections import deque
Tm={1:np.array([1.,0,0,0])};dq=deque([1])
def mat(v): return np.array([[v[0],-v[1],v[2]],[v[1],v[0],v[3]],[0,0,1.]])
eds=sorted(ed,key=lambda e:-e[5])
while len(Tm)<18:
    c=[e for e in eds if (e[0] in Tm)!=(e[1] in Tm)]
    if not c: print('UNCONNECTED',set(im)-set(Tm));break
    e=c[0];T=np.vstack([e[4],[0,0,1]])
    if e[0] in Tm: n=mat(Tm[e[0]])@np.linalg.inv(T);k=e[1]
    else: n=mat(Tm[e[1]])@T;k=e[0]
    Tm[k]=np.array([n[0,0],n[1,0],n[0,2],n[1,2]]);print('add',k,'via',e[0],e[1],e[5])
ks=[k for k in sorted(Tm) if k!=1];x0=np.concatenate([Tm[k]*[1000,1000,1,1] for k in ks])
def ap(v,p): return np.c_[v[0]*p[:,0]-v[1]*p[:,1]+v[2],v[1]*p[:,0]+v[0]*p[:,1]+v[3]]
def res(x):
    t={1:Tm[1]};t.update({k:x[i*4:i*4+4]/[1000,1000,1,1] for i,k in enumerate(ks)})
    return np.concatenate([(ap(t[a],p)-ap(t[b],q)).ravel() for a,b,p,q,_,_ in ed if a in t and b in t])
r=least_squares(res,x0,loss='soft_l1',f_scale=2);print('rms',np.sqrt(np.mean(r.fun**2)),np.percentile(np.abs(r.fun),95))
t={1:Tm[1]};t.update({k:r.x[i*4:i*4+4]/[1000,1000,1,1] for i,k in enumerate(ks)});pickle.dump(t,open('T.pkl','wb'))
