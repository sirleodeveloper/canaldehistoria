import cv2,numpy as np
import sys; c=cv2.VideoCapture(sys.argv[1] if len(sys.argv)>1 else 'r/v.mp4'); p=None; d=[]
while 1:
    o,f=c.read()
    if not o: break
    f=cv2.resize(f,(108,192),interpolation=3).astype('f4'); d.append(0 if p is None else np.abs(f-p).mean()); p=f
d=np.array(d); m=np.array([np.median(d[max(0,i-6):i+7]) for i in range(len(d))]); r=d/(m+.6)
print(len(d),'max',d.max().round(1)); print([(round(i/30,2),round(float(d[i]),1),round(float(r[i]),1)) for i in np.argsort(-d)[:14]]); print('picos isolados',[(round(i/30,2),round(float(d[i]),1)) for i in np.nonzero((r>2.6)&(d>3))[0]]); print('parado',round((d<.25).mean()*100),'%')
