"""Recortes do vídeo 4: cada dançarino das gravuras vira uma peça de papel (rec/*.png).
O fundo é o papel ligado à borda da caixa sem cruzar traço de tinta. uso: recortes.py [nomes]"""
import cv2,sys,numpy as np
from pathlib import Path
D=Path(__file__).parent; R=D/'rec'; AR=D/'arte'
# nome: (arquivo, caixa x0,y0,x1,y1 em fração, chão em fração da caixa, fecha px, polígono opcional em fração da imagem)
P=dict(
 mulher=('beham5',(.035,.12,.235,.86),.97,9),
 homem5=('beham5',(.17,.10,.585,.90),.97,9),
 par6=('beham5',(.54,.08,.97,.92),.97,9),
 par7=('beham7',(.05,.05,.48,.90),.97,9),
 par8=('beham7',(.50,.12,.95,.92),.97,9),
 par1=('beham1',(.05,.10,.50,.90),.97,9),
 par2=('beham1',(.49,.08,.96,.92),.97,9),
 par9=('beham9',(.04,.10,.47,.92),.97,9),
 par10=('beham9',(.49,.08,.96,.92),.97,9),
 par11=('beham11',(.03,.12,.49,.92),.97,9),
 durer=('durer',(.04,.12,.98,.90),.97,9),
 gaita=('gaita',(.18,.02,.80,.98),.97,9),
 tambor=('tambor',(.03,.06,.56,.96),.97,7),
)
TIRA=dict(gaita=[[(.775,0),(1,0),(1,1),(.775,1)]],tambor=[[(.60,0),(1,0),(1,.47),(.86,.47),(.84,.43),(.70,.40),(.64,.33),(.57,.30),(.60,.22)],[(.84,.44),(1,.44),(1,1),(.80,1),(.78,.90),(.84,.70)]])   # o que não é da figura
def faz(n):
    f,(x0,y0,x1,y1),ch,fe=P[n][:4]; im=cv2.imread(str(AR/f'{f}.jpg')); H,W=im.shape[:2]; c=im[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]; g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype('f4')
    fu=cv2.GaussianBlur(cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((41,41))),(0,0),20); t=(g<fu*.80).astype('u1'); k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(fe,fe)); t=cv2.morphologyEx(t,cv2.MORPH_CLOSE,k)
    h,w=t.shape; v=np.pad(1-t,1,constant_values=1); _,l=cv2.connectedComponents(v.astype('u1'),connectivity=4); bg=(l==l[0,0])[1:-1,1:-1]; m=(~bg).astype('u1'); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
    for q in TIRA.get(n,[]): cv2.fillPoly(m,[np.int32([(a*w,b*h) for a,b in q])],0)
    nn,l,st,ce=cv2.connectedComponentsWithStats(m); i=1+st[1:,4].argmax(); m=(l==i).astype('u1'); return c,m
def grava(n,c,m):
    a=cv2.GaussianBlur(m*255,(0,0),1.6); cv2.imwrite(str(R/f'{n}.png'),np.dstack([c,a]))
if __name__=='__main__':
    T=[]
    for n in sys.argv[1:] or P:
        c,m=faz(n); grava(n,c,m); a=m[...,None].astype('f4'); o=(c*a+(c*.35+np.array([40,110,40]))*(1-a)).clip(0,255).astype('u1'); h,w=c.shape[:2]; o=cv2.resize(o,(int(620*w/h),620),interpolation=3)
        for j in range(1,10): cv2.putText(o,str(j),(4,62*j),0,.5,(0,0,255),1); cv2.putText(o,str(j),(o.shape[1]*j//10,12),0,.5,(0,0,255),1); cv2.line(o,(0,62*j),(o.shape[1],62*j),(0,0,255),1); cv2.line(o,(o.shape[1]*j//10,0),(o.shape[1]*j//10,620),(0,0,255),1)
        cv2.putText(o,n,(20,40),0,.9,(0,0,255),2); T.append(o)
    L=[[]]; 
    for o in T:
        if sum(x.shape[1] for x in L[-1])+o.shape[1]>2400: L.append([])
        L[-1].append(o)
    z=[np.hstack(x) for x in L]; w=max(x.shape[1] for x in z); cv2.imwrite(str(D/'quadros/_rec.jpg'),np.vstack([np.pad(x,((0,0),(0,w-x.shape[1]),(0,0))) for x in z]))
