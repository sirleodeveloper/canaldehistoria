"""Quadros parados do vídeo 5 (guerra dos emus, 1932). uso: quadros.py [nomes...]"""
import sys,json; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'motor'))
import colagem; from colagem import *
from emu import emu,quepe
PRETO=(.13,.11,.10); VM=(.62,.11,.08); TERRA=(.72,.36,.19); TRIGO=(.86,.66,.31); CEU=(.36,.52,.52); OLIVA=(.38,.38,.22)
colagem.PAG.update(a=('jornal.jpg',(.285,.56,.262,.382)),b=('jornal.jpg',(.20,.44,.415,.54)),c=('jornal.jpg',(.50,.86,.685,.81)))
B=(18,30,28,.55); M=(10,18,16,.5)
_f={}
def fig(n,h=None,w=None,f=1.):
    """foto recortada em preto e branco quente (gente e máquinas)"""
    if n not in _f: i=caixa(ler(str(D/f'rec/{n}.png'))); _f[n]=i if n in('colono','feixe','fazendeiro') else sepia(i,f,1.18,(.07,.06,.055),(.97,.94,.86))
    return tam(_f[n],w=w,h=h)
def rc(n,h=None,w=None,b=12,esp=False): i=fig(n,h,w); return recorte(i[:,::-1] if esp else i,b,3)
CORRE=[dict(pesc=35,cab=-25,a=(38,-60),b=(-45,20)),dict(pesc=30,cab=-20,a=(-38,15),b=(25,-50)),dict(pesc=42,cab=-30,a=(10,-75),b=(-20,-10)),dict(pesc=25,cab=-15,a=(-20,-8),b=(12,-72))]
def ave(h,j=None,b=12,esp=False,**k):
    i=caixa(emu(h,**(CORRE[j%4] if j is not None else {}),**k),.3); return recorte(i[:,::-1] if esp else i,b,3)
def foto(n,w,y0=0,y1=1,x0=0,x1=1,b=24,tom=1.): i=ler(n); H,Q=i.shape[:2]; c=sepia(tam(area(i,y0*H,y1*H,x0*Q,x1*Q),w=w),tom,1.2,(.08,.065,.05),(.97,.92,.80)); return cartao(c,b,7)
def campo(h,cor=(.97,.76,.36),w=1240,s=4):
    """faixa de trigal da foto, tingida de dourado, com a borda de cima rasgada"""
    i=ler('trigo.jpg'); H,Q=i.shape[:2]; c=tam(area(i,.55*H,.93*H,.06*Q,.94*Q),w=w); c=np.concatenate([c,c[::-1]],0)[:h]; g=np.clip((cinza(c)-.10)/.5,0,1)[...,None]; c=np.array([.30,.17,.06])+(np.array(cor)-np.array([.30,.17,.06]))*g
    yy=np.mgrid[0:h,0:w][0]; d=yy-ruido(h,w,60,s,4)*46-8; e=np.clip(d,0,1); o=np.where((d<13)[...,None],np.array([.96,.93,.85]),c); return np.dstack([o,e]).astype('f4')
def chapada(w,h,cor=TERRA,s=4):
    """chão de terra vermelha com a borda de cima rasgada"""
    c=np.ones((h,w,3),'f4')*np.array(cor,'f4')*(.78+.42*ruido(h,w,14,s,4))[...,None]; yy=np.mgrid[0:h,0:w][0]; d=yy-ruido(h,w,70,s+1,4)*46-8; o=np.where((d<13)[...,None],np.array([.96,.93,.85]),c); return np.dstack([np.clip(o,0,1),np.clip(d,0,1)]).astype('f4')
