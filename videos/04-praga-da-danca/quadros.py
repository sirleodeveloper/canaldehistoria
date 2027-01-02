"""Quadros parados do vídeo 4 (praga da dança, 1518). uso: quadros.py [nomes...]"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'motor'))
import colagem; from colagem import *
from mulher import mulher
PRETO=(.16,.12,.10); VM=(.60,.10,.08); MARFIM=(250,240,215); OCRE=(.80,.60,.28); VERDE=(.30,.38,.30)
colagem.PAG.update(a=('pagina.jpg',(.045,.235,.13,.49)),b=('pagina.jpg',(.045,.235,.48,.84)))
def grav(i,esc=(.11,.07,.05),cla=(.97,.90,.75),g0=.2,g1=.76,gm=1.05):
    """gravura em tinta escura sobre papel creme, com o papel limpo"""
    o=i.copy(); g=np.clip((cinza(i)-g0)/(g1-g0),0,1)[...,None]**gm; o[...,:3]=np.array(esc,'f4')+(np.array(cla,'f4')-np.array(esc,'f4'))*g; return o
_f={}
def fig(n,h=None,w=None,chao=True):
    """dançarino recortado da gravura"""
    if n not in _f: i=caixa(ler(str(D/f'rec/{n}.png'))); _f[n]=grav(i,g1=float(np.percentile(cinza(i)[i[...,3]>.9],88)))
    return tam(_f[n],w=w,h=h)
def est(n,y0,y1,x0,x1,w,g1=None,**k): i=ler(n); H,Q=i.shape[:2]; c=tam(area(i,y0*H,y1*H,x0*Q,x1*Q),w=w); return grav(c,g1=g1 or float(np.percentile(cinza(c),85)),**k)
def ela(h,*a,b=12,s=3,**k): return recorte(caixa(mulher(h,*a,**k),.3),b,s)
def xis(w,cor=VM,e=40,s=1):
    z=np.zeros((w,w),'u1'); [cv2.line(z,(e,e+j),(w-e,w-e-j),255,e,cv2.LINE_AA) if q else cv2.line(z,(w-e,e),(e+j,w-e),255,e,cv2.LINE_AA) for q,j in((1,14),(0,20))]
    return np.dstack([np.ones((w,w,3),'f4')*np.array(cor,'f4'),np.clip(z/255*(.76+.45*ruido(w,w,8,s,2)),0,1).astype('f4')]).astype('f4')
def tabuas(w,h,n=5,cor=(.52,.36,.21)):
    """palco de madeira pintado"""
    o=np.ones((h,w,3),'f4')*np.array(cor,'f4'); yy,xx=np.mgrid[0:h,0:w].astype('f4'); v=cv2.resize(ruido(h,w//24+2,9,3,3),(w,h),interpolation=cv2.INTER_CUBIC); o*=(.72+.55*v)[...,None]
    for j in range(n): y=h*j/n; o*=(1-.55*np.exp(-np.abs(yy-y)/4))[...,None]; x=(j*.37+.2)%1*w; o*=(1-.5*np.exp(-np.abs(xx-x)/3)*((yy>y)&(yy<y+h/n)))[...,None]
    return cartao(np.clip(o,0,1),8,6)
B=(18,30,28,.55)
def q1a():
    t=jornal(11,.55,'ab',-1.5); cola(t,guache(960,1420,OCRE,5),540,900); cola(t,gira(ela(1420,0,-125,-10,-45),-6),540,900,B); cola(t,tira('1518',230,ang=-3,mx=70),330,1610); salva(t,'01a-uma-mulher-danca')
def q1b():
    t=jornal(11,.55,'ab',-1.5); cola(t,guache(960,1420,VERDE,5),540,900)
    for j,(a,x,al) in enumerate((((60,-95,-25,-15),330,.30),((25,-140,10,-70),470,.5))): i=ela(1420,*a); i[...,3]*=al; cola(t,gira(i,8-9*j),x,900,None)
    cola(t,gira(ela(1420,95,-105,8,-50),5),610,900,B); cola(t,tira('Sem parar',170,ang=-3,mx=64),540,1630); salva(t,'01b-nao-consegue-parar')
def q2a():
    t=jornal(21,.5,'ba',2); c=est('cidade.jpg',.10,.90,.30,.86,1500); h=c.shape[0]; cola(t,gira(cartao(c[:, :1500],26,7),-1.5),540,900,B); cola(t,tira('Estrasburgo',160,ang=-3,mx=60),500,360); cola(t,tira('Julho',130,CREME,VM,2,mx=54),760,1480); salva(t,'02a-estrasburgo')
def q2b():
    t=jornal(22,.55,'ab',-2); cola(t,guache(900,1460,VERDE,9),540,900); cola(t,recorte(fig('gaita',h=1380),13,3),540,900,B); cola(t,xis(820),540,820,None); cola(t,tira('Sem música',160,ang=-3,mx=60),540,1640); salva(t,'02b-sem-musica')
def q2c():
    t=jornal(23,.55,'ba',1.5); cola(t,guache(1000,900,OCRE,5),540,1010); cola(t,gira(ela(1180,70,-60,-10,-25),82),540,1160,B); cola(t,tira('Dias seguidos',140,ang=-3,mx=56),540,500); salva(t,'02c-cai-de-cansaco')
def q3a():
    t=jornal(31,.55,'ab',-1.5); cola(t,guache(1000,1500,OCRE,5),540,930)
    for n,x,y,h,r in(('par1',230,560,620,-3),('par2',800,560,640,3),('par9',240,1060,660,2),('par6',860,1080,660,-3)): cola(t,gira(recorte(fig(n,h=h),9,3),r),x,y,(10,18,18,.5))
    cola(t,gira(ela(1020,95,-105,-10,-45),-4),540,1130,B); cola(t,tira('Mais de 30',170,ang=-3,mx=60),540,1690); salva(t,'03a-mais-de-trinta')
def q3b():
    t=jornal(32,.55,'ab',-1.5); N=['par1','par2','par9','par6','par10','par11','homem5','durer']; r=np.random.default_rng(4)
    for l in range(7):
        h=250+38*l
        for j in range(7): x=-40+j*(150+28*l)+(l%2)*70-l*22; cola(t,gira(recorte(fig(N[(j*3+l*5)%8],h=h),5,j),r.uniform(-5,5)),x,330+l*190,(6,12,10,.5))
    cola(t,ela(420,95,-105,-10,-45,b=6),560,900,(8,14,12,.5)); cola(t,tira('Talvez 400',190,CREME,VM,-3,mx=66),540,1640); salva(t,'03b-talvez-quatrocentos')
def q4a():
    t=jornal(41,.5,'ba',2); c=est('medico.jpg',.02,.86,.03,.70,960); cola(t,gira(cartao(c,26,7),-1.5),540,860,B); cola(t,tira('Sangue quente',132,CREME,VM,-3,mx=60),540,1620); salva(t,'04a-os-medicos')
def q4b():
    t=jornal(41,.5,'ba',2); p=papel(8,800,1120,(1.,.93,.77)); cola(t,gira(cartao(p,16,8),3),540,900,B)
    for s,px,c,y in(('Receita',130,TINTA,560),('DANÇAR',190,VERM,850),('MAIS!',210,VERM,1060)): cola(t,gira(texto(s,px,c),3),540+(900-y)*.05,y,None)
    cv2.circle(t,(690,1330),74,(.50,.07,.06),-1,cv2.LINE_AA); cv2.circle(t,(690,1330),52,(.62,.12,.09),5,cv2.LINE_AA); salva(t,'04b-a-receita')
def q4c():
    t=jornal(43,.55,'ab',-1.5); cola(t,guache(1040,1100,OCRE,5),540,760); cola(t,recorte(fig('par2',h=700),10,3),300,900,B); cola(t,recorte(fig('par11',h=720),10,3),800,900,B); cola(t,tabuas(1060,470),540,1480,B); cola(t,recorte(fig('gaita',h=820),11,3),250,1180,B); cola(t,recorte(fig('tambor',h=800),11,3),800,1190,B); cola(t,ela(700,95,-105,-10,-45),530,1090,B); cola(t,tira('Palco e músicos',124,ang=-3,mx=54),540,330); salva(t,'04c-o-palco')
def q5a():
    t=jornal(51,.55,'ba',-2); cola(t,guache(1000,1300,(.34,.10,.09),9),540,980)
    for n,x,y,h,r in(('par6',300,760,620,62),('par9',800,980,640,-70)): cola(t,gira(recorte(fig(n,h=h),10,3),r),x,y,B)
    cola(t,gira(ela(1000,70,-60,-10,-25),84),520,1360,B); cola(t,tira('Só piorou',180,CREME,PRETO,-3,mx=64),540,350); salva(t,'05a-so-piorou')
def q5b():
    t=jornal(52,.55,'ab',1.5); c=est('morte.jpg',.275,.765,.13,.84,1020); cola(t,gira(cartao(c,22,7),-1.5),540,830,B); cola(t,tira('Quantas mortes?',112,ang=-3,mx=54),540,1420); cola(t,tira('Ninguém sabe',130,CREME,PRETO,2,mx=54),580,1620); salva(t,'05b-quantas-mortes')
def q6a():
    t=jornal(61,.5,'ba',-1.5); c=est('epidemia.jpg',.02,.97,.36,.99,1010,g1=.95); cola(t,gira(cartao(c,24,7),1.2),540,840,B); cola(t,tira('PROIBIDO DANÇAR',104,CREME,VM,-4,mx=54),540,1590); salva(t,'06a-proibido')
def altar(w,ab=1.):
    i=ler('altar.jpg'); H,Q=i.shape[:2]; c=i[int(.10*H):int(.935*H),int(.16*Q):int(.85*Q)]; m=(c.max(2)-c.min(2)>.13)|(cinza(c)<.30); m=cv2.morphologyEx(m.astype('u1'),cv2.MORPH_CLOSE,np.ones((25,25))); n,l,st,_=cv2.connectedComponentsWithStats(m); m=(l==1+st[1:,4].argmax()).astype('u1'); k,_=cv2.findContours(m,0,1); m[:]=0; cv2.drawContours(m,k,-1,1,-1)
    return tam(np.dstack([np.clip(c*1.15,0,1),cv2.GaussianBlur(m*255,(0,0),1.5).astype('f4')/255]).astype('f4'),w=w)
def q6b():
    t=jornal(62,.55,'ab',2); cola(t,guache(1000,1240,VERDE,9),540,820); cola(t,recorte(altar(980),12,3),540,800,B)
    for n,x,h in(('par8',190,520),('par10',880,540)): cola(t,recorte(fig(n,h=h),9,3),x,1440,B)
    cola(t,ela(560,0,0,-5,-5,b=9),540,1440,B); cola(t,tira('São Vito',160,ang=-3,mx=60),540,1740); salva(t,'06b-altar-do-santo')
def sapato(h,ang=0,esp=False):
    from mulher import peca
    i=caixa(peca('perna')); H,Q=i.shape[:2]; g=i.copy(); l=np.clip((cinza(i)-.07)/.83,0,1)[...,None]; yy,xx=np.mgrid[0:H,0:Q]; m=cv2.GaussianBlur((yy>(.535+.33*np.clip(xx/Q-.5,0,1))*H).astype('f4'),(0,0),2)[...,None]; g[...,:3]=g[...,:3]*(1-m)+(np.array([.12,.03,.03])+(np.array([.80,.13,.09])-np.array([.12,.03,.03]))*l)*m
    g=tam(g,h=h); return gira(g[:,::-1] if esp else g,ang)
def q6c():
    t=jornal(63,.55,'ab',-1.5); cola(t,guache(1000,1180,OCRE,5),540,900)
    for x,y,h,r,e in((270,600,470,0,0),(760,640,470,-14,1),(330,1130,560,16,0),(800,1160,560,0,1)): cola(t,recorte(sapato(h,r,e),11,3),x,y,B)
    cola(t,tira('Sapatos vermelhos',102,CREME,VM,-3,mx=54),540,1620); salva(t,'06c-sapatos-vermelhos')
def q6d():
    t=jornal(64,.5,'ba',1.5); cola(t,guache(900,1420,(.70,.66,.52),5),540,900); cola(t,ela(1400,0,0,0,0),560,920,B); cola(t,tira('Setembro: o fim',114,ang=-3,mx=54),540,1660); salva(t,'06d-a-danca-para')
def q7a():
    t=jornal(71,.55,'ab',-2); c=est('cavaleiros.jpg',.06,.93,.06,.94,1010); cola(t,gira(cartao(c,24,7),1.2),540,830,B); cola(t,tira('FOME',160,CREME,PRETO,-3,mx=56),330,1520); cola(t,tira('MEDO',160,CREME,VM,2,mx=56),740,1740); salva(t,'07a-fome-e-medo')
def q7b():
    t=jornal(72,.6,'ba',1.5); cola(t,guache(960,1420,VERDE,5),540,900); cola(t,gira(ela(1420,95,-105,8,-50),-5),540,880,B); cola(t,tira('Cidade em transe',118,ang=-3,mx=50),540,1640); salva(t,'07b-em-transe')
def q7c():
    t=jornal(72,.6,'ba',1.5); cola(t,guache(960,1420,OCRE,5),540,900); cola(t,gira(ela(1420,25,-140,-20,-55),5),540,880,B); cola(t,tira('Por quê?',190,CREME,PRETO,-3,mx=64),540,1620); salva(t,'07c-por-que')
F={k[1:]:v for k,v in list(globals().items()) if k[0]=='q' and k[1:2].isdigit()}
if __name__=='__main__':
    cv2.setNumThreads(1)
    for k in sys.argv[1:] or F: F[k]()
