# the castle grounds: writes site.json (shared with the game) and works hill, walks, lawns, avenue trees and building shadows into the finished maps
# layout after the municipality's landscape analysis of Årsta slott (2020) and photographs; measures are estimates
import numpy as np,cv2,zlib,json
from PIL import Image
c=json.load(open('presite/course.json'));X0,X1,Z0,Z1=c['b'];CX,CZ,A=52.8,551.8,.81;ca,sa=np.cos(A),np.sin(A)
P=lambda u,v:(CX+ca*u+sa*v,CZ-sa*u+ca*v)
UV=lambda x,z:(ca*(x-CX)-sa*(z-CZ),sa*(x-CX)+ca*(z-CZ))
B=[]
def b(k,u,v,w,d,h,r=0): x,z=P(u,v);B.append(dict(k=k,x=round(x,2),z=round(z,2),a=round(A+r,4),w=w,d=d,h=h))
b('main',0,0,34,15,15);b('tower',0,11.5,11.5,9,19);b('wing',-22.5,33,22,11,7.5,np.pi/2);b('wing',47.5,30,22,11,7.5,-np.pi/2);b('muster',27,137,17,8,6)
for k,x,z,w,d,h,a in [('stable',209.2,579.7,52,11,8,-.59),('hall',247.7,583.7,34,12,8,-2.0),('low',182.2,533.7,40,7,4.5,-2.22),('shed',46.1,459.2,17,7.5,4.5,.56),('shed',31.3,467.4,9,7,4.5,.54)]: B.append(dict(k=k,x=x,z=z,a=a,w=w,d=d,h=h))
# ---- short course: nine holes drawn for the game on the open field east of the garden (no map of the club's own short course was found)
SH=[((176,662),(246,672),7.6,[(246,659.5,4.2,2.6,.1)]),((254,684),(205,716),6.8,[]),((190,712),(112,690),8.4,[(121,699,3.4,2.4,.5),(118,679.5,3.6,2.3,-.4)]),((106,679),(150,667),6.6,[(141,674.5,2.8,2,.3)]),((190,648),(272,640),8.2,[(261,631,4,2.4,.2)]),((284,644),(330,596),7.4,[]),((338,586),(432,554),9.0,[(419,549.5,4.2,2.6,-.3),(424,567,3.6,2.4,.3)]),((424,541),(352,564),7.8,[(363,555,3.6,2.4,-.3)]),((342,574),(280,612),7.6,[(291,615.5,3.2,2.2,.6)])]
def blob(x0,z0,r_,sd): g_=np.random.default_rng(sd);a_=np.linspace(0,2*np.pi,28,endpoint=False);k_=1+.13*np.sin(a_+g_.uniform(0,6.3))+.10*np.sin(2*a_+g_.uniform(0,6.3));return [(x0+r_*k*np.cos(t)*1.08,z0+r_*k*np.sin(t)*.95) for t,k in zip(a_,k_)]
SG=[blob(*g_,r_,11+i) for i,(t_,g_,r_,b_) in enumerate(SH)];slen=[int(round(np.hypot(t_[0]-g_[0],t_[1]-g_[1]))) for t_,g_,_,_ in SH];rk=np.argsort(np.argsort(-np.array(slen)))
def poly(x,z,p):
    p=np.array(p);d=np.full(x.shape,1e9);ins=np.zeros(x.shape,bool)
    for (a_,b_),(e_,f_) in zip(p,np.roll(p,-1,0)):
        k_=np.clip(((x-a_)*(e_-a_)+(z-b_)*(f_-b_))/((e_-a_)**2+(f_-b_)**2+1e-9),0,1);d=np.minimum(d,np.hypot(x-a_-k_*(e_-a_),z-b_-k_*(f_-b_)));ins^=((b_>z)!=(f_>z))&(x<(e_-a_)*(z-b_)/(f_-b_+1e-12)+a_)
    return np.where(ins,d,-d)
