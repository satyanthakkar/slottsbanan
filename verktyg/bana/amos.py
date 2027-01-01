import cv2,numpy as np,glob,itertools,pickle,re
src=open('mosaic.py').read();D=sorted(glob.glob('/tmp/claude-tool-results/*/'))
def find(q):
    for d in D:
        g=glob.glob(d+f'*-{q}-*')
        if g: return cv2.imread(g[0])
M=eval(re.search(r'^M=(\{.*?\})$',src,re.M|re.S).group(1))
miss=[]
for h,(a,b) in M.items():
    A,B=find(a),find(b)
    if A is None or B is None: miss.append(h);continue
    cv2.imwrite(f'h{h}.png',np.vstack([A[:996],B]))
print('missing',miss)
N={1:('647rmp','xsxh6i'),2:('g825vy','buz3kx'),3:('mxvi8m','qt6wh0'),4:('fklr2v','0emjh9'),5:('83lo8j','ahyldg'),6:('t5uy6m','px7jkj'),7:('0zqaq2','mpcccj'),8:('37r7qb','duclxr'),9:('eerrlq','d81pv3')}
for h,(a,b) in N.items():
    A,B=find(a),find(b);cv2.imwrite(f'ang{h}.png',np.vstack([A[:995],B]))
    print(h,A.shape,B.shape)
cv2.imwrite('angO.png',np.vstack([find('89inpj')[:909],find('pr64wu')]))
