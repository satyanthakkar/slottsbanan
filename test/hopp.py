import b2,base64,sys
def f(pg):
    pg.evaluate('''()=>{window.J=(n,f,keep)=>{const g=G_,e=g.R.domElement,c=document.createElement('canvas');c.width=130;c.height=220;const x=c.getContext('2d',{willReadFrequently:true});let T=(window.TT0=(window.TT0||9e5)+1e5),o=null;const D=[];window.shots={};let prev=null;for(let i=0;i<n;i++){const st=g.G.st;f&&f(i);T+=33;g.tick(T);x.drawImage(e,0,0,130,220);const d=x.getImageData(0,0,130,220).data,a=new Float32Array(28600);let m=0,df=0;for(let k=0;k<a.length;k++){a[k]=(d[k*4]*.3+d[k*4+1]*.59+d[k*4+2]*.11)/2.55;m+=a[k];if(o)df+=Math.abs(a[k]-o[k])}D.push([i,m/28600,df/28600,g.G.st,g.cp.toArray()]);o=a}
    const out=[];for(let i=2;i<n-1;i++){const s=D[i][2],nb=Math.max(.25,(D[i-1][2]+D[i+1][2])/2),mv=Math.hypot(...D[i][4].map((v,k)=>v-D[i-1][4][k])),mp=Math.hypot(...D[i-1][4].map((v,k)=>v-D[i-2][4][k]));if(s>nb*2.2&&s>1)out.push('ruta '+i+' '+D[i-1][3]+'>'+D[i][3]+' ändring '+s.toFixed(1)+' mot '+nb.toFixed(1)+' kamera '+mv.toFixed(2)+'/'+mp.toFixed(2));if(D[i][1]<D[i-1][1]-8&&D[i][1]<D[i+1][1]-3)out.push('MÖRK ruta '+i+' '+D[i][3]+' '+D[i][1].toFixed(0))}return out.slice(0,12).join('\\n   ')||'inga hopp'};const q=G_.gq;q.frame=()=>{};}''')
    T=[
    ('filmtur',"clean();G_.fly();G_.dpick(4);P(10)",45,"null")]
    for n,js,k,fn in T:
        pg.evaluate("()=>{G_.joy.x=G_.joy.y=0;G_.stick.r=[0,0];"+js+"}");print(n,'\n  ',pg.evaluate(f"()=>J({k},{fn})"),flush=True)
if __name__=='__main__': b2.sess(f,160,270)
