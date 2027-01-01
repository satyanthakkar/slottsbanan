import numpy as np,cv2,subprocess,os
W,H=4096,1096
for n,a,q in(('clear',('3.1','8.4','.605','0'),91),('over',('3.1','8.4','.5','1'),88),('even',('5.2','2.7','.525','2'),91)):
    x=np.frombuffer(subprocess.run(['./sky2',str(W),str(H),*a],capture_output=True).stdout,np.float32).reshape(H,W,3);p=np.clip(x/(1+.35*x),0,1)**(1/2.2);rng=np.random.default_rng(1)
    u=np.clip(p*255+rng.uniform(-.5,.5,p.shape),0,255).round().astype(np.uint8)[...,::-1];cv2.imwrite(f'sky_{n}.webp',u,[cv2.IMWRITE_WEBP_QUALITY,q]);print(n,x.mean((0,1)),x.max(),os.path.getsize(f'sky_{n}.webp'))
