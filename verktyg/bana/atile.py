import cv2,numpy as np,pickle,sys
import mosaic_mask as mm
Tm=pickle.load(open('TA.pkl','rb'));R=.25;X0,X1,Z0,Z1=130,1190,-560,500
W_,H_=int((X1-X0)/R),int((Z1-Z0)/R);acc=np.zeros((H_,W_,3),np.float32);wt=np.zeros((H_,W_),np.float32)
for h in range(1,10):
    I=cv2.imread(f'ang{h}.png');mm.im[99]=I;g=I.astype(int);m=np.full(I.shape[:2],255,np.uint8);m[:,:8]=0;m[:,-8:]=0;m[:1040,30:450]=0;cv2.circle(m,(969,237),206,0,-1);m[460:518,770:1170]=0;m[995+840:]=0;m[155:210,470:725]=0;m[345:445,460:870]=0 if h in(5,6,8) else m[345:445,460:870]
    w=(g.min(2)>215).astype(np.uint8);m[cv2.dilate(w,np.ones((7,7)))>0]=0
    v=Tm[h];a=np.float32([[v[0],-v[1],v[2]],[v[1],v[0],v[3]]]);a[0]=(a[0]-[0,0,X0])/R;a[1]=(a[1]-[0,0,Z0])/R
    J=cv2.warpAffine(I,a,(W_,H_),flags=cv2.INTER_AREA);d=cv2.warpAffine((cv2.distanceTransform(m,cv2.DIST_L2,5)).astype(np.float32),a,(W_,H_));d=np.clip(d,0,60)/np.hypot(*v[:2])**2;acc+=J*d[...,None];wt+=d
O=np.clip(acc/np.maximum(wt,1e-3)[...,None],0,255).astype(np.uint8);O[wt<1e-3]=0;cv2.imwrite('aortho.png',O)
def tile(n,x0,z0,w,h,s=.42):
    c=O[int((z0-Z0)/R):int((z0+h-Z0)/R),int((x0-X0)/R):int((x0+w-X0)/R)];c=cv2.resize(c,(int(w/s),int(h/s)),interpolation=cv2.INTER_AREA if s>R else cv2.INTER_CUBIC);c=np.clip(c.astype(float)*1.5,0,255).astype(np.uint8)
    for x in range(int(np.ceil(x0/50))*50,int(x0+w)+1,50): p=int((x-x0)/s);cv2.line(c,(p,0),(p,c.shape[0]),(255,255,255),1);cv2.putText(c,str(x),(p+3,12),0,.45,(0,255,255),1)
    for z in range(int(np.ceil(z0/50))*50,int(z0+h)+1,50): p=int((z-z0)/s);cv2.line(c,(0,p),(c.shape[1],p),(255,255,255),1);cv2.putText(c,str(z),(3,p-3),0,.45,(0,255,255),1)
    cv2.imwrite(n,c)
if __name__=='__main__':
    tile('/tmp/t0.png',130,-560,1060,1060,.85);tile('/tmp/t1.png',170,190,500,310);tile('/tmp/t2.png',400,0,500,310);tile('/tmp/t3.png',600,-180,500,340);tile('/tmp/t4.png',640,-500,500,340)
