"""Trilha da versão 2: uma música só, cortada no compasso, multidão em camadas e poucos efeitos exatos."""
import sys,os; A_=os.path.dirname(os.path.abspath(__file__)); os.chdir(A_+'/..'); sys.path.insert(0,'../../motor')
from som import *
import json; M=json.load(open('v2/marcas.json')); K=json.load(open('v2/tempos.json')); J=json.load(open('timing.json')); DUR=J['dur']; comeca(DUR); r=np.random.default_rng(3); m=type('m',(),M)
p=lambda k,w:next(x[1] for x in J[k]['w'] if x[0].startswith(w)); F=lambda n:f'v2/snd/{n}.mp3' if os.path.exists(f'v2/snd/{n}.mp3') else f'snd/{n}.mp3'
def camada(f,t0,t1,ts,vs,db,a=0,vel=1.,pan=0,longe=0.,bus='amb'):
    """leito contínuo com curva de volume (tempos do vídeo); longe 0..1 abafa e espalha"""
    d=t1-t0; x=ld(F(f),offset=a); n=int((d+.1)*SR*vel)
    while x.shape[1]<n: c=int(.8*SR); w=np.linspace(0,1,c); x=np.concatenate([x[:,:-c],x[:,-c:]*np.sqrt(1-w)+x[:,:c]*np.sqrt(w),x[:,c:]],1)
    x=x[:,:n]; i=np.arange(int(d*SR)); x=np.stack([np.interp(i*vel,np.arange(n),c) for c in x]); x=bp(x,120,lerp_(9000,1500,longe)); x/=np.sqrt((x**2).mean())*6+1e-9
    if longe>0: x=rev(x,.25+.6*longe)[:,:len(i)]
    put(curva(x,np.array(ts)-t0,vs),t0,db,bus,pan)
def lerp_(a,b,q): return a*(b/a)**q
def multidao(t0,t1,ts,vs,db,longe=.25,sem=0):
    """14 pessoas viram centenas: quatro trechos diferentes, tons diferentes, abertos no estéreo, na mesma sala"""
    for j,(a,v,pn) in enumerate(((8,.93,-.7),(41,1.0,.7),(74,1.06,-.25),(103,.88,.3))): camada(384401,t0,t1,ts,vs,db-2,a+sem*7,v,pn,longe)
    camada(834338,t0,t1,ts,vs,db-4,1+sem,.97,.4,longe); camada(867053,t0,t1,ts,vs,db-5,1+sem,1.03,-.4,longe)
def canhao(t,db,pan=0,longe=0.):
    x=al(rec(F(187767),0,3.,fim=1.2,vel=.9)); x=bp(x,None,lerp_(11000,900,longe)) if longe else x; put(rev(x,.4+.3*longe),t,db,pan=pan); put(sub(2.4,86,28),t,db-2); y=al(rec(F(560510),0,2.2,fim=.9)); put(rev(bp(y,None,lerp_(9000,1200,longe)),.3),t+.02,db-7,pan=pan)
