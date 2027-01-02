"""Solta a dançarina de Beham (1546) do par dela e divide em peças articuladas: corpo, braço e perna (rec/m_*.png).
mulher(h,be,bd,pe,pd): monta com ângulos dos braços e das pernas; o vestido é pintado de vermelho."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'motor'))
import cv2,numpy as np
D=Path(__file__).parent; K=.9635; W0,H0=1000,1400
def poli(p,b=1.2): m=np.zeros((H0,W0),'u1'); cv2.fillPoly(m,[np.int32(np.array(p)*8)],255,cv2.LINE_AA,3); return cv2.GaussianBlur(m,(0,0),b).astype('f4')/255
def corta():
    i=cv2.imread(str(D/'arte/beham5.jpg')); M=np.float32([[K,0,-52*K],[0,K,-215*K]]); c=cv2.warpAffine(i,M,(W0,H0),flags=cv2.INTER_AREA).astype('f4'); g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY)
    fu=cv2.GaussianBlur(cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((41,41))),(0,0),20); t=cv2.morphologyEx((g<fu*.8).astype('u1'),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(9,9))); v=np.pad(1-t,1,constant_values=1); _,l=cv2.connectedComponents(v,connectivity=4); m=cv2.morphologyEx((l!=l[0,0])[1:-1,1:-1].astype('u1'),cv2.MORPH_OPEN,cv2.getStructuringElement(2,(9,9))); m=cv2.GaussianBlur(m*255,(0,0),1.3).astype('f4')/255
    b=c.copy()
    for y in range(462,612): b[y,395:640]=c[int(round(466-(y-462)*.62)),395:640]                # corpete no lugar da mão dele
    z=poli([(405,505),(420,470),(610,462),(705,395),(700,470),(620,530),(600,600),(560,622),(440,600)],3)[...,None]; c2=c*(1-z)+b*z
    corpo=poli([(355,190),(370,120),(430,88),(500,85),(570,115),(590,190),(570,235),(548,262),(530,300),(600,318),(665,345),(712,392),(690,440),(640,480),(612,530),(604,590),(640,612),(735,572),(782,590),(775,625),(745,645),(822,722),(700,800),(700,862),(664,876),(664,940),(650,1030),(632,1104),(570,1125),(400,1122),(262,1108),(228,1076),(262,930),(380,790),(440,745),(395,742),(393,705),(378,675),(395,600),(428,585),(405,520),(385,500),(385,420),(360,350),(400,320),(412,262),(370,250)])
    ax=np.maximum(m,poli([(400,440),(700,400),(610,520),(600,620),(430,600)])); grava('corpo',c2,corpo*ax)
    grava('braco',c,poli([(385,338),(395,420),(390,505),(385,590),(340,605),(300,660),(210,735),(130,795),(65,785),(50,735),(50,680),(110,665),(175,672),(215,600),(240,545),(245,495),(290,480),(298,400),(325,360)])*np.maximum(m,poli([(330,360),(390,345),(392,500),(330,520)])))
    grava('perna',c,poli([(270,1085),(400,1085),(385,1130),(345,1195),(338,1250),(346,1290),(300,1294),(190,1284),(145,1262),(150,1232),(190,1218),(243,1222),(250,1196),(262,1180)])*m)
def grava(n,c,a): cv2.imwrite(str(D/f'rec/m_{n}.png'),np.dstack([c,a*255]).clip(0,255).astype('u1'))
_p={}
def peca(n):
    if n not in _p:
        i=cv2.imread(str(D/f'rec/m_{n}.png'),-1).astype('f4')/255; i=i[...,[2,1,0,3]]; g=np.clip((i[...,:3]@np.array([.3,.59,.11],'f4')-.2)/.56,0,1)**1.05; base=np.array([.97,.90,.75],'f4')
        o=np.array([.11,.07,.05])+(base-np.array([.11,.07,.05]))*g[...,None]
        r=dict(corpo=poli([(398,322),(440,352),(520,345),(530,302),(720,380),(830,720),(640,1130),(220,1110),(250,900),(375,760),(370,600),(380,500),(350,350)],2),braco=poli([(400,330),(400,600),(372,598),(300,575),(240,530),(240,480),(290,470),(290,340)],2),perna=poli([(130,1215),(245,1200),(260,1198),(340,1232),(360,1300),(130,1300)],2)*0)[n][...,None]
        ve=np.array([.11,.05,.04])+(np.array([.74,.16,.11])-np.array([.11,.05,.04]))*g[...,None]; o=o*(1-r)+ve*r; _p[n]=np.dstack([o.astype('f4'),i[...,3]])
    return _p[n]
def _gira(i,ang,px,py,qx,qy,esp=False,k=1.,T=(1500,1700),k0=1.):
    """gira a peça no pino (px,py) e leva o pino para (qx,qy)"""
    a=np.radians(ang); s=-1 if esp else 1; c,d=np.cos(a)*k,np.sin(a)*k; M=np.float32([[c*s,-d,qx-c*s*px+d*py],[d*s,c,qy-d*s*px-c*py]]); q=i.copy(); q[...,:3]*=q[...,3:]; return cv2.warpAffine(q,M*k0,(int(T[0]*k0),int(T[1]*k0)),flags=cv2.INTER_AREA if k0<.6 else cv2.INTER_LINEAR)
def mulher(h=1500,be=0.,bd=-120.,pe=0.,pd=-38.,inc=0.,corte=True):
    """be/bd: braços (graus), pe/pd: pernas, inc: tronco. Devolve RGBA numa tela 1500x1700 na escala h/1300"""
    k0=h/1300.; X,Y=250,200; G=lambda n,ang,p,q,esp=False:_gira(peca(n),ang,*p,q[0]+X,q[1]+Y,esp,1.,(1500,1700),k0)
    o=None
    for z in(G('perna',pd,(330,1060),(560,1040),True) if False else G('perna',pd,(330,1060),(590,1050)),G('perna',pe,(330,1060),(330,1060)),G('braco',bd,(350,390),(655,392),True),G('corpo',inc,(480,700),(480,700)),G('braco',be,(360,390),(360,390))):
        o=z if o is None else z+o*(1-z[...,3:])
    o[...,:3]/=np.maximum(o[...,3:],1e-3); return np.clip(o,0,1)
if __name__=='__main__':
    corta(); T=[]
    for a in((0,0,0,0),(0,-110,0,-35),(25,-140,-25,-60),(95,-100,8,-20)):
        o=mulher(900,*a); T.append(o[...,:3]*o[...,3:]+np.array([.55,.7,.5])*(1-o[...,3:]))
    cv2.imwrite(str(D/'quadros/_m.jpg'),(np.hstack(T)[...,::-1]*255).astype("u1"))
