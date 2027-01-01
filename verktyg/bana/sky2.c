// Raymarched summer sky -> equirect. rows: elevation 90..-6 ; cols azimuth
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
typedef struct{float x,y,z;}v3;
static inline float fr(float x){return x-floorf(x);}
static unsigned h3(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u*3u;h=(h^(h>>13))*1274126177u;h^=h>>16;h=h*2246822519u;return h^(h>>13);}
static float n3(float x,float y,float z){int X=floorf(x),Y=floorf(y),Z=floorf(z);float a=x-X,b=y-Y,c=z-Z;a=a*a*a*(a*(a*6-15)+10);b=b*b*b*(b*(b*6-15)+10);c=c*c*c*(c*(c*6-15)+10);
#define H(i,j,k) (h3(X+i,Y+j,Z+k)*2.3283064e-10f)
float l=(H(0,0,0)*(1-a)+H(1,0,0)*a)*(1-b)+(H(0,1,0)*(1-a)+H(1,1,0)*a)*b,u=(H(0,0,1)*(1-a)+H(1,0,1)*a)*(1-b)+(H(0,1,1)*(1-a)+H(1,1,1)*a)*b;return l*(1-c)+u*c;}
static float fbm(float x,float y,float z,int o){float s=0,a=.5,t=0;for(int i=0;i<o;i++){s+=a*n3(x,y,z);t+=a;a*=.5;x=x*2.03f+11.3f;y=y*2.03f+5.1f;z=z*2.03f+7.7f;}return s/t;}
#define B0 1100.f
#define B1 2500.f
static float SX=3.1f,SZ_=8.4f,CV=.505f;
static float dens(float x,float y,float z,int o){
 float h=(y-B0)/(B1-B0);if(h<0||h>1)return 0;
 float c=fbm(x/2600+SX,.5f,z/2600+SZ_,3);float cov=(c-CV)*5.2f; // coverage
 if(cov<0)return 0; if(cov>1)cov=1;
 float top=.18f+.82f*cov;float g=fminf(1,h/.07f)*fmaxf(0,1-powf(h/top,2.2f));if(g<=0)return 0;
 float n=fbm(x/620,y/480,z/620,o);float bil=1-fabsf(2*n-1);n=.65f*n+.35f*bil*.6f;
 float e=o>5?fbm(x/120,y/95,z/120,4)-.5f:0; float d=n+.42f*cov*g-.60f-.13f*fabsf(e)*2.2f+.03f; d*=g; return d>0?fminf(d*6.f,1):0;}