# ---- nine putts on the club's practice green by the castle
PGR=[[87.2,451.9],[96.4,463.2],[140.5,497.1],[146.1,496.1],[155.9,482.7],[155.4,473.0],[132.8,459.1],[108.7,450.4],[91.8,449.9]];g_=np.random.default_rng(5);PU=[];cur=np.array([149.,484.])
inn=lambda q:float(poly(np.array([q[0]]),np.array([q[1]]),PGR)[0])
for L_ in(3,5,7,4,9,6,12,8,15):
    for k in range(20000):
        st=cur+g_.normal(0,.9,2) if PU else cur;a_=g_.uniform(0,6.283);pn=st+L_*np.array([np.cos(a_),np.sin(a_)]);ps=[p_[1] for p_ in PU]
        if inn(st)>2 and inn(pn)>2.6 and all(np.hypot(*(pn-p_))>4.2 for p_ in ps) and all(np.hypot(*(st-p_))>1.1 for p_ in ps): break
    else: raise SystemExit('no putt '+str(L_))
    PU.append((st,pn,L_));cur=pn
c['putt']=dict(c=[127.5,473.5],pins=[[round(float(v_),2) for v_ in p_[1]] for p_ in PU])
for i,((t_,gr_,r_,b_),G_) in enumerate(zip(SH,SG)): c['holes'].append(dict(n=28+i,par=3,i=int(rk[i])+1,len=slen[i],tee=list(t_),T=[list(t_)],pin=[gr_[0]+(.8 if i&1 else -.9),gr_[1]+(.6 if i%3 else -.8)],aim=None,g=[[round(float(a_),1),round(float(b2),1)] for a_,b2 in G_]));c['tees'].append([28+i,0,t_[0],t_[1]])
for i,(st,pn,L_) in enumerate(PU): q_=[round(float(v_),2) for v_ in st];c['holes'].append(dict(n=37+i,par=2,i=i+1,len=L_,tee=q_,T=[q_],pin=c['putt']['pins'][i],aim=None,g=PGR))
json.dump(c,open('course.json','w'));print('short',slen,sum(slen),'putts',[p_[2] for p_ in PU])
walks=[[(0,48),(0,118)],[(-13,52),(-13,116)],[(13,52),(13,116)],[(-13,52),(13,52)],[(-13,84),(13,84)],[(-13,116),(13,116)],[(0,118),(0,150)],[(13,116),(27,128)],[(-8,46),(10,46)]]
W=[[P(*q) for q in l] for l in walks]+[[(161.5,655.5),(170,658)]];lev=10.6
site=dict(c=[CX,CZ,A],b=B,lev=lev,walks=W)
def grid(w,h,m=0):
    q=(X1-X0)/w;x=X0+(np.arange(w)+.5)*q;z=Z0+(np.arange(h)+.5)*(Z1-Z0)/h;return np.meshgrid(x,z)
def rect(x,z,u0,u1,v0,v1): u,v=UV(x,z);du=np.maximum(u0-u,u-u1);dv=np.maximum(v0-v,v-v1);return np.where((du<0)&(dv<0),np.maximum(du,dv),np.hypot(np.maximum(du,0),np.maximum(dv,0)))
def box(x,z,o): ca_,sa_=np.cos(o['a']),np.sin(o['a']);dx,dz=x-o['x'],z-o['z'];u=ca_*dx-sa_*dz;v=sa_*dx+ca_*dz;a=np.abs(u)-o['w']/2;b_=np.abs(v)-o['d']/2;return np.where((a<0)&(b_<0),np.maximum(a,b_),np.hypot(np.maximum(a,0),np.maximum(b_,0)))
def line(x,z,l):
    d=np.full(x.shape,1e9)
    for (a,b_),(c_,e) in zip(l,l[1:]): k=np.clip(((x-a)*(c_-a)+(z-b_)*(e-b_))/((c_-a)**2+(e-b_)**2),0,1);d=np.minimum(d,np.hypot(x-a-k*(c_-a),z-b_-k*(e-b_)))
    return d
