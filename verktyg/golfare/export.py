from prev import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.spatial.transform import Rotation as Ro
import json
parts,d=pickle.load(open('parts.pkl','rb'));keep=d['keep'];Hm=np.array([d['H'][b] for b in keep]);AD=d['addr'];O=d['O'];X=d['X'];idx={b:i for i,b in enumerate(keep)}
# drop skin under glove
g=parts['glove'];s=parts['skin']
from scipy.spatial import cKDTree
dd,_=cKDTree(g['P']).query(s['P']);cov=dd<.0022
wr=d['H']['wrist.L'];fd=d['hand']['L']['fd'];deep=(s['P'][:,0]>.3)&(((s['P']-wr)@fd)>.012)
T=s['T'];s['T']=T
order=['skin','eyeL','eyeR','hair','shirt','collar','placket','buttons','trousers','belt','buckle','frame','lens','shoeL','shoeR','soleL','soleR','cap','brim']
def vn(P,T_):
    n=np.zeros_like(P);c=np.cross(P[T_[:,1]]-P[T_[:,0]],P[T_[:,2]]-P[T_[:,0]])
    for k in range(3): np.add.at(n,T_[:,k],c)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
posed={};allP=[];allT=[];o=0
for k in order:
    q=parts[k];A=np.einsum('vj,jab->vab',q['W'],O[AD]);t=q['W']@(X[AD]-np.einsum('jab,jb->ja',O[AD],Hm));q['Q']=np.einsum('vab,vb->va',A,q['P'])+t
    if k!='hair': allP.append(q['Q']);allT.append(q['T']+o);o+=len(q['Q'])
gr=np.array([[-3,-.014,-3],[3,-.014,-3],[3,-.014,3],[-3,-.014,3]]);allP.append(gr);allT.append(np.array([[2,1,0],[3,2,0]])+o)
bv=BVHTree.FromPolygons(np.vstack(allP).tolist(),np.vstack(allT).tolist())
rng=np.random.default_rng(3);R=rng.standard_normal((40,3));R/=np.linalg.norm(R,axis=1,keepdims=True)
bufs={'p':[],'n':[],'j':[],'w':[],'u':[]};ind=[];groups=[];base=0;io=0
for k in order:
    q=parts[k];P=q['P'];N=q.get('N');N=vn(P,q['T']) if N is None else N
    Nq=vn(q['Q'],q['T']) if k!='skin' else np.einsum('vab,vb->va',np.einsum('vj,jab->vab',q['W'],O[AD]),N)
    ao=np.ones(len(P))
    if k not in('buttons','eyeL','eyeR','frame','lens'):
        for i in range(len(P)):
            h=0;n_=Nq[i];p=Vector((q['Q'][i]+n_*.0035).tolist());w=0
            for r in R[(i%2)*16:(i%2)*16+20]:
                c=r@n_
                if c<0: r=-r;c=-c
                w+=c;hit=bv.ray_cast(p,Vector(r.tolist()),.45)
                if hit[0] is not None: h+=c*(1-hit[3]/.45)**.7
            ao[i]=1-h/w
        A=[[] for _ in P]
        for _ in range(3):
            s_=ao.copy();c=np.ones(len(P))
            for a,b in((0,1),(1,2),(2,0)): np.add.at(s_,q['T'][:,a],ao[q['T'][:,b]]);np.add.at(c,q['T'][:,a],1)
            ao=s_/c
        if k in('shirt','trousers','skin'): ao=.30+.70*ao
    for _n,_a in(('P',P),('N',N),('ao',ao)):
        if np.isnan(_a).any(): print('NAN',k,_n,np.isnan(_a).sum())
    ao=np.nan_to_num(ao,nan=1.);N=np.nan_to_num(N)
    jj=np.argsort(-q['W'],1)[:,:4];ww=np.take_along_axis(q['W'],jj,1);ww/=ww.sum(1,keepdims=True);wi=np.round(ww*255).astype(int);wi[:,0]+=255-wi.sum(1)
    uv=q['uv'] if q['uv'] is not None else np.zeros((len(P),2))
    bufs['p'].append(np.round(np.c_[P,np.zeros(len(P))]/2*32767).astype(np.int16));bufs['n'].append(np.round(np.c_[N,ao]*127).clip(-127,127).astype(np.int8));bufs['j'].append(jj.astype(np.uint8));bufs['w'].append(wi.astype(np.uint8));bufs['u'].append(np.round(uv.clip(0,1)*65535).astype(np.uint16))
    ind.append((q['T']+base).astype(np.uint32).ravel());groups.append([k,io,q['T'].size,base,len(P)]);io+=q['T'].size;base+=len(P)
# animation @60fps, local quats
par=[idx[d['par'][b]] if d['par'][b] else -1 for b in keep];fr=np.arange(0,len(O),2)
Q=np.zeros((len(fr),len(keep),4))
for i in range(len(keep)):
    L=O[fr,i] if par[i]<0 else np.einsum('nji,njk->nik',O[fr,par[i]],O[fr,i])
    qq=Ro.from_matrix(L).as_quat()
    for f in range(1,len(fr)):
        if qq[f]@qq[f-1]<0: qq[f]*=-1
    Q[:,i]=qq
club=np.concatenate([d['butt'][fr],d['D'][fr],d['FA'][fr],X[fr,0]],1).astype(np.float32)
blob=[];meta={'groups':groups,'bones':keep,'par':par,'H':[[round(float(v),5) for v in h] for h in Hm],'nf':len(fr),'addr':AD//2,'start':d['start']/2,'top':d['top']/2,'imp':d['imp']/2,'CL':d['CL'],'ball':d['ball'].tolist(),'sec':{}}
off=0
def put(k,a):
    global off
    b=a.tobytes();b+=b'\0'*(-len(b)%4);meta['sec'][k]=[off,a.size,a.dtype.name];blob.append(b);off+=len(b)
for k in bufs: put(k,np.concatenate(bufs[k]))
put('i',np.concatenate(ind));put('q',np.round(Q*32767).astype(np.int16));put('c',club)
open('golfer.bin','wb').write(b''.join(blob));json.dump(meta,open('golfer.json','w'));print('verts',base,'tris',io//3,'bytes',off,groups)
