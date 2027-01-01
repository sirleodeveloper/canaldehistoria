import sys,os; os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'../../motor')
from som import *; import cenas as C; i,f,p=C.i,C.f,C.p; comeca(C.DUR); F=lambda n:f'snd/{n}.mp3'; r=np.random.default_rng(3)
ping=lambda v=1.,d=.5: rev(rec(F(842173),.35,d,vel=v)[:,:],.2)
def tiro(t,db,pan=0,n=None): n=n or r.integers(0,3); x=al([rec(F(234869),.5,1.4),rec(F(538795),.1,1.2),rec(F(184651),0,1.3,vel=1.5)][n]); put(rev(x*.9,.3),t,db,pan=pan)
canh=lambda t,db,pan=0: (put(rev(al(rec(F(184651),0,1.4,vel=.72)),.45),t,db,pan=pan),put(sub(2.,80,30),t,db-3))
# --- o pão e a moeda
put(curva(rec(F(384401),20,C.tV+1,hp=180,lp=2600),[0,.6,C.tM,C.tV+1],[0,1,1,0]),0,-21,'amb'); put(whoosh(1.2,200,2400,.5),0,-20)
put(ping(1.15,.6),C.tM-.02,-15); put(whoosh(1.3,200,4200,.72),C.tV-1.0,-14); put(sub(2.2,64,38),C.tV-.25,-13); put(shim((67,74,79,86)),C.tV-.15,-25)
put(whoosh(.9,300,3000,.5),C.tG-.1,-18); put(shim((60,67,72,76)),C.p('a','rei')+.3,-26)
# moedas caem; depois sobem do povo
a=p('a','reino')-.2; put(rec(F(190031),11.8,2.3,fim=.5,hp=500),a,-15,pan=-.1); [put(ping(r.uniform(.85,1.4),.35),a+r.uniform(0,1.5),-23,pan=r.uniform(-.5,.5)) for _ in range(9)]
put(curva(rec(F(384401),60,4.2,hp=150,lp=3200),[0,.8,2.4,4.2],[0,1,1,0]),C.tP-.3,-14,'amb'); [put(ping(r.uniform(1.,1.7),.3),C.tP+.3+j*.14,-22-.3*j,pan=r.uniform(-.5,.5)) for j in range(11)]
# --- a carta
put(rec(F(547980),.0,1.5,fim=.3),C.tC-.05,-9); put(whoosh(1.,300,3600,.5),C.tC-.1,-17); put(rec(F(547980),2.0,1.2,fim=.3),C.tC+1.1,-15); put(sub(2.2,60,38),p('b','demite')+.15,-12)
put(S('match'),C.tQ-.35,-11); put(S('fwh'),C.tQ+.1,-10); d=2.5; put(curva(fire(d),[0,.3,1.5,d],[0,1,.8,0]),C.tQ,-10,'amb'); put(rec(F(461075),6,2.2,fim=.6),C.tQ+.1,-16); put(sub(2.6,70,33),p('b','estopim'),-9)
# --- às armas
q=i('c')-.6; z=p('c','armas'); d=C.tN+1.6-q; put(curva(rec(F(384401),35,d,hp=140,lp=5000),[0,.8,z-q+.3,z-q+.7,d],[0,.4,.4,1,.3]),q,-11,'amb'); put(rec(F(130328),0,2.5,ini=.15,fim=.9,hp=200,lp=4200),z+.42,-10); put(curva(rec(F(346689),4,3.4,hp=150),[0,.4,2,3.4],[0,1,.8,0]),z+.3,-10,'amb')
put(sub(2.4,62,34),z+.3,-10); put(whoosh(1.5,160,3200,.55),C.tN-.1,-9); put(S('wlo'),C.tN-.1,-11)
# --- a noite em armas: sino a rebate (o "tocsin" tocou em Paris nesses dias), tochas, caixa
q=C.tN+.4; d=C.tF-q+.9; x=fire(d); put(curva(x,[0,.5,2,d],[0,1,.5,0]),q,-13,'amb'); put(curva(rec(F(770122),.3,d,hp=200),[0,.3,d-.9,d],[0,1,.7,0]),q,-14,'amb'); put(curva(rec(F(384401),80,d,hp=150,lp=3000),[0,.5,d-.8,d],[0,1,1,0]),q,-14,'amb')
put(rec(F(475246),1.2,C.tF-i('d')-.3,fim=.5),i('d')+.3,-16,'amb')
K=al(rec(F(656397),4.6,.7)); [put(K,p('d','trinta')-.5+j*.085+.25,-20,pan=-.6+.12*j) for j in range(0,11,2)]; put(rec(F(452576),0,1.2,fim=.4),p('d','trinta')-.3,-23)
put(whoosh(1.,250,3200,.55),C.tF-.1,-15); q=p('d','pólvora')+.30; put(al(rec(F(656397),8.6,.8)),q-.02,-12); put(zap(.25),q,-20); put(whoosh(2.,140,3000,.72),C.tB-.45,-12); put(sub(2.6,58,32),p('d','bastilha'),-9); put(S('trl') if os.path.exists('../../motor/sfx/trl.wav') else sub(),p('d','bastilha')+.1,-20)
# --- a batalha
tiro(C.tT,-1,0,1); put(sub(2.2,90,34),C.tT,-5)
for j,(a,n) in enumerate(C.TIR): canh(a,-4,-.1) if n==0 else tiro(a,-8-r.uniform(0,4),r.uniform(-.6,.6))
for a,x,y in C.TI2: tiro(a,-9,r.uniform(-.5,.5))
d=C.tK-C.tT+.3; put(curva(rec(F(852980),0,d),[0,.3,d-1.2,d],[0,1,.7,0]),C.tT,-9,'amb'); put(curva(rec(F(384401),100,d,hp=150,lp=4200),[0,.3,d-.8,d],[0,1,.8,0]),C.tT,-9,'amb'); put(curva(fire(d),[0,1.2,2.5,d],[0,.3,.9,.2]),C.tT,-12,'amb'); canh(C.tT+2.9,-8,.4); put(whoosh(1.5,120,2400,.5),C.tO-.2,-14)
# --- a ponte
put(rec(F(483228),8,C.tK-C.tO+.4,fim=.2),C.tO+.2,-15); put(rec(F(452576),0,1.1,fim=.3),C.tK-.5,-10); G=C.tK+.5; put(al(rec(F(336888),1.0,2.2,fim=.8,vel=.8)),G,-3); put(sub(3.,84,27),G,-2); put(S('exn'),G,-12); put(rec(F(452576),.1,1.5,fim=.7),G+.1,-12)
put(curva(rec(F(346689),4,2.6,hp=150),[0,.3,1,2.6],[0,1,.8,0]),G+.15,-10,'amb'); put(whoosh(1.8,90,1500,.6),C.tD-.5,-13)
# --- a cela: quase silêncio e sete riscos
d=C.tR-C.tD+.4; t=T(d); put(curva(np.stack([bp(ns(d),40,240)]*2)*.3,[0,.6,d-.5,d],[0,1,1,0]),C.tD+.2,-17,'amb')
for j in range(7): put(rev(rec(F(667284),.0,.34,fim=.12,hp=700,vel=1.1+.05*(j%3)),.5),C.tS-.57+j*.13,-10,pan=-.25+.08*j)
put(sub(2.2,58,36),C.tS,-12)
# --- a vela e o rei
put(S('match'),C.tR-.3,-9); put(S('fwh'),C.tR+.2,-12); put(whoosh(1.3,120,2200,.6),C.tR+.1,-15)
for q in(C.tX-1.7,C.tX-.75,C.tX+.35,C.tX+1.2): put(heartb(),q,-9)
U=C.tU; put(al(rec(F(418194),0,.7)),U,-5); put(sub(3.2,96,28),U,-3); canh(U+.02,-9); put(whoosh(1.2,200,2600,.6),U+.35,-14); d=C.DUR-U-.0; put(curva(rec(F(346689),5,d,hp=130),[0,.4,d-.6,d],[0,1,.9,.2]),U+.05,-7,'amb'); put(curva(rec(F(384401),110,d,hp=130,lp=5000),[0,.3,d],[0,1,.6]),U,-9,'amb'); put(curva(fire(d),[0,.5,d],[.2,1,.5]),U,-12,'amb'); put(curva(rec(F(770122),.3,d,hp=200),[0,.5,d],[0,1,.6]),U+.5,-15,'amb')
# --- música
mus(F(387223),0,C.tN+.9,-.5,off=27,fi=.3,fo=1.4); mus(F(328743),C.tN+.2,C.tK+.55,-1,off=0,fi=1.,fo=.15); mus(F(387223),C.tD,U+.05,-3,off=8,fi=1.2,fo=.15); mus(F(328743),U,C.DUR,1.,off=5.,fi=.04,fo=1.2)
mistura()