ss=lambda a,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b_-a),0,1))
court=lambda x,z:rect(x,z,-15.5,40.5,-8,45); garden=lambda x,z:rect(x,z,-20,20,47,120)
# ---- height
HW,HH,HS=c['hw'],c['hh'],c['hs'];n=HW*HH;raw=np.frombuffer(zlib.decompress(open('presite/height.zz','rb').read()),np.uint8);d=(raw[:n].astype(np.uint16)|raw[n:2*n].astype(np.uint16)<<8).reshape(HH,HW);q=np.cumsum(np.cumsum(d.astype(np.int64),1),0);H=(q.astype(np.uint16).view(np.int16) if False else ((q+32768)%65536-32768)).astype(float)/HS
x,z=grid(HW,HH);u,v=UV(x,z);f=np.array(Image.open('presite/mapA.webp').convert('RGB').resize((HW,HH),Image.BILINEAR)).astype(float);keep=np.maximum((f[...,0]-128)/127*12,(f[...,1]-128)/127*12)
r1=rect(x,z,-31,56,-12,46);r2=rect(x,z,-20,20,40,119)
lv2=np.interp(v,[46,60,119],[lev,lev-.3,lev-.8])
T=np.where(r1<=r2,lev,lv2);D=np.minimum(r1,r2)
fall=np.where((v<-12)&(u>-34)&(u<34),6,30.);w=1-ss(0,1,np.clip(D,0,None)/fall);w*=1-ss(-9,-3,keep)
Hn=H*(1-w)+T*w
# the slope beyond the garden, with the stone steps
Hn+=1.5*ss(120,127,v)*(1-ss(140,165,v))*(1-ss(16,34,np.abs(u)))
# ground falls away below the retaining wall
Hn-=1.1*ss(-13.2,-14.6,v)*(1-ss(0,1,(-v-18)/22))*(1-ss(22,34,np.abs(u)))*(1-ss(-9,-3,keep))
for o in B:
    if o['k'] in('stable','hall','low','muster'):
        g=box(x,z,o);m=g<.5;l=Hn[m].mean();w=1-ss(.5,7,g);Hn=Hn*(1-w)+l*w
for t_,g2,r_,bs in SH:
    for bx_,bz_,a2,b2,ro in bs: C_,S_=np.cos(ro),np.sin(ro);e_=np.hypot((C_*(x-bx_)+S_*(z-bz_))/a2,(-S_*(x-bx_)+C_*(z-bz_))/b2);Hn-=.42*(1-ss(.35,1.02,e_));Hn+=.14*np.exp(-((e_-1.25)/.22)**2)
    tq=np.maximum(np.abs(x-t_[0]),np.abs(z-t_[1]));m=tq<1.5;w=(1-ss(3,6,np.hypot(x-t_[0],z-t_[1])));Hn=Hn*(1-w)+Hn[m].mean()*w
I=np.round(Hn*HS).astype(np.int64);d=np.diff(np.diff(I,axis=0,prepend=0),axis=1,prepend=0)%65536;d=d.astype(np.uint16).ravel()
open('height.zz','wb').write(zlib.compress(np.concatenate([(d&255).astype(np.uint8),(d>>8).astype(np.uint8)]).tobytes(),9))
# ---- maps
mw,mh=c['mw'],c['mh'];x,z=grid(mw,mh);sl=np.s_[(x[0]>-60).argmax():(x[0]>470).argmax()];sz=np.s_[(z[:,0]>420).argmax():(z[:,0]>760).argmax()];xs,zs=x[sz,sl],z[sz,sl]
enc=lambda v_,r:np.clip(np.round(v_/r*127+128),1,255)
a=np.array(Image.open('presite/mapA.webp').convert('RGB')).astype(float);lawn=np.minimum(-np.minimum.reduce([rect(xs,zs,-21,21,46,121),rect(xs,zs,-34,-15,-6,48),rect(xs,zs,40,58,8,50),rect(xs,zs,-24,24,-14,-7)]),0)-1.2
lawn=np.where(np.minimum.reduce([rect(xs,zs,-21,21,46,121),rect(xs,zs,-34,-15,-6,48),rect(xs,zs,40,58,8,50),rect(xs,zs,-24,24,-14,-7)])<0,-1.2,-1.2-np.minimum.reduce([rect(xs,zs,-21,21,46,121),rect(xs,zs,-34,-15,-6,48),rect(xs,zs,40,58,8,50),rect(xs,zs,-24,24,-14,-7)]))
a[sz,sl,0]=np.maximum(a[sz,sl,0],enc(np.maximum(lawn,-11.9),12));fw_=np.full(xs.shape,-12.);gr_s=np.full(xs.shape,-12.);bk_=np.full(xs.shape,-6.);te_=np.full(xs.shape,-12.)
for (t_,g2,r_,bs),G_ in zip(SH,SG):
    L_=np.hypot(g2[0]-t_[0],g2[1]-t_[1]);f2=min(.5,1-24/L_);ap=(t_[0]+(g2[0]-t_[0])*f2,t_[1]+(g2[1]-t_[1])*f2);fw_=np.maximum(fw_,6.5-line(xs,zs,[ap,g2]));fw_=np.maximum(fw_,-1.5-np.maximum(line(xs,zs,[t_,g2])-9,0));gp_=poly(xs,zs,G_);gr_s=np.maximum(gr_s,gp_);fw_=np.maximum(fw_,gp_+3.2)
    d_=np.array([g2[0]-t_[0],g2[1]-t_[1]])/L_;al=(xs-t_[0])*d_[0]+(zs-t_[1])*d_[1];la=-(xs-t_[0])*d_[1]+(zs-t_[1])*d_[0];te_=np.maximum(te_,-np.hypot(np.maximum(np.abs(al)-2.2,0),np.maximum(np.abs(la)-1.9,0))+1.1);fw_=np.maximum(fw_,te_-2)
    for bx_,bz_,a2,b2,ro in bs: C_,S_=np.cos(ro),np.sin(ro);e_=np.hypot((C_*(xs-bx_)+S_*(zs-bz_))/a2,(-S_*(xs-bx_)+C_*(zs-bz_))/b2);bk_=np.maximum(bk_,(1-e_)*b2)
