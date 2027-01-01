import cv2,numpy as np,pickle
from tiles import R,X0,Z0
from trace import *
m=cv2.imread('mos3.png').astype(np.float32);g=m.min(2);sat=(m.max(2)-m.min(2))/(m.max(2)+1)
loc=cv2.GaussianBlur(m.max(2),(0,0),40)
b=((m.max(2)>np.maximum(105,loc*1.55))&(sat<.36)).astype(np.uint8);b=cv2.morphologyEx(b,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(9,9)))
pl=np.zeros(b.shape,np.uint8);px=lambda p:((np.array(p)-[X0,Z0])/R).astype(np.int32)
for v in list(FW.values())+list(GREEN.values())+XFW: cv2.fillPoly(pl,[px(v)],1)
near=cv2.distanceTransform(1-pl,cv2.DIST_L2,5)*R<22
rd=np.zeros(b.shape,np.uint8)
for w,p in PATH: cv2.polylines(rd,[px(p)],False,1,int((w+3)/R))
cv2.polylines(rd,[px(ASPH)],False,1,int(12/R))
n,l,st,c=cv2.connectedComponentsWithStats(b);o=[]
for i in range(1,n):
    a=st[i,4]*R*R;x,y=int(c[i][0]),int(c[i][1]);k=l==i
    if 14<a<420 and near[k].mean()>.5 and rd[k].mean()<.3 and a/(st[i,2]*st[i,3]*R*R)>.33:
        cs,_=cv2.findContours(k.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cc=max(cs,key=len)[:,0]*R+[X0,Z0];o.append(cc);print(len(o)-1,(c[i]*R+[X0,Z0]).round(0),round(a))
pickle.dump(o,open('bunk.pkl','wb'))
v=np.clip(m*1.5,0,255).astype(np.uint8)
for i,q in enumerate(o): cv2.polylines(v,[px(q)],True,(0,0,255),3);cv2.putText(v,str(i),tuple(int(t) for t in px([q[0]])[0]),0,1.3,(0,255,255),3)
for q in FW.values(): cv2.polylines(v,[px(q)],True,(0,255,0),2)
for q in GREEN.values(): cv2.polylines(v,[px(q)],True,(255,255,0),2)
for q in WAT.values(): cv2.polylines(v,[px(q)],True,(255,100,0),3)
for q in TEE.values():
    for j,t in enumerate(q): cv2.circle(v,tuple(int(e) for e in px([t])[0]),12,(0,0,255) if j==0 else (255,255,255),3)
for w,p in PATH: cv2.polylines(v,[px(p)],False,(200,0,200),2)
for p,_ in FOREST: cv2.polylines(v,[px(p)],True,(0,140,255),3)
cv2.imwrite('v.png',v);cv2.imwrite('a1.jpg',cv2.resize(v[:,:2900],None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA));cv2.imwrite('a2.jpg',cv2.resize(v[:,2700:],None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA))
