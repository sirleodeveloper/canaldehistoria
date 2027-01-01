# recortes: moeda, medalhão, fuzil, orador, carta, máscara do texto
import cv2,numpy as np
def sq(f,cx,cy,r,o,n=1400):
    i=cv2.imread('med/'+f); q=i[int(cy-r):int(cy+r),int(cx-r):int(cx+r)]; cv2.imwrite(f'arte/{o}.png',cv2.resize(q,(n,n),interpolation=3))
def circ(f,o):   # acha o círculo dourado pela saturação
    i=cv2.imread('med/'+f); s=cv2.resize(i,None,fx=.25,fy=.25,interpolation=3); h=cv2.cvtColor(s,cv2.COLOR_BGR2HSV); m=((h[...,1]>95)&(h[...,0]<35)).astype('u1'); c=max(cv2.findContours(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),'u1')),0,2)[0],key=cv2.contourArea); (x,y),r=cv2.minEnclosingCircle(c); print(o,x*4,y*4,r*4,i.shape); return x*4,y*4,r*4
x,y,r=circ('moeda.jpg','moeda'); sq('moeda.jpg',x,y,r*1.0,'moeda')
circ('mosnier.jpg','medalhao')
f=cv2.imread('med/fuzil.jpg').astype('f4'); bg=cv2.GaussianBlur(f,(0,0),60); 
sq('mosnier.jpg',1033,1442,1012,'medalhao')
# fuzil: fundo cinza claro liso
f=cv2.imread('med/fuzil.jpg')[480:1020,180:3520]; g=f.astype('f4'); b=np.median(np.concatenate([g[:40],g[-40:]]),0); d=np.abs(g-b[None]).max(2); a=np.clip((d-14)/22,0,1); m=(a>.5).astype('u1'); n,l,s,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),'u1'))); k=1+np.argmax(s[1:,4]); a=a*cv2.GaussianBlur(cv2.dilate((l==k).astype('f4'),np.ones((5,5))),(0,0),1); print('fuzil',f.shape,s[k]); cv2.imwrite('arte/fuzil.png',np.dstack([f,(a*255).astype('u1')]))