fw_=np.where(bk_>-1,np.minimum(fw_,9),fw_);gr_s=np.minimum(gr_s,-bk_-.6)
a[sz,sl,0]=np.maximum(a[sz,sl,0],enc(np.clip(fw_,-12,12),12));a[sz,sl,1]=np.maximum(a[sz,sl,1],enc(np.clip(gr_s,-12,12),12));a[sz,sl,2]=np.maximum(a[sz,sl,2],enc(np.clip(bk_,-6,6),6));Image.fromarray(a.astype(np.uint8)).save('mapA.webp',lossless=True,quality=100,method=6)
bm=np.array(Image.open('presite/mapB.webp').convert('RGB')).astype(float);pth=np.minimum.reduce([line(xs,zs,l)-1.35 for l in W]+[court(xs,zs)-.5]);old=(bm[sz,sl,2]-128)/127*6
kill=np.minimum(rect(xs,zs,-40,-16,-20,47),rect(xs,zs,-26,26,-30,-9));old=np.where(rect(xs,zs,-32,-15.6,-20,47)<0,-6,old)
bm[sz,sl,1]=np.maximum(bm[sz,sl,1],enc(np.clip(te_,-12,12),12));old=np.where(rect(xs,zs,-26,26,-30,-9)<0,-6,old);bm[sz,sl,2]=enc(np.clip(np.maximum(old,-pth),-6,6),6);Image.fromarray(bm.astype(np.uint8)).save('mapB.webp',lossless=True,quality=100,method=6)
# cleared ground and trees
clear=lambda x,z:np.minimum.reduce([court(x,z)-3,garden(x,z)-1.5]+[line(x,z,l)-3 for l in W]+[box(x,z,o)-4.5 for o in B]+[rect(x,z,-36,-14,-10,48)-1]+[line(x,z,[t_,g2])-8.5 for t_,g2,_,_ in SH]+[np.hypot(x-g2[0],z-g2[1])-13 for _,g2,_,_ in SH]+[np.hypot(x-t_[0],z-t_[1])-7 for t_,_,_,_ in SH])
Tz=np.frombuffer(zlib.decompress(open('presite/trees.zz','rb').read()),np.int16).reshape(-1,3);tx,tz=Tz[:,0]/26,Tz[:,1]/26;ok=clear(tx,tz)>0;print('trees removed',(~ok).sum())
rng=np.random.default_rng(7);new=[];px=np.array(Image.open('mapB.webp').convert('RGB'))
have=[(a_,b_) for a_,b_ in zip(tx[ok],tz[ok])];ha=np.array(have)
def pathd(x_,z_): i=int((x_-X0)/(X1-X0)*mw);j=int((z_-Z0)/(Z1-Z0)*mh);return (px[j,i,2]-128.)/127*6
def avenue(pts,step,off,kind,s0):
    pts=np.array(pts,float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]
    for t in np.arange(6,L[-1]-4,step):
        k=np.searchsorted(L,t)-1;f_=(t-L[k])/(L[k+1]-L[k]);p=pts[k]*(1-f_)+pts[k+1]*f_;dr=(pts[k+1]-pts[k])/(L[k+1]-L[k])
        for s in(-1,1):
            q=p+s*off*np.array([-dr[1],dr[0]])+rng.normal(0,.25,2)
            if clear(*[np.array(w_) for w_ in q])<1 or pathd(*q)>-1.4 or rng.random()<.10: continue
            if np.hypot(*(ha-q).T).min()<4.2 or any(np.hypot(*(np.array(n_[:2])-q))<5 for n_ in new): continue
            new.append((q[0],q[1],kind,round(float(s0*(.82+.36*rng.random())),2)))
