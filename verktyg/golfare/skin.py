import pickle,numpy as np,cv2
parts,d=pickle.load(open('parts.pkl','rb'));q=parts['skin'];H=d['H'];brow=d['brow'];V=d['V']
S=2048
# raster rest positions+normals into uv
uv=q['uv'];P=q['P'];N=q['N'];T=q['T']
pos=np.zeros((S,S,3),np.float32);nor=np.zeros((S,S,3),np.float32);mask=np.zeros((S,S),bool)
xy=np.stack([uv[:,0]*S,(1-uv[:,1])*S],1)
for t in T:
    a=xy[t];x0,y0=np.floor(a.min(0)-1).astype(int);x1,y1=np.ceil(a.max(0)+1).astype(int);x0=max(x0,0);y0=max(y0,0);x1=min(x1,S-1);y1=min(y1,S-1)
    X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
    D=(a[1,0]-a[0,0])*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*(a[1,1]-a[0,1])
    if abs(D)<1e-9: continue
    u=((X-a[0,0])*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*(Y-a[0,1]))/D;v=((a[1,0]-a[0,0])*(Y-a[0,1])-(X-a[0,0])*(a[1,1]-a[0,1]))/D
    m=(u>-.06)&(v>-.06)&(u+v<1.06)
    yy,xx=(Y[m]-.5).astype(int),(X[m]-.5).astype(int);w=np.stack([1-u[m]-v[m],u[m],v[m]],1)
    pos[yy,xx]=w@P[t];nor[yy,xx]=w@N[t];mask[yy,xx]=1
rng=np.random.default_rng(1)
def noise(sc,amp=1):
    n=rng.standard_normal((max(2,int(S/sc)),)*2).astype(np.float32);return cv2.resize(n,(S,S),interpolation=cv2.INTER_CUBIC)*amp
x,y,z=pos[...,0],pos[...,1],pos[...,2]
col=np.zeros((S,S,3),np.float32);col[:]=(.70,.505,.385)   # sRGB tanned
g=lambda c,s:np.exp(-(((x-c[0])/s[0])**2+((y-c[1])/s[1])**2+((z-c[2])/s[2])**2))
def mix(c,w): 
    global col; col=col*(1-w[...,None])+np.array(c,np.float32)*w[...,None]
eyeL=(V[14598:14670].min(0)+V[14598:14670].max(0))/2
head=(y>H['neck01'][1]-.02)&(np.abs(x)<.12)
print('eye',eyeL)
zf=P[np.abs(P[:,0])<.004];zf=zf[zf[:,1]>1.45];nose=zf[zf[:,2].argmax()];print('nose',nose)
ax=np.abs(x)
import collections
def V3(a):return np.array(a)
# cheeks/nose/ears redness
mix((.72,.43,.33),.25*np.exp(-(((ax-.045)/.022)**2+((y-(eyeL[1]-.035))/.02)**2+((z-eyeL[2])/.04)**2)))
mix((.72,.44,.34),.30*g(nose,(.016,.016,.02)))
mix((.72,.44,.34),.3*np.clip((ax-.072)/.01,0,1)*head*(y>1.6))
mix((.70,.44,.36),.20*np.exp(-(((ax-eyeL[0])/.022)**2+((y-eyeL[1])/.014)**2))*(z>.09))
# lips by region: mouth
mouth=np.array([0,.0,0]);tg=V[13380:13606];mouth[1]=(V[14992:15060].mean(0)[1]+V[15060:15128].mean(0)[1])/2;print('mouth',mouth)
zl=nose[2]-.022
lip=np.exp(-(((x)/.024)**4+((y-mouth[1])/.0085)**4))*(z>.115)
mix((.62,.38,.32),.6*lip)
# brows
bx=(ax-.012)/.045;arc=eyeL[1]+.0185+.007*np.sin(np.clip(bx,0,1)*2.2)-.004*np.clip(bx,0,1)
br=np.exp(-((y-arc)/(.0052-.002*np.clip(bx,0,1)))**2)*(bx>0)*(bx<1)*(z>.08)*np.clip(bx*6,0,1)*np.clip((1-bx)*4,0,1)
hairn=cv2.GaussianBlur(noise(2),(1,5),0);hairn/=hairn.std()
mix((.50,.46,.42),np.clip(br*(.62+.35*hairn),0,.75))
# stubble
jaw=head*np.clip((eyeL[1]-.045-y)/.02,0,1)*np.clip((y-(mouth[1]-.075))/.03,0,1)*np.clip((z-.02)/.03,0,1)*(1-np.clip(lip*1.5,0,1))
mix((.58,.50,.45),jaw*np.clip(.12+.14*hairn,0,.3))
# scalp under hair
hh=head*np.clip((y-brow-.015)/.02,0,1)*np.clip((.075-z)/.02,0,1)
hb=head*np.clip((y-brow+.05)/.015,0,1)*np.clip((.03-z)/.02,0,1)*1.
mix((.52,.47,.43),np.clip(np.maximum(hh,hb)*.8,0,.8)*(ax<.081))
# knuckles, forearm: sun variation, hair
arm=(ax>.25)
mix((.70,.46,.36),arm*np.clip(.25+.25*noise(70),0,.5)); mix((.45,.32,.24),arm*np.clip(hairn-1.6,0,1)*.35*(y>1.09))
var=noise(180)*.018+noise(50)*.012+noise(14)*.012+noise(3)*.012
col*=1+var[...,None]*np.array([.7,1.1,1.1])
fre=np.clip(noise(6)-2.1,0,1)*.35; mix((.55,.34,.25),fre)
# nails
for sd in 'LR':
    for i in range(1,6):
        tp=d['T'][f'finger{i}-3.{sd}']; ps=H[f'finger{i}-3.{sd}'];c=tp+(ps-tp)*.18
        rad=np.linalg.norm(pos-c,axis=-1); n=np.array(d['hand'][sd]['pn']); fac=np.clip(-(nor@n)*2.2-.9,0,1)
        mix((.86,.66,.58),np.clip((.0085-rad)/.002,0,1)*fac*.8)
bump=.5+noise(3)*.10+noise(1.5)*.10+noise(9)*.05; bump+=br*.25*hairn*.4
c8=(np.clip(col,0,1)*255).astype(np.uint8)
inv=(~mask).astype(np.uint8);c8=cv2.inpaint(cv2.resize(c8,(S,S)),cv2.erode(inv,np.ones((3,3))) if 0 else (cv2.dilate(mask.astype(np.uint8),np.ones((17,17)))-mask.astype(np.uint8)),3,cv2.INPAINT_TELEA)
c8[~cv2.dilate(mask.astype(np.uint8),np.ones((17,17))).astype(bool)]=(194,139,111)
cv2.imwrite('skin.jpg',c8[...,::-1],[1,88]);cv2.imwrite('skinb.jpg',(np.clip(bump,0,1)*255).astype(np.uint8)[:1024,:1024],[1,80])