def expl(t,db,pan=0,n=0): x=al(rec(F((366086,132929,560510)[n%3]),0,2.6,fim=1.2,vel=1.+.07*(n%2))); put(rev(x,.35),t,db,pan=pan); put(sub(1.8,74,30),t,db-4)
ping=lambda v=1.,d=.5: rev(rec(F(842173),.35,d,vel=v),.25)
# --- pão
camada(424790,0,m.quebra,[0,.5,m.versalhes-.4,m.versalhes+.3],[0,1,.9,0],-9,longe=.55); put(whoosh(1.5,140,1800,.45),0,-17); put(shim((62,69,74,81)),p('a','mil')-.1,-27); put(sub(2.4,58,36),p('a','mil'),-15)
# --- a moeda gira, vem e cobre a tela
a=m.moeda
for j,u in enumerate((.50,.86,1.16,1.42,1.66,1.86)): put(ping(1.25-.05*j,.3),a+u,-21+.9*j,pan=.25-.05*j)
put(whoosh(1.5,180,4200,.84),m.versalhes-1.25,-12); put(ping(.72,1.1),m.versalhes-.03,-12); put(sub(2.6,66,34),m.versalhes-.02,-8); put(shim((67,74,79,86)),m.versalhes+.1,-23); put(whoosh(.9,300,2600,.5),m.rei-.1,-19)
d=m.quebra-m.versalhes; x=np.stack([bp(ns(d),700,5200) for _ in'LR']); put(curva(x/np.abs(x).max(),[0,.4,d-.4,d],[0,1,.8,0]),m.versalhes,-31,'amb')
# --- o reino racha e cai
for u,v in((.28,1.5),(.14,1.25)): put(al(rec(F(701710),.45,.35,vel=v)),m.quebra-u,-11,pan=.3 if u>.2 else -.3); put(sub(.9,90,50),m.quebra-u,-13)
put(rev(al(rec(F(701710),.5,3.2,fim=1.2)),.35),m.quebra,-4); put(rev(al(rec(F(721363),5.6,1.9,fim=.7)),.3),m.quebra+.05,-8,pan=.3); put(sub(3.,88,26),m.quebra,-3); put(al(rec(F(560510),0,2.4,fim=1.)),m.quebra,-10); [put(al(rec(F(371094) if os.path.exists(F(371094)) else F(701710),2.,.5,vel=r.uniform(1.2,1.7))),m.quebra+u,-19,pan=r.uniform(-.7,.7)) for u in(.55,.85,1.1,1.5)]
# --- o povo, as moedas sobem
camada(675085,m.quebra,m.armas+.2,[m.quebra,m.quebra+.9,m.povo+1.,m.carta+.2,m.fogo,m.praca+.3,m.armas-.5,m.armas],[0,1,1.1,.55,.4,.9,1.2,.3],-7,a=2,longe=.25); d=m.praca-m.quebra; x=fire(d+.5); put(curva(x,[0,.5,m.carta-m.quebra,d,d+.5],[0,1,.5,.9,0]),m.quebra,-14,'amb')
put(rec(F(728417),.5,2.2,ini=.3,fim=.7),m.povo-.1,-13); [put(ping(r.uniform(1.,1.7),.3),m.povo+.15+j*.13,-23+.2*j,pan=r.uniform(-.6,.6)) for j in range(12)]; put(whoosh(1.7,160,2600,.75),m.povo-.1,-19)
# --- a carta e o fogo
put(rec(F(547980),0,1.4,fim=.3),m.carta+.05,-9); put(whoosh(.9,250,3200,.5),m.carta,-17); put(al(rec(F(547980),4.3,1.3,fim=.4)),m.carta+.75,-8); put(sub(2.2,60,36),p('b','demite')+.1,-11)
put(S('match'),m.fogo-.35,-11); put(S('fwh'),m.fogo+.05,-7); d=2.4; put(curva(fire(d),[0,.3,1.4,d],[0,1,.9,0]),m.fogo,-7,'amb'); put(rec(F(461075),6,2.2,fim=.7),m.fogo+.05,-13); put(sub(2.8,70,32),p('b','estopim'),-7)
# --- às armas: o murmúrio cresce e explode num grito só
t0=m.praca-.3; multidao(t0,m.falta+.3,[t0,m.praca+1,m.armas-1.2,m.armas-.1,m.armas+.35,m.desce+.9,m.mil-1.,m.mil,m.falta,m.falta+.3],[0,.12,.28,.34,1.25,.8,.32,.42,.22,0],-6,.18)
put(rec(F(486199),25.6,4.2,ini=.12,fim=1.6,hp=160),m.armas+.05,-7,'amb'); put(rec(F(563011),12.2,3.4,ini=.2,fim=1.4,hp=180,lp=6500),m.armas+.35,-13,'amb'); put(sub(2.6,70,30),m.armas+.05,-6); put(rec(F(704523),2,2.6,ini=.3,fim=.8),p('c','sobe'),-20)
# --- os fuzis sobem
k=al(rec(F(656397),4.6,.7)); [put(rev(k,.2),m.desce+.08+j*.055,-15-.25*(j%3)*2,pan=-.7+.14*j) for j in range(11)]; put(whoosh(1.3,120,3000,.5),m.desce+.05,-9); put(sub(2.6,64,32),m.desce+.45,-8)
d=m.falta-m.desce; put(curva(rec(F(475246),1.2,d-.4,fim=.5),[0,.4,d-.4],[0,1,.9]),m.desce+.5,-13,'amb'); put(curva(rec(F(770122),.3,d,hp=220),[0,.5,d-.9,d],[0,.8,.6,0]),m.desce+.6,-17,'amb'); put(whoosh(2.,110,1800,.6),m.mil-1.1,-14); put(sub(3.,60,30),m.mil,-7)
put(whoosh(2.4,110,3600,.86),m.bastilha-2.15,-8); put(al(rec(F(656397),8.6,.8)),p('d','pólvora')+.35,-13); put(rev(ping(.5,.9),.5),m.bastilha-.28,-16); put(sub(3.,70,27),m.bastilha+.12,-5); put(whoosh(.8,2400,200,.15),m.bastilha+.02,-13)
# --- a batalha
T0=m.tiros-.05; canhao(T0-.42,-3,-.1); canhao(T0+1.2,-2,-.1)
for j,u in enumerate((.12,.55,.95,1.45)): expl(m.tiros+u,-14,(-.5,.5,-.6,.4)[j],j)
t1=m.ponte+1.0; multidao(m.bastilha,t1,[m.bastilha,m.tiros-.3,m.tiros+1.1,m.ponte,t1],[0,.3,1.,1.15,0],-6,.22,2); camada(675623,m.tiros-.3,t1,[m.tiros-.3,m.tiros,m.ponte,t1],[0,1,1,0],-9,longe=.15); camada(852980,m.tiros-.3,t1,[m.tiros-.3,m.tiros,m.ponte,t1],[0,.9,.9,0],-9,longe=.1)
for j,u in enumerate((.15,.75,1.35)): expl(m.thev+u,-5,(-.3,.35,.1)[j],j+1)
put(whoosh(1.4,110,1600,.5),m.thev-.3,-13); put(whoosh(1.5,100,1400,.5),m.ponte-.05,-11)
# --- a ponte: corrente, silêncio, pancada
G=m.cai+.62; d=G-m.ponte-.5; camada(784229,m.ponte+.5,G+.02,[m.ponte+.5,m.ponte+.9,m.cai,G-.05,G],[0,.6,.9,1.6,0],-6,a=6,bus='sfx'); put(rec(F(452576),0,1.1,fim=.3),m.cai-.15,-9); put(whoosh(.75,120,1500,.9),m.cai-.05,-8)
put(rev(al(rec(F(336888),1.0,1.1,fim=.7,vel=.78,lp=750)),.35),G,-3); put(sub(2.4,88,24),G,-3); put(rev(al(rec(F(132929),0,1.7,fim=1.1)),.25),G+.01,-6); put(al(rec(F(366086),0,1.5,fim=1.,lp=900)),G,-8)
# --- o corredor e os sete lampiões
t1=m.revol; camada(530161,G,t1,[G,G+1.2,m.rei2,t1-.25,t1-.1],[0,1,.8,.7,0],-9,a=8,longe=.0); put(whoosh(1.9,80,1100,.6),m.dentro-.4,-12)
for j,u in enumerate(K['ponte']['luzes']): put(rev(al(rec('../../motor/sfx/fwh.wav',0,.5,fim=.3,vel=1.25-.05*j)),.55),m.ponte+u,-12+.5*j,pan=-.45 if j%2==0 else .45); put(sub(.9,72-3*j,44),m.ponte+u,-17)
put(sub(2.6,54,33),m.sete+.1,-9)
# --- o rei, o coração, o silêncio
for q in np.arange(m.nao-3.6,m.revol-.6,.92): put(heartb(),q,-10+1.1*(q>m.nao))
put(S('match'),m.rei2+.1,-13); put(curva(rec(F(621849),28.,m.revol-.12-m.nao,ini=.5,fim=.06),[0,m.revol-m.nao-.12],[.15,1.2]),m.nao,-10)
# --- revolução
U=m.revol; put(al(rec(F(856173),0,3.6,fim=1.3)),U,-7); put(rev(al(rec(F(701710),.5,3.2,fim=1.2)),.35),U,-5); put(sub(3.6,96,25),U,0); canhao(U,-4); expl(U+.03,-5,0,0); [expl(U+u,-8,q,j+1) for j,(u,q) in enumerate(((.75,-.5),(1.35,.5),(2.1,-.3)))]
multidao(U-.02,DUR,[U-.02,U+.25,DUR-.5,DUR],[0,1.3,1.1,.2],-5,.15,4); put(rec(F(486199),25.9,DUR-U-.1,ini=.1,fim=.8,hp=160),U+.1,-8,'amb'); d=DUR-U; put(curva(fire(d),[0,.4,d],[.2,1,.5]),U,-12,'amb'); put(curva(rec(F(770122),.3,d,hp=220),[0,.4,d],[0,1,.6]),U+.4,-15,'amb')
# --- música: a mesma do começo ao fim. 29,6 s dela cai no erguer dos fuzis, 37 s na Bastilha, 125,6 s na revolução
x=ld('v2/snd/musica-inevitable.mp3'); x/=np.sqrt((x**2).mean()); off=29.58-(m.desce+.42); n=int(DUR*SR); g=np.arange(n)/SR; seg=lambda o:np.stack([np.interp((g+o)*SR,np.arange(x.shape[1]),c) for c in x]); A1=seg(off); esc=np.stack([bp(c,None,420) for c in A1]); q=np.interp(g,[G-.02,G+.25],[0,1]); vol=np.interp(g,[0,.25,m.quebra-.15,m.quebra,m.armas-.1,m.armas+.1,m.desce+.3,m.desce+.5,G-.02,G+.3,m.nao,U-.22,U-.10],[0,1.5,1.5,1.35,1.5,1.6,1.5,1.15,1.15,1.5,1.7,1.5,0]); A1=(A1*(1-q)+esc*q*1.2)*vol; A2=seg(125.56-U)*(g>=U-.03)*1.45; put(bp(A1+A2,45)*.09,0,2.,'mus')
mistura(abaixa=(.83,.82,.88))