int main(int c,char**v){int W=atoi(v[1]),Hh=atoi(v[2]);SX=atof(v[3]);SZ_=atof(v[4]);CV=atof(v[5]);int M=atoi(v[6]);float sx=.70,sy=M==2?.195f:.66f,sz=-.20;float l=sqrtf(sx*sx+sy*sy+sz*sz);sx/=l;sy/=l;sz/=l;
 float*o=malloc(12l*W*Hh);
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<Hh;j++)for(int i=0;i<W;i++){
  float el=(90-96.f*(j+.5f)/Hh)*M_PI/180,az=(i+.5f)/W*2*M_PI-M_PI;float x=cosf(el)*sinf(az),y=sinf(el),z=-cosf(el)*cosf(az);
  float mu=x*sx+y*sy+z*sz,ya=fmaxf(y,0.f);
  // clear sky, Preetham-like hand fit
  float hz=expf(-ya*5.5f),hz2=expf(-ya*16.f);
  float R=.115f+.36f*hz+.20f*hz2,G=.235f+.42f*hz+.14f*hz2,B=.56f+.40f*hz+.04f*hz2;
  float zen=1.f-.18f*ya;R*=zen;G*=zen;B*=zen;
  float mie=powf(fmaxf(0,mu),6)*.18f+powf(fmaxf(0,mu),48)*.5f+powf(fmaxf(0,mu),600)*3.f;R+=mie*1.f;G+=mie*.93f;B+=mie*.80f;
  if(M==2){ // golden evening
   float caz=(x*sx+z*sz)/(sqrtf(x*x+z*z)*sqrtf(sx*sx+sz*sz)+1e-5f);float w=powf(.5f+.5f*caz,2.2f);float h1=expf(-ya*4.2f),h2=expf(-ya*11.f);
   R=.085f+h1*(.20f+.42f*w)+h2*(.22f+.55f*w);G=.150f+h1*(.20f+.22f*w)+h2*(.13f+.20f*w);B=.315f+h1*(.24f-.06f*w)+h2*(.10f-.10f*w);
   float m2=powf(fmaxf(0,mu),5)*.26f+powf(fmaxf(0,mu),40)*.55f+powf(fmaxf(0,mu),500)*3.5f;R+=m2;G+=m2*.66f;B+=m2*.30f;}
  float r=R,g=G,b=B;
  if(M==1){ // closed stratocumulus deck
   float t=1500/(ya+.045f),X=x*t/1000,Z=z*t/1000;float a=fbm(X*.55f+3,1.7f,Z*.55f+9,7),q=fbm(X*1.7f+a*2,5.3f,Z*1.7f,6),l=fbm(X*.13f,8.1f,Z*.13f,3);float d=.55f*a+.25f*q+.35f*l;d=(d-.575f)*2.9f;float f=fminf(1,ya*5.f);d*=f*.9f;
   float k=.60f+d*.55f;k=fmaxf(.30f,fminf(1.02f,k));float gl=powf(fmaxf(0,mu),4)*.20f;float h1=expf(-ya*7.f);r=k*.86f+gl+.10f*h1;g=k*.915f+gl*.97f+.10f*h1;b=k*1.0f+gl*.92f+.09f*h1;
   float*p=o+3l*(j*(long)W+i);p[0]=r;p[1]=g;p[2]=b;continue;}
  // cirrus
  if(y>.02f){float t=8000/(y+.03f);float X=x*t/1000,Z=z*t/1000;float w=fbm(X*.10f+Z*.03f+2,1.3f,Z*.42f-X*.1f,6);float w2=fbm(X*.05f,4.f,Z*.05f,3);float a=fmaxf(0,w*1.0f+w2*.9f-1.02f)*1.5f;a=fminf(a,.42f)*fminf(1,y*6);if(M==2){float w=.5f+.5f*mu;r+=(1.15f*w+.25f-r)*a;g+=(.66f*w+.22f-g)*a;b+=(.42f*w+.28f-b)*a;}else{r+=(1.05f-r)*a;g+=(1.07f-g)*a;b+=(1.1f-b)*a;}}
  if(y>.022f){float t0=B0/y,t1=B1/y;if(t0<42000){int N=(int)(56+40*(1-y));if(t1>t0+16000)t1=t0+16000;float dt=(t1-t0)/N;float T=1,cr=0,cg=0,cb=0;float jit=h3(i,j,7)*2.3283064e-10f;
   float ph=.62f+.38f*(.7f*(1-.55f*.55f)/powf(1+.55f*.55f-1.1f*mu,1.5f)*.55f+.3f);
   for(int k=0;k<N&&T>.02f;k++){float t=t0+(k+jit)*dt;float px=x*t,py=y*t,pz=z*t;float d=dens(px,py,pz,6);if(d<=0)continue;
     float od=0,s=45;for(int q=0;q<6;q++){od+=dens(px+sx*s,py+sy*s,pz+sz*s,4)*s*.9f;s*=1.75f;}
     float L=.80f*expf(-od*.0085f)+.30f*expf(-od*.0018f);float pw=1-expf(-d*dt*.03f);L*=.68f+.32f*pw;float h=(py-B0)/(B1-B0);
     float amb=.44f+.42f*h; float Lr=L*1.72f*ph+amb*.89f,Lg=L*1.66f*ph+amb*.94f,Lb=L*1.55f*ph+amb*1.01f;
     if(M==2){Lr=L*1.95f*ph+amb*.40f;Lg=L*1.12f*ph+amb*.37f;Lb=L*.58f*ph+amb*.47f;}
     float a=1-expf(-d*dt*.018f);cr+=T*a*Lr;cg+=T*a*Lg;cb+=T*a*Lb;T*=1-a;}
   float fog=1-expf(-t0/22000.f);float A=1-T;cr=cr*(1-fog)+A*R*fog;cg=cg*(1-fog)+A*G*fog;cb=cb*(1-fog)+A*B*fog;r=r*T+cr;g=g*T+cg;b=b*T+cb;}}
  float*p=o+3l*(j*(long)W+i);p[0]=r;p[1]=g;p[2]=b;}
 fwrite(o,12,(long)W*Hh,stdout);return 0;}
