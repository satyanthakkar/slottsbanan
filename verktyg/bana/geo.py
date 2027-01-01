import numpy as np,pickle
T=pickle.load(open('/home/claude/golf/buildc/T.pkl','rb'))
P={1:[(693,304),(693,1763)],2:[(693,304),(693,1764)],3:[(623,304),(916,804),(622,1764)],4:[(693,457),(475,721),(693,1611)],5:[(693,467),(475,905),(693,1601)],6:[(692,304),(692,1763)],7:[(692,528),(475,842),(692,1539)],8:[(692,304),(692,1764)],9:[(618,304),(722,487),(618,1764)],10:[(692,304),(692,1763)],11:[(637,304),(902,976),(637,1763)],12:[(692,304),(692,1763)],13:[(692,304),(571,820),(692,1764)],14:[(692,304),(582,601),(692,1763)],15:[(692,304),(692,1763)],16:[(692,304),(692,1764)],17:[(692,304),(568,895),(692,1764)],18:[(693,304),(693,1763)]}
LEN={1:502,2:145,3:397,4:340,5:482,6:302,7:392,8:155,9:400,10:381,11:506,12:180,13:444,14:387,15:350,16:142,17:389,18:523}
RED={1:327,2:88,3:264,4:237,5:362,6:202,7:254,8:80,9:254,10:229,11:352,12:71,13:303,14:220,15:242,16:75,17:268,18:358}
def ap(v,p): p=np.asarray(p,float);return np.c_[v[0]*p[:,0]-v[1]*p[:,1]+v[2],v[1]*p[:,0]+v[0]*p[:,1]+v[3]]
G={h:ap(T[h],P[h]) for h in P}
s={h:LEN[h]/np.sum(np.linalg.norm(np.diff(G[h],axis=0),axis=1)) for h in P}
S=np.average(list(s.values()),weights=[LEN[h] for h in s])
# north from OSM pins
A={5:(677,344),6:(949,97),7:(998,550),8:(1165,573),2:(1027,738),1:(1307,598)}
q=np.array([A[k] for k in A],float);p=np.array([G[k][0] for k in A])*S
qc=q-q.mean(0);pc=p-p.mean(0);z=(pc[:,0]+1j*pc[:,1]).conj()@(qc[:,0]+1j*qc[:,1]);ang=np.angle(z);osm=np.sum(np.abs(pc)**2)/abs(z)
c0,s0=np.cos(ang)*S,np.sin(ang)*S
O=np.zeros(2)
def g2w(p): p=np.atleast_2d(p);return np.c_[c0*p[:,0]-s0*p[:,1],s0*p[:,0]+c0*p[:,1]]-O
allp=np.vstack([g2w(G[h]) for h in G]);O=(allp.min(0)+allp.max(0))/2
def px2w(h,p): return g2w(ap(T[h],p))
if __name__=='__main__':
    print({h:round(v/S,3) for h,v in s.items()},'S',S,'ang',np.degrees(ang),'osm m/px',osm)
    e=qc*osm; r=(pc[:,0]+1j*pc[:,1])*np.exp(1j*ang)-(e[:,0]+1j*e[:,1]);print('osm resid m',np.abs(r).round(1))
    W={h:px2w(h,P[h]).round(0).tolist() for h in P}
    for h in W: print(h,W[h],'m/px',round(np.hypot(*T[h][:2])*S,3))