avenue([(-112,742),(-85,715),(-42,686),(20,668),(66,652)],11.5,5.0,0,.62);avenue([(72,640),(72,596)],11,5,0,.9);avenue([(-54,-23),(-11,143),(20,255.5),(46,355.5),(70,444),(82.5,495),(92,528)],13,5.4,2,.86) if 0 else None
avenue([(46,370),(70,444),(82.5,495),(92,528)],12,5.4,2,.8)
print('avenue',len(new));out=np.concatenate([Tz[ok],np.array([[round(a_*26),round(b_*26),k*1000+int(round(s*100))] for a_,b_,k,s in new],np.int16)]);open('trees.zz','wb').write(zlib.compress(out.astype(np.int16).tobytes(),9))
m=np.array(Image.open('presite/mapC.webp').convert('RGB')).astype(float);x2,z2=grid(m.shape[1],m.shape[0]);cl=clear(x2[::1,::1],z2);fo=(m[...,1]-128)/127*24;fo=np.minimum(fo,np.where(cl<12,cl-3 if False else cl,99)*1.0);m[...,1]=enc(np.clip(fo,-24,24),24);Image.fromarray(m.astype(np.uint8)).save('mapC.webp',lossless=True,quality=100,method=6)
# ---- shadows
HT=[13,14,15,4.6,17];RD=[6.2,4.2,5.6,2.4,3.0]
def sun_(el,az): el,az=np.radians(el),np.radians(az);return np.array([np.sin(az)*np.cos(el),np.sin(el),-np.cos(az)*np.cos(el)])
pol=[P(s*x_,v_) for s in(-1,1) for x_ in(17.2,) for v_ in np.arange(52,117,5)]+[P(u_,v_) for u_ in(60,66) for v_ in np.arange(20,110,6.5)]
site['pol']=[[round(a_,2),round(b_,2)] for a_,b_ in pol]
for fn,S in(('shadow',np.array(c['sun'])),('shadowE',sun_(15,285)),('shadowM',sun_(15,78))):
    im=np.array(Image.open(f'presite/{fn}.webp').convert('L')).astype(np.float32)/255;h_,w_=im.shape;xx,zz=grid(w_,h_);q=(X1-X0)/w_;c_=np.clip((-clear(xx,zz)+1)/2,0,1).astype(np.float32);far_=np.clip((-rect(xx,zz,-40,60,-25,150))/3,0,1);im=im*(1-c_)+c_*.945
    sh=np.zeros_like(im);kx,kz=-S[0]/S[1],-S[2]/S[1];K=4;pt=lambda a_,b_:(int(((a_-X0)/q-.5)*256),int(((b_-Z0)/q-.5)*256))
    for o in B:
        C_,S_=np.cos(o['a']),np.sin(o['a']);cs=[(o['x']+C_*p_*o['w']/2+S_*r_*o['d']/2,o['z']-S_*p_*o['w']/2+C_*r_*o['d']/2) for p_,r_ in((-1,-1),(1,-1),(1,1),(-1,1))];hh=min(o['h'],15 if fn=='shadow' else 12);pts=[pt(*p_) for p_ in cs]+[pt(a_+kx*hh*.72,b_+kz*hh*.72) for a_,b_ in cs];cv2.fillConvexPoly(sh,cv2.convexHull(np.array(pts)),1.,cv2.LINE_AA,8)
    for a_,b_,k,s in new+[(a_,b_,0,.2) for a_,b_ in pol]:
        for f_ in np.linspace(.04,.97,10): r=max(.35,RD[k]*s*(1-abs(f_-.58)*1.15) if f_>.24 else .35);cv2.circle(sh,(int(((a_+kx*HT[k]*s*f_-X0)/q-.5)*16),int(((b_+kz*HT[k]*s*f_-Z0)/q-.5)*16)),max(4,int(r/q*16)),.85 if f_>.24 else .5,-1,cv2.LINE_AA,4)
    sh=cv2.GaussianBlur(sh,(0,0),.7);im=np.minimum(im,1-sh);Image.fromarray((np.round(im*20)*12.75).astype(np.uint8)).save(fn+'.webp',lossless=True,quality=100,method=6)
json.dump(site,open('site.json','w'));print(len(B),'buildings')
