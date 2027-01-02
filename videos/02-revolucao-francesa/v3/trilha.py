"""Trilha da versão 3: cada som é de uma coisa que se vê; a tensão do rei cresce e morre junto com a frase."""
import sys,os,json; os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'../../../motor')
from som import *
M=json.load(open('marcas.json')); J=json.load(open('timing.json')); DUR=J['dur']; comeca(DUR); r=np.random.default_rng(3); T1,T2,T3,T4,T5,T6,T7,T8,T9=(M[f'T{i}'] for i in range(1,10)); TC=M['TC']
F=lambda n:f'../v2/snd/{n}.mp3' if os.path.exists(f'../v2/snd/{n}.mp3') else f'../snd/{n}.mp3'
lg=lambda a,b,q:a*(b/a)**q
def camada(f,ts,vs,db,a=0,vel=1.,pan=0,longe=0.,bus='amb'):
    """leito contínuo com curva de volume (tempos do vídeo); longe 0..1 abafa e espalha"""
    t0,t1=ts[0],ts[-1]; d=t1-t0; x=ld(F(f),offset=a); n=int((d+.1)*SR*vel)
    while x.shape[1]<n: c=int(.8*SR); w=np.linspace(0,1,c); x=np.concatenate([x[:,:-c],x[:,-c:]*np.sqrt(1-w)+x[:,:c]*np.sqrt(w),x[:,c:]],1)
    x=x[:,:n]; i=np.arange(int(d*SR)); x=np.stack([np.interp(i*vel,np.arange(n),c) for c in x]); x=bp(x,120,lg(9000,1500,longe)); x/=np.sqrt((x**2).mean())*6+1e-9
    if longe>0: x=rev(x,.25+.6*longe)[:,:len(i)]
    put(curva(x,np.array(ts)-t0,vs),t0,db,bus,pan)
def multidao(ts,vs,db,longe=.25,sem=0):
    for a,v,pn in((8,.93,-.7),(41,1.0,.7),(74,1.06,-.25),(103,.88,.3)): camada(384401,ts,vs,db-2,a+sem*7,v,pn,longe)
    camada(834338,ts,vs,db-4,1+sem,.97,.4,longe); camada(867053,ts,vs,db-5,1+sem,1.03,-.4,longe)
def canhao(t,db,pan=0): x=al(rec(F(187767),0,3.,fim=1.2,vel=.9)); put(rev(x,.4),t,db,pan=pan); put(sub(2.4,86,28),t,db-2)
def expl(t,db,pan=0,n=0): x=al(rec(F((366086,132929,560510)[n%3]),0,2.2,fim=1.1,vel=1.+.07*(n%2))); put(rev(x,.3),t,db,pan=pan); put(sub(1.6,74,30),t,db-4)
ping=lambda v=1.,d=.5,w=.2: rev(rec(F(842173),.35,d,vel=v),w)
folha=lambda t,db=-12,pan=0,v=1.: (put(al(rec(F(547980),4.3,.55,fim=.25,vel=v)),t,db,pan=pan),put(sub(.5,120,60),t,db-8))      # papel batendo na mesa
passa=lambda t,db=-11,d=.9,pan=0: (put(whoosh(d,160,2600,.55),t-.5*d,db,pan=pan),put(rec(F(547980),0,d,ini=.15,fim=.3),t-.5*d,db-3,pan=pan))  # câmera correndo pela mesa
def risca(t0,t1,db,lo=1800,hi=7500,rit=9.):
    """lápis, pena ou pincel: chiado no ritmo da mão"""
    d=t1-t0; x=bp(ns(d),lo,hi); g=np.arange(len(x))/SR; x=x*(.25+.75*np.abs(np.sin(np.pi*rit*g+1.2*np.sin(2.3*g))))*np.minimum(1,np.minimum(g,d-g)*25); put(x/np.abs(x).max(),t0,db)
