"""Recortes de tesoura do vídeo 3: fotos reais viram peças de papel (rec/*.png)."""
import cv2,numpy as np
from pathlib import Path
D=Path(__file__).parent; R=D/'rec'; AR=D/'arte'
def poli(im,pts,e=8):
    h,w=im.shape[:2]; a=np.zeros((h,w),'u1'); cv2.fillPoly(a,[np.int32(np.array(pts)*e)],255,cv2.LINE_AA,3); return cv2.GaussianBlur(a,(0,0),1.5)
def grab(im,rect,it=6,e=900):
    k=e/max(im.shape[:2]); s=cv2.resize(im,None,fx=k,fy=k,interpolation=3); m=np.zeros(s.shape[:2],'u1'); cv2.grabCut(s,m,tuple(int(v*k) for v in rect),np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_RECT)
    a=((m==1)|(m==3)).astype('u1'); n,l,st,_=cv2.connectedComponentsWithStats(a); a=(l==1+st[1:,4].argmax()).astype('u1')
    c,_=cv2.findContours(a,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); a[:]=0; cv2.drawContours(a,c,-1,1,-1)
    a=cv2.GaussianBlur(a.astype('f4'),(0,0),2); a=cv2.resize(a,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC); return np.clip((a-.5)*4+.5,0,1)*255
def grava(n,im,a): cv2.imwrite(str(R/n),np.dstack([im,a.astype('u1')]))
h=cv2.imread(str(R/'homem.png')); P=[(148,70),(150,58),(163,50),(164,37),(175,27),(190,22),(208,28),(221,45),(238,54),(245,68),(242,82),(228,93),(227,112),(240,128),(265,140),(283,155),(291,185),(292,215),(286,240),(281,260),(285,380),(286,402),(262,410),(260,500),(257,590),(250,630),(240,639),(222,632),(212,620),(209,560),(207,655),(190,660),(150,658),(105,648),(101,638),(115,631),(135,629),(150,617),(152,570),(147,470),(143,417),(108,412),(118,340),(125,285),(112,262),(108,240),(122,222),(133,185),(144,160),(172,138),(174,118),(177,101),(155,95),(141,85)]
grava('homem_rec.png',h,poli(h,[((x-91)/.493,(y-4)/.493) for x,y in P]))
p=cv2.imread(str(R/'policial.png')); Q=[(563,26),(600,19),(627,25),(628,45),(625,70),(620,95),(610,116),(640,133),(665,160),(690,183),(697,200),(690,218),(666,232),(662,250),(655,264),(650,267),(656,330),(659,385),(625,400),(590,412),(520,405),(510,395),(528,330),(540,285),(538,264),(520,240),(513,200),(512,165),(530,132),(562,112),(566,97),(555,82),(554,65),(561,58)]
grava('policial_rec.png',p,poli(p,[((x-489)/.4487,(y-4)/.4487) for x,y in Q]))
v=cv2.imread(str(AR/'peruggia.jpg')); H,W=v.shape[:2]; P=[(372,82),(400,73),(450,80),(500,98),(535,130),(555,165),(562,205),(560,255),(570,272),(566,310),(548,350),(532,352),(520,400),(512,430),(516,455),(570,470),(640,510),(700,548),(745,590),(770,640),(798,720),(798,875),(20,875),(40,790),(40,720),(75,640),(110,580),(160,545),(240,500),(310,455),(322,425),(318,400),(304,350),(290,346),(276,310),(274,262),(290,250),(284,215),(287,175),(305,140),(340,100)]; grava('peruggia.png',v,poli(v,P))
b=cv2.imread(str(AR/'bau.jpg')); H,W=b.shape[:2]; Q=[(845,157),(1060,105),(1180,110),(1555,128),(1735,142),(1752,148),(1755,205),(1767,215),(1765,295),(1755,395),(1730,430),(1610,598),(1400,570),(1200,530),(960,495),(870,480),(855,455),(845,380),(834,255),(822,235),(838,225),(838,165)]; grava('bau.png',b,poli(b,[((x-798)*2,y*2) for x,y in Q]))
m=cv2.imread(str(AR/'moldura.jpg')); g=m.max(2); f=(g<236).astype('u1'); f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((9,9))); f=cv2.morphologyEx(f,cv2.MORPH_OPEN,np.ones((15,15))); grava('moldura.png',m,cv2.GaussianBlur(f*255,(0,0),1.3))
T=[]
for n in('homem_rec','policial_rec','peruggia','bau','moldura'):
    i=cv2.imread(str(R/f'{n}.png'),-1).astype('f4'); a=i[...,3:]/255; o=i[...,:3]*a+np.array([60,160,60])*(1-a); T.append(cv2.resize(o,(int(700*o.shape[1]/o.shape[0]),700),interpolation=3))
cv2.imwrite(str(D/'quadros/_rec.jpg'),np.hstack(T))