MP=json.load(open(D/'arte/mapa.json'))
def _xy(q,w): q=np.array(q,float); k=w/41.5; y=np.log(np.tan(np.pi/4+np.radians(q[:,1])/2)); y0=np.log(np.tan(np.pi/4+np.radians(-10.2)/2)); return np.stack([(q[:,0]-112.6)*k+30,(y0-y)*57.3*k+30],1)
def mapa(w,cor=TRIGO,oeste=TERRA):
    """Austrália de papel; a Austrália Ocidental em outra cor"""
    h=int(w*.95)+60; W_=w+60; z=np.zeros((h,W_),'u1'); [cv2.fillPoly(z,[np.int32(_xy(q,w)*8)],255,cv2.LINE_AA,3) for q in MP['pais']]; o=np.zeros((h,W_),'u1'); [cv2.fillPoly(o,[np.int32(_xy(q,w)*8)],255,cv2.LINE_AA,3) for q in MP['estados']['Western Australia']]
    l=np.zeros((h,W_),'u1'); [cv2.polylines(l,[np.int32(_xy(q,w)*8)],True,255,4,cv2.LINE_AA,3) for e in MP['estados'].values() for q in e]; f=(.80+.38*ruido(h,W_,16,3,4))[...,None]; a=(o/255.)[...,None]*(z/255.)[...,None]; c=(np.array(cor)*(1-a)+np.array(oeste)*a)*f; l=(l/255.)[...,None]*.55; c=c*(1-l)+np.array([.22,.12,.07])*l
    return recorte(np.dstack([np.clip(c,0,1),z/255.]).astype('f4'),12,3)
