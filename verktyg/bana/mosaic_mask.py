import cv2,numpy as np
im={h:cv2.imread(f'/home/claude/golf/buildc/h{h}.png') for h in range(1,19)}
def mask(h):
    I=im[h];m=np.full(I.shape[:2],255,np.uint8);m[:,:6]=0;m[:,-6:]=0;m[:1020,30:450]=0;cv2.circle(m,(967,237),205,0,-1);m[460:518,765:1170]=0;m[996+840:,:]=0
    g=I.astype(int);w=((g.min(2)>225)).astype(np.uint8);w=cv2.dilate(w,np.ones((9,9)));m[w>0]=0
    y=((g[...,2]>200)&(g[...,1]>150)&(g[...,0]<130)).astype(np.uint8);m[cv2.dilate(y,np.ones((11,11)))>0]=0
    d=(np.abs(g-np.array([28,35,18])).max(2)<14).astype(np.uint8);d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((21,21)));m[cv2.dilate(d,np.ones((25,25)))>0]=0
    return m
