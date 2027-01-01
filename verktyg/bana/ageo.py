import cv2,numpy as np,itertools,pickle
from scipy.optimize import least_squares
from geo import px2w
import mosaic_mask as mm
I={('h',h):cv2.imread(f'h{h}.png') for h in (1,10,11,12,13,14,15,16,17,18)};I.update({('a',h):cv2.imread(f'ang{h}.png') for h in range(1,10)})
def mask(k):
    mm.im[99]=I[k];return mm.mask(99)
S=cv2.SIFT_create(9000,contrastThreshold=.012);cl=cv2.createCLAHE(3,(12,12));KP={}
for k in I:
    g=cl.apply(cv2.cvtColor(I[k],cv2.COLOR_BGR2GRAY));kp,d=S.detectAndCompute(g,mask(k));KP[k]=(np.array([q.pt for q in kp]),np.sqrt(d/(d.sum(1,keepdims=True)+1e-6)))
ed=[];bf=cv2.BFMatcher()
for a,b in itertools.combinations(I,2):
    if a[0]==b[0]=='h': continue
    m=[x[0] for x in bf.knnMatch(KP[a][1],KP[b][1],k=2) if x[0].distance<.8*x[1].distance]
    if len(m)<12: continue
    p=KP[a][0][[x.queryIdx for x in m]];q=KP[b][0][[x.trainIdx for x in m]];T,inl=cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=4,maxIters=20000,confidence=.9999)
    if T is None: continue
    i=np.nonzero(inl[:,0])[0]
    if len(i)>=14: ed.append((a,b,p[i[:200]],q[i[:200]],len(i)));print(a,b,len(i))
ap=lambda v,p:np.c_[v[0]*p[:,0]-v[1]*p[:,1]+v[2],v[1]*p[:,0]+v[0]*p[:,1]+v[3]]
def fit(p,w):
    A=np.r_[np.c_[p[:,0],-p[:,1],np.ones(len(p)),np.zeros(len(p))],np.c_[p[:,1],p[:,0],np.zeros(len(p)),np.ones(len(p))]];return np.linalg.lstsq(A,np.r_[w[:,0],w[:,1]],rcond=None)[0]
Tm={};W=lambda k,p:px2w(k[1],p) if k[0]=='h' else ap(Tm[k],p) if k in Tm else None
while True:
    best=None
    for a,b,p,q,n in ed:
        for x,y,u,v in((a,b,p,q),(b,a,q,p)):
            if x[0]=='a' and x not in Tm and W(y,v[:1]) is not None and (best is None or n>best[0]): best=(n,x,u,W(y,v),y)
    if not best: break
    Tm[best[1]]=fit(best[2],best[3]);print('add',best[1],'via',best[4],best[0])
ks=sorted(Tm);x0=np.concatenate([Tm[k]*[100,100,1,1] for k in ks])
def res(x):
    for i,k in enumerate(ks): Tm[k]=x[i*4:i*4+4]/[100,100,1,1]
    return np.concatenate([(W(a,p)-W(b,q)).ravel() for a,b,p,q,_ in ed if W(a,p) is not None and W(b,q) is not None])
r=least_squares(res,x0,loss='soft_l1',f_scale=.7);res(r.x);print('rms m',np.sqrt(np.mean(r.fun**2)),'95%',np.percentile(np.abs(r.fun),95))
pickle.dump({k[1]:Tm[k] for k in ks},open('TA.pkl','wb'))
for k in ks: print(k,'m/px',round(np.hypot(*Tm[k][:2]),3))