campion=lambda w:_xy([(118.5,-31.0)],w)[0]
def pino(t,x,y,r=26): cv2.circle(t,(int(x)+5,int(y)+8),r,(.25,.12,.07),-1,cv2.LINE_AA); cv2.circle(t,(int(x),int(y)),r,VM,-1,cv2.LINE_AA); cv2.circle(t,(int(x)-r//3,int(y)-r//3),r//3,(.95,.72,.62),-1,cv2.LINE_AA)
def bala(h,s=1):
    """cartucho de fuzil pintado"""
    w=int(h*.24); yy,xx=np.mgrid[0:h,0:w].astype('f4'); u=np.abs(xx-w/2+.5)/(w/2); v=yy/h; r=np.where(v<.30,np.sqrt(np.clip(v/.30,0,1))*.62,np.where(v<.38,.62+(v-.30)/.08*.30,.92)); r=np.where(v>.95,1.,r); r=np.where((v>.91)&(v<=.95),.78,r)
    a=np.clip((r-u)*w/2+.5,0,1); luz=.55+.75*np.exp(-((xx/w-.36)/.16)**2)-.25*(xx/w); c=np.where((v<.33)[...,None],np.array([.66,.34,.20]),np.array([.80,.60,.24]))*luz[...,None]; return np.dstack([np.clip(c,0,1),a]).astype('f4')
def monte(w,n,h,s=3,lin=7):
    """monte de cartuchos"""
    r=np.random.default_rng(s); H=int(h*1.2+lin*h*.34); o=np.zeros((H,w,4),'f4'); b=bala(h)
    for l in range(lin):
        q=1-.13*l if False else .30+.70*(l+1)/lin
        for j in range(int(n*q)):
            g=gira(b,90+r.uniform(-34,34)+(180 if r.random()<.5 else 0)); x=int(w/2+(r.random()-.5)*(w*q-h*1.1)-g.shape[1]/2); y=int(h*.45+l*h*.34-g.shape[0]/2+h*.3); x=max(0,min(w-g.shape[1],x)); y=max(0,min(H-g.shape[0],y)); q_=o[y:y+g.shape[0],x:x+g.shape[1]]; a=g[...,3:]; sm=cv2.GaussianBlur(a,(0,0),6)[...,None]*.5*(1-a); q_[...,:3]=q_[...,:3]*(1-sm)*(1-a)+g[...,:3]*a; q_[...,3:]=np.maximum(q_[...,3:],a)
    return o
def mira(r,cor=PRETO,e=10):
    n=2*r+60; z=np.zeros((n,n),'u1'); c=n//2; cv2.circle(z,(c,c),r,255,e*2,cv2.LINE_AA); cv2.circle(z,(c,c),int(r*.5),255,e//2,cv2.LINE_AA); [cv2.line(z,(c+a*int(r*.14),c+b*int(r*.14)),(c+a*(r+24),c+b*(r+24)),255,e,cv2.LINE_AA) for a,b in((1,0),(-1,0),(0,1),(0,-1))]; cv2.circle(z,(c,c),9,255,-1); return np.dstack([np.ones((n,n,3),'f4')*np.array(cor,'f4'),z/255.]).astype('f4')
def bando(t,ls,s=4,esp=False,**k):
    """bando de emus em fileiras: ls = (y dos pés, altura, passo)"""
    r=np.random.default_rng(s); g={}
    for y,h,p in ls:
        for j in range(4): g[h,j]=ave(h,j,max(4,h//45),esp)
        for m,x in enumerate(np.arange(-p*.6,L+p,p)): i=g[h,int(r.integers(4))]; cola(t,i,x+r.uniform(-.16,.16)*p,y-h*.46+r.uniform(-.05,.05)*h,(5,10,9,.5))
# ------------------------------------------------ cenas
def q1a():
    t=jornal(11,.5,'ab',-1.5); cola(t,guache(1000,1180,CEU,5),540,880); m=mapa(900); cola(t,gira(m,-3),540,900,B); cola(t,tira('1932',250,CREME,VM,-4,mx=72),540,330); cola(t,tira('Austrália',140,ang=2,mx=56),560,1560); salva(t,'01a-australia-1932')
def q1b():
    t=jornal(12,.5,'ba',1.5); cola(t,guache(1000,1500,TERRA,9),540,900); cola(t,chapada(1300,520,OLIVA),540,1640,B)
    for n,x,h,e in(('soldado1',215,980,0),('soldado2',860,960,0),('major',540,1080,0)): cola(t,rc(n,h=h,esp=e),x,1480-h*.5,B)
    cola(t,rc('atirador',w=1020),560,1510,B); cola(t,tira('GUERRA',230,CREME,VM,-4,mx=72),540,290); salva(t,'01b-o-exercito-vai-para-a-guerra')
def q1c():
    t=jornal(13,.55,'ab',-2); cola(t,guache(980,1500,CEU,5),540,930); i=emu(2500,pesc=6,cab=-4,quepe=quepe()); i=caixa(i,.3); H,Q=i.shape[:2]; i=i[:int(H*.50),int(Q*.52):]; cola(t,recorte(i,14,3),440,1030,B); cola(t,tira('Pássaros!',210,CREME,PRETO,-4,mx=70),540,1660); salva(t,'01c-o-inimigo-passaros')
def regua(h,w=90):
    o=np.ones((h,w,3),'f4')*np.array([.93,.86,.66],'f4')*(.93+.12*ruido(h,w,9,3,3))[...,None]
    for k in range(0,21): y=int(h-10-k/20*(h-20)); cv2.line(o,(0,y),(w*(6 if k%5==0 else 3)//10,y),(.15,.10,.07),6 if k%5==0 else 3,cv2.LINE_AA)
    return cartao(o,8,5)
def q2a():
    t=jornal(21,.5,'ba',2); cola(t,guache(1000,1380,TRIGO,5),540,900); cola(t,chapada(1300,520),540,1660,B); cola(t,gira(regua(1060),1),985,960,B); cola(t,ave(1120,esp=1),440,960,B); cola(t,rc('soldado2',h=1060,esp=1),830,990,B); cola(t,tira('Emu',230,CREME,VM,-4,mx=72),700,310); cola(t,tira('Até 1,80 m',140,ang=-2,mx=56),540,1660); salva(t,'02a-da-altura-de-um-homem')
def q2b():
    t=jornal(22,.5,'ab',-2); cola(t,guache(1060,1300,CEU,5),540,820); bando(t,[(520,190,120),(650,240,150),(800,300,185),(980,380,230),(1200,480,290),(1470,620,370)]); cola(t,campo(520),540,1670,B); cola(t,tira('20 mil',290,CREME,VM,-4,mx=80),540,1610); salva(t,'02b-vinte-mil')
def q2c():
    t=jornal(23,.5,'ba',1.5); cola(t,guache(1000,1380,CEU,7),540,860); cola(t,campo(620),540,1560,B); cola(t,rc('colono',h=1180),540,930,B)
    cola(t,recorte(caixa(emu(900,pesc=92,cab=-20,corpo=4),.3),11,3),215,1230,B); cola(t,recorte(caixa(emu(860,pesc=80,cab=-10,corpo=2,a=(12,-8),b=(-16,8)),.3)[:,::-1],11,3),900,1260,B); cola(t,tira('Adeus, trigo',150,ang=-3,mx=60),540,1700); salva(t,'02c-devoraram-o-trigo')
def q3a():
    t=jornal(31,.5,'ab',-1.5); cola(t,guache(1000,1400,OLIVA,5),540,900); cola(t,gira(foto('tropa.jpg',1000,.05,.84,.50,.915),-3),540,740,B); cola(t,campo(520),540,1690,B); cola(t,rc('fazendeiro',h=1120),270,1130,B); cola(t,rc('colono',h=900),760,1260,B); cola(t,tira('Ex-soldados',160,CREME,VM,-3,mx=60),540,1720); salva(t,'03a-fazendeiros-ex-soldados')
def arma(w,esp=False):
    i=fig('atirador',w=int(w/.405)); H,Q=i.shape[:2]; p=np.array([(0,.27),(.08,.255),(.085,.235),(.10,.245),(.24,.25),(.265,.265),(.34,.255),(.39,.27),(.40,.29),(.405,.37),(.372,.42),(.352,.455),(.325,.455),(.29,.47),(.255,.44),(.24,.43),(.105,.445),(.10,.47),(.082,.47),(.002,.44)])*[Q,H]; m=np.zeros((H,Q),'u1'); cv2.fillPoly(m,[np.int32(p)],255,cv2.LINE_AA); i=i.copy(); i[...,3]*=m/255.; i=caixa(i,.3); return recorte(i[:,::-1] if esp else i,12,3)
def noticia(w):
    i=ler('noticia.jpg'); i=i[int(.06*i.shape[0]):int(.96*i.shape[0]),:int(.865*i.shape[1])]; return cartao(sepia(tam(i,w=w),1,1.5,(.10,.08,.06),(.99,.94,.80)),26,7)
def grifo(t,c,w,x,y,a,b,cor=(.70,.10,.08),e=9):
    """risco de lápis embaixo de um trecho da notícia: a, b = pontos em fração do cartão (sem giro)"""
    h=c.shape[0]; P=[(int(x+(u-.5)*c.shape[1]),int(y+(v-.5)*h)) for u,v in(a,b)]; cv2.line(t,P[0],P[1],cor,e,cv2.LINE_AA)
def q3b():
    t=jornal(32,.5,'ba',1.5); cola(t,guache(1000,1380,TERRA,5),540,860); c=noticia(930); cola(t,c,540,700,B); grifo(t,c,930,540,700,(.855,.715),(.975,.715)); grifo(t,c,930,540,700,(.05,.795),(.40,.795))
    cola(t,tira('Jornal de 1932',88,ang=-3,mx=44),345,1090); cola(t,gira(arma(860),-5),560,1290,B); cola(t,tira('Metralhadoras',138,CREME,PRETO,-3,mx=56),540,1610); salva(t,'03b-pediram-metralhadoras')
def q3c():
    t=jornal(33,.5,'ab',-1.5); cola(t,guache(1000,1100,CEU,5),540,760); cola(t,chapada(1300,760),540,1560,B)
    for n,x,h in(('soldado1',190,800),('soldado2',885,800),('major',530,900)): cola(t,rc(n,h=h),x,1230-h*.5,B)
    cola(t,tira('1 major',110,CREME,VM,-4,mx=46),540,235); cola(t,tira('2 soldados',92,ang=3,mx=42),830,395); cola(t,monte(1060,34,210),540,1490,B); cola(t,tira('10 mil balas',160,CREME,PRETO,-3,mx=58),540,1740); salva(t,'03c-major-dois-soldados-dez-mil-balas')
def q4a():
    t=jornal(41,.5,'ba',2); cola(t,guache(1060,1300,TRIGO,5),540,760); cola(t,chapada(1300,560),540,1650,B)
    for j,(x,y,h,r,e) in enumerate(((230,360,380,14,1),(800,330,400,-16,0),(520,560,430,6,0),(180,800,500,10,1),(880,760,520,-10,0),(500,1000,560,-4,1))): cola(t,gira(ave(h,j,9,e),r),x,y,B)
    cola(t,rc('atirador',w=1060),560,1480,B); cola(t,tira('Cada um por si',138,ang=-3,mx=56),540,1750); salva(t,'04a-os-emus-se-espalham')
def q4b():
    t=jornal(42,.5,'ab',-2); cola(t,guache(1060,1300,TRIGO,5),540,820); bando(t,[(420,180,105),(540,220,130),(680,270,160),(840,330,200),(1030,410,245),(1260,510,310)],7); cola(t,chapada(1300,560,OLIVA),540,1640,B); cola(t,mira(330,VM,14),540,780,None); cola(t,rc('atirador',w=1060),560,1440,B); cola(t,tira('Mais de mil na mira',104,CREME,VM,-3,mx=52),540,1730); salva(t,'04b-mil-aves-na-mira')
def q4c():
    t=jornal(43,.5,'ba',1.5); cola(t,guache(1060,1380,OLIVA,5),540,880); i=fig('atirador',w=2050); cola(t,recorte(i[:,int(.16*2050):int(.16*2050)+1030],13,3),540,900,B)
    for x,y,r in((300,1260,30),(520,1330,-50),(760,1270,75)): cola(t,gira(bala(200),r),x,y,M)
    cola(t,tira('Travou!',260,CREME,VM,-5,mx=76),540,1600); salva(t,'04c-a-arma-travou')
def q4d():
    t=jornal(44,.5,'ab',-1.5); cola(t,cartao(papel(5,980,1440,(1.,.94,.79)),16,8),540,860,B); m=caixa(emu(44),.3); m[...,:3]=np.array([.35,.22,.13]); v=caixa(emu(104),.3); v[...,:3]=np.array(VM); v=recorte(v,5,3); X=(58,120,201,279,339,452,517,590,664,739,821,916)
    for l in range(40):
        for j in range(25): cola(t,m,106+j*36.2,186+l*34,None)
    for n in X: cola(t,v,106+n%25*36.2,186+n//25*34,(3,5,5,.5))
    cola(t,tira('Só 12',280,CREME,VM,-4,mx=80),540,1670); salva(t,'04d-so-doze')
def q5a():
    t=jornal(51,.5,'ba',-2); cola(t,guache(1040,1200,CEU,9),540,800); cola(t,chapada(1300,640),540,1600,B); cola(t,rc('soldado2',h=780),800,790,B); cola(t,rc('caminhao',w=1000,esp=1),540,1130,B); cola(t,gira(arma(640),-7),540,650,B); cola(t,tira('Plano B',230,CREME,PRETO,-4,mx=70),540,1640); salva(t,'05a-metralhadora-no-caminhao')
def q5b():
    t=jornal(53,.5,'ba',-1.5); cola(t,guache(1060,1240,TRIGO,9),540,780); cola(t,chapada(1300,640),540,1610,B); cola(t,rc('caminhao',w=520,esp=1),800,720,B)
    for j,(x,y,h) in enumerate(((350,640,430),(720,1010,620),(390,1210,720))): cola(t,ave(h,j,11,1),x,y,B)
    cola(t,tira('Mais rápidos',160,CREME,VM,-3,mx=60),540,1710); salva(t,'05b-os-emus-correm-mais')
def q6a():
    t=jornal(61,.5,'ab',1.5); cola(t,guache(1040,1300,OLIVA,5),540,840); cola(t,chapada(1300,560),540,1660,B); i=caixa(emu(1700,pesc=0,quepe=quepe()),.3); H,Q=i.shape[:2]; i=i[:int(H*.42),int(Q*.775):]; cola(t,recorte(i,13,3),735,560,B); cola(t,rc('tanque',w=1020),540,1120,B); cola(t,tira('Como tanques',142,CREME,PRETO,-3,mx=60),540,1660); salva(t,'06a-como-tanques')
def q6b():
    t=jornal(62,.5,'ba',-1.5); cola(t,guache(1040,1240,CEU,7),540,800); cola(t,chapada(1300,640),540,1610,B)
    for n,x,h,e in(('soldado2',250,820,0),('major',540,900,1),('soldado1',830,820,1)): cola(t,gira(rc(n,h=h,esp=e),4),x,1290-h*.5,B)
    cola(t,ave(420,pesc=0,b=8),880,1480,B); cola(t,tira('Dezembro: fim',140,CREME,VM,-3,mx=56),540,1730); salva(t,'06b-o-exercito-vai-embora')
def q6c():
    t=jornal(63,.5,'ab',2); cola(t,guache(1000,1460,TERRA,5),540,900); cola(t,gira(cartao(papel(9,860,1180,(1.,.94,.79)),16,8),-2),540,860,B); cola(t,gira(texto('Mortes confirmadas',88),-2),540,430,None); cola(t,gira(texto('986',330,(158,28,24)),-2),540,660,None); cola(t,gira(texto('de',100),-2),540,905,None); cola(t,gira(texto('20.000',250),-2),540,1090,None); cola(t,ave(560,pesc=8,b=9,quepe=quepe()),540,1540,B); salva(t,'06c-menos-de-mil')
def q7a():
    t=jornal(71,.5,'ba',1.5); cola(t,guache(1040,1400,TRIGO,5),540,880); cola(t,gira(foto('parlamento.jpg',1000,.06,.84,.105,.508),1.5),540,720,B)
    for j,(x,y,r) in enumerate(((240,1260,-8),(540,1300,3),(840,1250,9))): c=papel(8+j,300,380,(1.,.94,.79)); c=cartao(c,10,8+j); cola(t,gira(c,r),x,y,B); cola(t,gira(texto(f'{j+1}º',110,(158,28,24)),r),x,y-60,None); cola(t,gira(texto('Pedido',66),r),x,y+60,None)
    cola(t,tira('Três vezes',170,ang=-3,mx=60),540,1660); salva(t,'07a-pediram-tres-vezes')
def q7b():
    t=jornal(71,.5,'ba',1.5); cola(t,guache(1040,1400,TRIGO,5),540,880); cola(t,gira(foto('parlamento.jpg',1000,.06,.84,.105,.508),1.5),540,720,B); cola(t,tira('NÃO',420,CREME,VM,-6,mx=90),540,1300); salva(t,'07b-o-governo-diz-nao')
def q7c():
    t=jornal(73,.5,'ab',-2); cola(t,guache(1040,1500,CEU,5),540,900); cola(t,gira(mapa(960),-3),540,1180,B); cola(t,ave(1180,pesc=0,quepe=quepe()),520,820,B); cola(t,tira('Continuam lá',160,CREME,VM,-3,mx=60),540,1680); salva(t,'07c-continuam-la-ate-hoje')
F={k[1:]:v for k,v in list(globals().items()) if k[0]=='q' and k[1:2].isdigit()}
if __name__=='__main__':
    cv2.setNumThreads(1)
    for k in sys.argv[1:] or F: F[k.lstrip('0')]()
