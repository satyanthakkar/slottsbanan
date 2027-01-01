from geo import *
import cv2,mosaic_mask as mm,os
R=.3;X0,X1,Z0,Z1=-870,870,-640,640
W_,H_=int((X1-X0)/R),int((Z1-Z0)/R)
def simple(h):
    I=mm.im[h];m=np.full(I.shape[:2],255,np.uint8);m[:,:6]=0;m[:,-6:]=0;m[:1020,30:448]=0;cv2.circle(m,(967,237),204,0,-1);m[460:518,765:1170]=0;m[996+840:,:]=0
    g=I.astype(int);y=((g[...,2]>200)&(g[...,1]>150)&(g[...,0]<130)).astype(np.uint8);m[cv2.dilate(y,np.ones((9,9)))>0]=0
    d=(np.abs(g-np.array([28,35,18])).max(2)<14).astype(np.uint8);d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((25,25)));
    n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(d,np.ones((25,25))))
    for i in range(1,n):
        x,yy,w,hh,a=st[i]
        if hh<70 and w<320: m[l==i]=0
    q=np.array(P[h],np.int32);cv2.polylines(m,[q],False,0,9)
    for c in P[h]: cv2.circle(m,tuple(c),19,0,-1)
    x,y_=P[h][0];m[y_-52:y_-14,x-5:x+34]=0
    return m
if __name__=='__main__':
    best=np.zeros((H_,W_),np.float32);acc=np.zeros((H_,W_,3),np.float32);wt=np.zeros((H_,W_),np.float32)
    for h in range(1,19):
        I=mm.im[h].astype(np.float32);m=simple(h);a=I.shape
        yy,xx=np.mgrid[:a[0],:a[1]];
        p=px2w(h,[(0,0),(1000,0),(0,1000)]);M=np.float32([[(p[1,0]-p[0,0])/1000,(p[2,0]-p[0,0])/1000,p[0,0]],[(p[1,1]-p[0,1])/1000,(p[2,1]-p[0,1])/1000,p[0,1]]])
        M[0,2]-=X0;M[1,2]-=Z0;M/=R;s_=np.hypot(M[0,0],M[1,0])
        if s_<1: I=cv2.GaussianBlur(I,(0,0),.35/s_)
        res=np.hypot(*T[h][:2])*S
        d=np.clip(np.minimum(cv2.distanceTransform(m,cv2.DIST_L2,5),40)/40,0,1)*res**-1.5
        J=cv2.warpAffine(I*d[...,None],M,(W_,H_));w=cv2.warpAffine(d.astype(np.float32),M,(W_,H_));acc+=J;wt+=w
    mos=acc/np.maximum(wt,1e-4)[...,None];hole=(wt<1e-3).astype(np.uint8)
    mos=np.clip(mos,0,255).astype(np.uint8);cv2.imwrite('mos3.png',mos);cv2.imwrite('hole3.png',hole*255)
def tile(x0,z0,w,h,s,out,ov=None):
    mos=cv2.imread('mos3.png');a=mos[int((z0-Z0)/R):int((z0+h-Z0)/R),int((x0-X0)/R):int((x0+w-X0)/R)].astype(np.float32)
    v=cv2.resize(a,(int(w*s),int(h*s)),interpolation=cv2.INTER_CUBIC)
    L=cv2.GaussianBlur(v.max(2),(0,0),60)+25;v=np.clip(v/L[...,None]*105,0,255).astype(np.uint8)
    for x in range(int(np.ceil(x0/50)*50),int(x0+w),50):
        X=int((x-x0)*s);cv2.line(v,(X,0),(X,v.shape[0]),(255,255,0),1);cv2.putText(v,str(x),(X+2,12),0,.45,(0,255,255),1)
        for k in range(0,int(h),10): cv2.line(v,(X-3,int(((-z0)%10+k)*s)),(X+3,int(((-z0)%10+k)*s)),(255,255,0),1)
    for z in range(int(np.ceil(z0/50)*50),int(z0+h),50):
        Y=int((z-z0)*s);cv2.line(v,(0,Y),(v.shape[1],Y),(255,255,0),1);cv2.putText(v,str(z),(2,Y-3),0,.45,(0,255,255),1)
        for k in range(0,int(w),10): cv2.line(v,(int(((-x0)%10+k)*s),Y-3),(int(((-x0)%10+k)*s),Y+3),(255,255,0),1)
    if ov: ov(v,lambda p:((np.asarray(p,float)-[x0,z0])*s).astype(np.int32))
    cv2.imwrite(out,v)
