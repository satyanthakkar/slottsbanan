# tree shadows for a low sun: python3 evening.py [azimuth=285] [file=shadowE]
import sys,numpy as np,cv2,zlib,json
from PIL import Image
c=json.load(open('course.json'));X0,X1,Z0,Z1=c['b'];SX,SZ=2048,1638;q=(X1-X0)/SX
T=np.frombuffer(zlib.decompress(open('trees.zz','rb').read()),np.int16).reshape(-1,3);el=np.radians(15);az=np.radians(float(sys.argv[1]) if len(sys.argv)>1 else 285);S=np.array([np.sin(az)*np.cos(el),np.sin(el),-np.cos(az)*np.cos(el)]);print('sun',S.round(4))
HT=[13,14,15,4.6,17];RD=[6.2,4.2,5.6,2.4,3.0];kx,kz=-S[0]/S[1],-S[2]/S[1];sh=np.zeros((SZ,SX),np.float32)
for a,b,k in T:
    x,z=a/26,b/26;s=(k%1000)/100;k=k//1000;H,r0=HT[k]*s,RD[k]*s
    m=sh;n=12
    for f in np.linspace(.04,.97,n):
        r=max(.35,(r0*(1-abs(f-.58)*1.15) if k!=4 else r0*(1.3-f)) if f>.24 else .35)
        cv2.circle(sh,(int(((x+kx*H*f-X0)/q-.5)*16),int(((z+kz*H*f-Z0)/q-.5)*16)),max(4,int(r/q*16)),float(1 if f>.24 else .6),-1,cv2.LINE_AA,4)
n=cv2.GaussianBlur(np.random.default_rng(3).random(sh.shape).astype(np.float32),(0,0),1.6);n=(n-n.mean())/n.std();sh=cv2.GaussianBlur(sh,(0,0),1.3)*np.clip(.84+.12*n,0,1)
u=(np.round((1-sh)*20)*12.75).astype(np.uint8);Image.fromarray(u).save((sys.argv[2] if len(sys.argv)>2 else 'shadowE')+'.webp',lossless=True,quality=100,method=6);import os;print(os.path.getsize((sys.argv[2] if len(sys.argv)>2 else 'shadowE')+'.webp'),u.mean())
