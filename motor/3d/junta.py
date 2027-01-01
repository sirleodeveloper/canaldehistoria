import cv2,numpy as np,sys,glob
r=[]
for a in sys.argv[1:]:
  k,*f=a.split(':'); fs=[f'pv/{k}/{int(x):04d}.jpg' for x in f[0].split(',')] if f else sorted(glob.glob(f'pv/{k}/*.jpg'))[-1:]
  for p in fs:
    i=cv2.imread(p)
    if i is not None: i=cv2.resize(i,(432,768)); cv2.putText(i,p[3:-4],(8,20),0,.5,(0,255,255),1); r.append(i)
n=min(len(r),5) if len(r)!=6 else 6; r+= [r[0]*0]*((-len(r))%n); cv2.imwrite('a.jpg',np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]))
