import cv2,sys,glob,numpy as np
F=sys.argv[2:] or sorted(glob.glob('med/*.jpg')); L=[]
for f in F:
    i=cv2.imread(f)
    if i is None: print('x',f); continue
    print(f,i.shape); k=min(480/i.shape[1],360/i.shape[0]); i=cv2.resize(i,None,fx=k,fy=k,interpolation=3); c=np.zeros((380,490,3),'u1'); c[:i.shape[0],:i.shape[1]]=i; cv2.putText(c,f[4:-4],(6,372),0,.6,(0,255,255),1); L.append(c)
while len(L)%4: L.append(np.zeros((380,490,3),'u1'))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(L[i:i+4]) for i in range(0,len(L),4)]))