# 1 mapa, Paris, 1789
folha(.05,-9); risca(.12,1.25,-21,2200,7000,7.5); folha(.42,-13,.2,1.15); put(whoosh(1.1,120,2600,.7),T1['pa']-.75,-9); risca(T1['pa']-.02,T1['pa']+.6,-17,500,4200,5.5); put(sub(2.4,66,34),T1['pa'],-8)
for d in(.14,.5,1.1,1.62): put(al(rec(F(336888),1.0,.3,fim=.15,vel=1.5)),T1['mil']+d,-13); put(sub(.6,110,55),T1['mil']+d,-12)
passa(T1['fim']+.1)
# 2 balança
folha(T2['pao']+.02,-9,.3,.85); put(al(rec(F(784229),6,.5,fim=.3)),T2['pao']+.1,-17); folha(T2['pao']+.1,-15,.3,1.2); c0=T2['custa']-.1; en=T2['trab']-c0+.1
for j in range(26): o=j/26; put(ping(r.uniform(.95,1.6),.35),c0+o*en+.34,-19+3*o+r.uniform(-2,2),pan=r.uniform(-.7,-.1))
put(al(rec(F(784229),7,1.2,ini=.2,fim=.4)),T2['dia']-.3,-20); folha(T2['dia']-.05,-12)
passa(T3['ini']+.1,-9)
# 3 moeda gira e vira o rei
for j,t in enumerate((8.95,9.18,9.42,9.68,9.92)): put(ping(1.5-.12*j,.45),t,-18+1.5*j,pan=(-1)**j*.25)
put(whoosh(1.3,180,4200,.85),T3['rei']-1.25,-12); put(ping(.7,1.3,.4),T3['rei']-.15,-9); put(sub(2.4,66,34),T3['rei']-.12,-7); put(shim((62,69,74,81)),T3['rei']-.05,-24)
put(al(rec(F(701710),.45,.35,vel=1.3)),T3['queb'],-11); put(sub(1.,90,48),T3['queb'],-11); put(sub(1.6,70,38),T3['povo'],-12); put(whoosh(1.2,110,3200,.9),T3['fim']-1.05,-9)
# 4 demissão
folha(T4['ini']+.05,-11,0,.8); risca(T4['dem'],T4['dem']+.75,-21,2600,8500,8); put(rec(F(547980),0,.5,ini=.1,fim=.2),T4['a0']-.5,-17,pan=.5); risca(T4['a0'],T4['a1'],-15,2400,8000,5.2)
camada(621849,[15.5,18,20.4,TC-.06,TC-.02],[0,.35,.8,1,0],-15,a=18)
# 5 a tela racha: estopim
put(rev(al(rec(F(701710),.5,1.4,fim=.6)),.35),TC,-4); put(sub(2.,90,30),TC,-5); put(al(rec(F(701710),.45,.3,vel=1.5)),TC+.22,-12,pan=.4)
k=T5['e']-.40; put(rev(al(rec(F(721363),5.6,1.9,fim=.7)),.3),k,-7); put(al(rec(F(560510),0,2.2,fim=1.)),k,-10); put(sub(3.,80,26),T5['es']-.05,-5); put(rev(al(rec(F(336888),1.0,1.1,fim=.7,vel=.7,lp=900)),.4),T5['es']-.02,-6)
passa(T5['fim']+.15,-10)
# 6 Desmoulins
p=lambda b,w:next(x[1] for x in J[b]['w'] if x[0].startswith(w))
folha(p('c','doze')-.25,-11); put(whoosh(.5,200,2400,.8),T6['cam']-.9,-14); folha(T6['cam']-.5,-9,0,.8); folha(T6['cam']-.33,-8,0,.9); folha(T6['cam']+.25,-13,.1,1.2)
put(al(rec(F(336888),1.0,.5,fim=.3,vel=1.1,lp=2500)),p('c','mesa'),-12)
multidao([T6['ini'],T6['cam'],T6['ch'],T6['ar']-.1,T6['ar']+.25,T6['fim'],30.6,31.5,34.2,T7['ato']+.5,T7['ato']+.9],[0,.15,.35,.45,1.2,.8,.2,.6,.55,.12,0],-7,.2)
[put(rec(F(547980),4.3 if j%2 else 0,.6,ini=.08,fim=.3,vel=r.uniform(.9,1.5)),T6['ch']-.1+j*.15,-17,pan=r.uniform(-.8,.8)) for j in range(11)]
put(rec(F(486199),25.6,2.6,ini=.12,fim=1.2,hp=160),T6['ar']+.05,-9,'amb'); put(rec(F(563011),12.2,2.2,ini=.2,fim=1.,hp=180,lp=6500),T6['ar']+.25,-15,'amb'); folha(T6['ar']-.1,-9); put(sub(2.4,70,30),T6['ar']-.05,-4)
passa(T7['ini']+.15,-9)
# 7 fuzil, gatilho, falha
fz=al(rec(F(656397),4.6,.7)); folha(T7['cat']-.72,-12)
for t,q,v in((T7['mul']+.28,0,.85),(T7['tr']+.22,.4,1.),(T7['tr']+.48,-.4,1.1)): put(rev(al(rec(F(656397),4.6,.7,vel=v)),.2),t,-9,pan=q); put(al(rec(F(336888),1.0,.5,fim=.3,lp=1800)),t,-10,pan=q); put(sub(1.1,80,42),t,-10)
folha(T7['tr']-.04,-13); put(whoosh(.9,110,2600,.8),T7['ato']-.05,-8); q=T7['tiro']
camada(621849,[T7['ato'],q-.12,q-.07],[.3,1.1,0],-12,a=26); put(rev(al(rec(F(656397),8.6,.5,fim=.2)),.15),q-.5,-5)
put(al(rec(F(656397),8.6,.35,fim=.2,vel=1.35)),q,-1); put(tick(2600),q,-7); put(bp(ns(.28),2500,11000)*np.exp(-T(.28)*14)*.5,q+.03,-9)
passa(T7['pan']+.2,-9)
g=T(1.35); x=bp(ns(1.35),1800,9000)*(.5+.5*np.abs(bp(ns(1.35),None,14)/.02).clip(0,1.6)); put(curva(np.stack([x/np.abs(x).max()]*2),[0,.15,.9,1.35],[0,1,.8,0]),T7['pol']-.35,-15); folha(T7['fal']+.1,-13); put(sub(2.,58,34),T7['pol'],-8)
passa(T8['ini']+.15,-9,1.)
# 8 Bastilha
camada(530161,[T8['ini'],T8['ini']+.7,T8['porta'],T8['dentro'],T8['dentro']+.3],[0,.6,.8,1.3,0],-9,a=8,longe=.3); folha(T8['ini']+.34,-11); put(sub(3.,58,30),T8['ini']+.30,-12); folha(T8['bas']-.10,-17)
put(whoosh(1.35,90,3600,.88),T8['dentro']-1.2,-7)
# 9 tiros, ponte, povo
t0=T8['porta']; ce=T9['cai']
multidao([t0,T9['tir']-.2,T9['tir']+.5,ce-.1,ce+.4,ce+.9,T9['fim']-.25,T9['fim']+.15],[0,.25,.9,.55,.6,1.0,1.3,0],-9.5,.2,2); camada(675623,[t0+.4,T9['tir'],T9['pon']-.2,T9['pon']+.2],[0,1,.8,0],-12,longe=.15); camada(852980,[t0+.4,T9['tir'],T9['pon']-.2,T9['pon']+.2],[0,.9,.7,0],-12,longe=.1)
for j,t in enumerate(sorted(M['VT'])): expl(t,(-9,-9,-8,-9,-8,-10)[j],(.4,-.5,.5,-.3,.1,.45)[j],j)
canhao(T9['tir']+.35,-9)
camada(784229,[T9['pon']-.35,T9['pon'],ce+.3,ce+.38],[0,.8,1.6,0],-11,a=6,bus='sfx'); G=ce+.40
put(rev(al(rec(F(336888),1.0,1.1,fim=.7,vel=.78,lp=750)),.35),G,-4); put(sub(2.4,88,24),G,-4); put(al(rec(F(132929),0,1.6,fim=1.1)),G+.01,-7); put(rec(F(486199),25.9,1.9,ini=.1,fim=.9,hp=160),T9['povo']+.25,-14,'amb')
put(whoosh(1.2,100,2800,.9),T9['fim']-1.05,-8)
# o rei: tudo some, só o coração e a tensão; corta junto com a última sílaba
Z=T9['fimf']+.05; d0=T9['fim']-.1; put(sub(3.,54,30),T9['fim']+.02,-6); folha(T9['rei']-.2,-14); folha(T9['rev']-.1,-12); folha(T9['nao']-.22,-17,0,.8); put(sub(2.2,62,30),T9['nao']+1.28,-9); folha(T9['e2']-.05,-14,0,.8)
camada(621849,[d0,T9['rei'],T9['rev'],T9['nao'],T9['e2'],Z-.04,Z],[0,.3,.5,.75,1.05,1.6,0],-7,a=max(0,28-(T9['e2']-d0)))
x=pad((38,45,50,51),Z-d0,a=1.5,r=.05,br=900); x=x/np.abs(x).max(); put(curva(x[:,:int((Z-d0)*SR)],[0,1.5,T9['nao']-d0,Z-d0-.03,Z-d0],[0,.5,.7,1.15,0]),d0,-11,'amb')
t=T9['fim']+.25; i=.95
while t<Z-.5: put(heartb(),t,-7+4*(t-T9['fim'])/(Z-T9['fim'])); t+=i; i=max(.46,i*.90)
put(sub(.95,80,30),T9['rvl']-.03,-7); put(rev(al(rec(F(336888),1.0,.7,fim=.4,vel=.7,lp=900)),.2),T9['rvl']-.03,-13)
# música: 29,58 s dela (a virada) cai em "às armas"; cala no tiro que falha e some antes do rei
x=ld('../v2/snd/musica-inevitable.mp3'); x/=np.sqrt((x**2).mean()); n=int(DUR*SR); g=np.arange(n)/SR; off=29.58-T6['ar']; A1=np.stack([np.interp((g+off)*SR,np.arange(x.shape[1]),c) for c in x])
q=T7['tiro']; vol=np.interp(g,[0,.25,TC-.08,TC,T5['fim'],T6['ar']-.1,T6['ar']+.1,q-.75,q-.1,T8['ini'],T8['na'],T9['tir'],T9['pon']-.1,G,T9['ent']+.5,T9['fim']-.3,T9['fim']+.3],[0,1.5,1.5,.7,1.3,1.5,1.7,1.4,0,0,1.1,1.3,.95,.8,1.6,1.5,0]); put(bp(A1*vol,45)*.09,0,2.,'mus')
mistura(abaixa=(.83,.80,.86))
