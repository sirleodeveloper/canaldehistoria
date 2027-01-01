# tira.py video.mp4 saida.jpg ini fim passo -> tira de quadros do vídeo pronto
import cv2,sys,numpy as np
v,o,a,b,p=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6]); c=cv2.VideoCapture(v); I=[]
for t in np.arange(a,b,p):
    c.set(1,round(t*30)); ok,f=c.read()
    if ok: f=cv2.resize(f,(240,427),interpolation=3); cv2.putText(f,'%.2f'%t,(6,20),0,.55,(0,0,0),3); cv2.putText(f,'%.2f'%t,(6,20),0,.55,(255,)*3,1); I.append(f)
while len(I)%8: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+8]) for i in range(0,len(I),8)]))
