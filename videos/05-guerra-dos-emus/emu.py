"""Emu articulado: a foto do emu de Londres (c. 1860) separada em corpo, pescoço, cabeça, coxa e canela.
emu(h, pesc, cab, a, b, quepe): h = altura em px do emu em pé; ângulos em graus, positivo = para a frente (direita).
a e b = (coxa, canela) da perna da frente e da perna de trás. Devolve RGBA em tela quadrada, com o quadril sempre no mesmo ponto."""
import cv2,numpy as np
from functools import lru_cache
from colagem import ler,D,sepia
Q=(710,1330); N=(1292,1040); CB=(1290,600); J=(728,1625)       # quadril, base do pescoço, nuca, junta da perna
PER=[(640,1300),(810,1300),(800,1385),(768,1480),(756,1550),(770,1600),(766,1800),(815,2000),(918,2110),(912,2160),(860,2150),(758,2122),(750,2050),(742,2000),(700,1700),(668,1600),(650,1480)]
def _pol(s,pts,r=2):
    m=np.zeros(s,'u1'); cv2.fillPoly(m,[np.int32(pts)],255,cv2.LINE_AA); return cv2.GaussianBlur(m.astype('f4')/255,(0,0),r)
@lru_cache(None)
def _p():
    i=ler(str(D/'rec/emu.png')); a=i[...,3]; s=a.shape; c=i[...,:3].copy(); g=c@np.array([.3,.59,.11],'f4'); z=np.clip((g-.24)/(.74-.24),0,1)[...,None]
    c=np.array([.13,.075,.045])+(np.array([.98,.84,.62])-np.array([.13,.075,.045]))*z**.92
    cabeca=_pol(s,[(1200,380),(1500,380),(1500,560),(1335,575),(1345,640),(1235,640),(1200,560)])
    pes=_pol(s,[(1225,560),(1345,560),(1480,760),(1480,1040),(1400,1120),(1330,1150),(1265,1130),(1222,1060),(1225,760)],9)
    corpo=_pol(s,[(60,780),(900,780),(1180,960),(1240,975),(1310,1000),(1375,1070),(1400,1150),(1400,1420),(800,1420),(640,1396),(430,1396),(300,1520),(60,1520)])
    co=_pol(s,[(640,1300),(815,1300),(800,1385),(768,1480),(758,1550),(772,1600),(764,1650),(728,1668),(692,1650),(676,1600),(674,1500),(660,1420)]); ca=_pol(s,[(674,1590),(690,1572),(764,1572),(774,1600)]+[p for p in PER if p[1]>1600 and p!=(668,1600)])
    # a coxa precisa de pena por dentro do corpo: copia o que há ali
    f=lambda m:np.dstack([c,a*m]).astype('f4'); return dict(cabeca=f(cabeca),pes=f(pes),corpo=f(corpo),coxa=f(co),canela=f(ca))
def _rot(p,ang): q=np.radians(-ang); R=np.array([[np.cos(q),-np.sin(q)],[np.sin(q),np.cos(q)]]); return np.c_[R,np.array(p)-R@np.array(p)]
def _mul(a,b): return np.r_[a,[[0,0,1]]][:2]@np.r_[b,[[0,0,1]]]
TAM=2700; OX,OY=560,330                                        # tela e deslocamento da foto dentro dela
def emu(h,pesc=0,cab=0,a=(0,0),b=(-14,10),quepe=None,corpo=0,tom=1.,jan=(0,0,2700,2700)):
    k=h/1730.; x0,y0,x1,y1=jan; S=np.array([[k,0,(OX-x0)*k],[0,k,(OY-y0)*k]]); n,m=int((x1-x0)*k),int((y1-y0)*k); o=np.zeros((m,n,4),'f4'); P=_p()
    def cola(i,M,l=1.):
        g=i.copy(); g[...,:3]*=l*g[...,3:]; g=cv2.warpAffine(g,np.float32(_mul(S,M)),(n,m),flags=cv2.INTER_AREA if k<.6 else 1); o[:]=o*(1-g[...,3:])+g
    C=_rot(Q,-corpo)
    for (x,y),l in((b,.66),(a,1.)): x1=_mul(C,_rot(Q,x)); cola(P['canela'],_mul(x1,_rot(J,y)),l*tom); cola(P['coxa'],x1,l*tom)
    G=_mul(C,_rot(N,-pesc)); cola(P['pes'],G,tom); cola(P['corpo'],C,tom); K=_mul(G,_rot(CB,-cab)); cola(P['cabeca'],K,tom)
    if quepe is not None:                                        # quepe: centro da base na cabeça
        H,W=quepe.shape[:2]; e=345/W; M=_mul(K,_mul(np.array([[1,0,1318],[0,1,444.]]),_mul(_rot((0,0),4),np.array([[e,0,-W*e*.5],[0,e,-H*e*.86]])))); cola(quepe,M)
    o[...,:3]/=np.maximum(o[...,3:],1e-3); return np.clip(o,0,1)
@lru_cache(None)
def quepe():
    i=ler('soldados.jpg')[1040:1130,1600:1770]; p=[(13,28),(22,20),(90,12),(146,14),(151,27),(143,45),(143,58),(130,70),(114,72),(34,62),(32,40)]; i=cv2.resize(i,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); m=_pol(i.shape[:2],np.array(p)*3,2); g=np.clip((i[...,:3].mean(2)-.10)/.45,0,1)[...,None]**.75
    c=np.array([.10,.10,.05])+(np.array([.66,.60,.36])-np.array([.10,.10,.05]))*g; f=_pol(m.shape,np.array([(33,44),(90,50),(147,50),(147,62),(116,74),(33,64)])*3,2)[...,None]; c=c*(1-f)+np.array([.62,.10,.08])*(.45+.8*g)*f; x=[x for x in np.where(m>.5)]; return np.dstack([c,m]).astype('f4')[x[0].min():x[0].max()+1,x[1].min():x[1].max()+1]
