"""Trilha do vídeo 3: cada som é de uma coisa que se vê (modelo: vídeo 2, v3/trilha.py)."""
import sys,os,json; os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'../../motor')
from som import *
M=json.load(open('marcas.json')); J=json.load(open('timing.json')); DUR=J['dur']; comeca(DUR); r=np.random.default_rng(4); T1,T2,T3,T4,T5,T6=(M[f'T{i}'] for i in range(1,7)); V2='../02-revolucao-francesa/'
F=lambda n:next(p for p in(f'snd/{n}.mp3',V2+f'v2/snd/{n}.mp3',V2+f'snd/{n}.mp3') if os.path.exists(p))
def camada(f,ts,vs,db,a=0,vel=1.,pan=0,lp=9000,bus='amb'):
    d=ts[-1]-ts[0]; x=ld(F(f),offset=a,duration=(d+.2)*vel); i=np.arange(min(int(d*SR),int(x.shape[1]/vel))); x=np.stack([np.interp(i*vel,np.arange(x.shape[1]),c) for c in x]); x=bp(x,120,lp); x/=np.sqrt((x**2).mean())*6+1e-9; put(curva(x,np.array(ts)-ts[0],vs),ts[0],db,bus,pan)
folha=lambda t,db=-12,pan=0,v=1.: (put(al(rec(F(547980),4.3,.55,fim=.25,vel=v)),t,db,pan=pan),put(sub(.5,120,60),t,db-8))
passa=lambda t,db=-10,d=.9,pan=0: (put(whoosh(d,160,2600,.55),t-.5*d,db,pan=pan),put(rec(F(547980),0,d,ini=.15,fim=.3),t-.5*d,db-3,pan=pan))
rasgo=lambda t,d,db: (put(rec(F(547980),0,d,ini=.05,fim=.15,vel=1.25),t,db),put(curva(np.stack([bp(ns(d),1500,9000)*(.4+.6*np.abs(bp(ns(d),None,40)/.04).clip(0,1.5))]*2),[0,.05,d-.08,d],[0,.3,.3,0]),t,db-2))
madeira=lambda t,db,v=1.,lp=2600: put(al(rec(F(336888),1.0,.6,fim=.35,vel=v,lp=lp)),t,db)
lapis=lambda t,d,db,a=.5: put(rec(F(336381),a,d,ini=.02,fim=.06),t,db)
carimbo=lambda t,db: (put(al(rec(F(470710),.45,.6,fim=.25,vel=.85)),t,db),put(sub(.9,95,42),t,db-2),madeira(t,db-6,.9,1500))
# passos: recortes de passos gravados num saguão; tempos iguais aos do andar do homem (1,9 por segundo)
P0=(5.73,6.4,7.97,2.4); passo=lambda t,db,j,pan=0: put(al(rec(F(536290),P0[j%4]-.02,.42,ini=.005,fim=.2,lp=5200)),t,db,pan=pan)
# 1 moldura
put(whoosh(1.5,110,1500,.45),.25,-15); folha(T1['mais']-.35,-11); tv=T1['vem']
put(al(rec(F(489065),1.2,.9,fim=.3)),tv-.03,-10); put(rec(F(573681),.1,.8,ini=.04,fim=.3),tv+.1,-9); put(whoosh(.7,140,2400,.5),tv+.1,-9)
put(sub(.7,90,45),T1['um'],-12); put(sub(2.2,80,28),T1['roubo'],-4); madeira(T1['roubo'],-7,.7,1100); put(whoosh(1.,120,3000,.75),T1['fim']-.25,-8)
# 2 Louvre: pátio, placa, sala vazia, passos
folha(T2['data'],-12); folha(T2['seg'],-11,.2,1.1); camada(44682,[6.5,7.2,T2['mer'],T2['mer']+.5,T2['vai'],T3['ini'],T3['ini']+.5],[0,.5,.5,1,1,.5,0],-15,a=10)
t=T2['fech']-.05; madeira(t,-8,1.35); [madeira(t+.37*(j+1),-15-4*j,1.5) for j in range(3)]
passa(T2['mer']+.35,-9)
for j,t in enumerate(np.arange(T2['homem']+.03,T2['homem']+1.02,1/1.9*.62)): passo(t,-10+j*.8,j,.5-.12*j)
t=T2['tira']; put(al(rec(F(489065),1.85,.7,fim=.3)),t,-8); put(rec(F(573681),.1,.9,ini=.05,fim=.3,vel=.9),t+.15,-12); [put(ping_,t+.30+j*.06,-21) for j,ping_ in enumerate([al(rec(F(842173),.35,.3,vel=1.9))]*3)]
passa(T2['vai']+.35,-10)
for j,t in enumerate(np.arange(T2['vai']+.05,T2['perc']+.35,1/1.9)): e=max(0,t-T2['ela']); passo(t,-9-5*e,j,-.25-.3*min(1,e))
folha(T2['ela']-.5,-15)
# 3 pintor, ganchos
rasgo(T3['ini'],.46,-9); folha(T3['seg']-.1,-13); put(whoosh(.6,200,2800,.55),T3['enc']-.27,-9); folha(T3['enc']+.2,-11); put(sub(1.8,64,32),T3['enc']+.1,-9)
for j in range(4): lapis(T3['qua']-.02+j*.19,.24,-9,.6+j*.9)
folha(T3['gan'],-10); put(sub(1.,80,40),T3['gan'],-11)
# 4 suspeito, multidão
passa(T4['ini']+.2); folha(T4['ini']+.35,-11,.2,.9); folha(T4['des']-.08,-10,-.1,1.1); put(al(rec(F(655045),.35,.6,fim=.3)),T4['des']+.02,-14); put(sub(.6,110,60),T4['ate'],-14); carimbo(T4['pic'],-7); folha(T4['pic']+.25,-14)
passa(T4['qdo']+.12); a,b=T4['mul'],T4['fim']
for s,v,pn in((5,.93,-.7),(41,1.,.7)): camada(384401,[a-.6,a-.1,a+.5,T4['par'],b,b+.35],[0,.3,1,.7,.6,0],-10,s,v,pn)
camada(834338,[a-.6,a,a+.5,T4['par'],b,b+.35],[0,.3,1,.6,.5,0],-14,2,.97,.2); rasgo(a-.45,.6,-12); [folha(a-.1+.28*j,-19,r.uniform(-.7,.7),1.5) for j in range(4)]; lapis(T4['par']-.1,.55,-9,4.)
# 5 ladrão, vidro, baú, polícia
rasgo(T5['ini'],.42,-7); put(sub(2.4,72,28),T5['lad']-.02,-4); put(al(rec(F(655045),1.9,.8,fim=.4)),T5['lad']-.02,-12); folha(T5['vin'],-12)
put(whoosh(.45,160,2200,.7),T5['cai']-.32,-13); folha(T5['cai']-.05,-15); t=T5['vid']+.02; put(rev(al(rec(F(842173),.35,.5,vel=1.25)),.3),t,-15); madeira(t,-13,1.9,5000)
passa(T5['por']+.2); put(whoosh(.5,140,1800,.8),T5['por']+.38,-12); t=T5['por']+.80; put(rev(al(rec(F(707341),.55,1.6,fim=.7)),.15),t,-4); put(sub(1.6,82,30),t,-7); folha(T5['dois']+.06,-13)
rasgo(T5['bau']-.28,.38,-10); put(shim((64,67,71,76)),T5['bau'],-25); rasgo(T5['pol']-.42,.25,-14)
for j in range(4): passo(T5['pol']+.1+j*.2,-9,j,.45-.1*j); 
put(al(rec(F(271378),2.1,.9,fim=.3)),T5['ate']+.15,-15); folha(T5['nada'],-9); put(sub(.9,85,42),T5['nada'],-10); rasgo(T5['nada']+.30,.16,-14); put(shim((76,79,83,88)),T5['nada']+.36,-27)
# 6 Florença, exame, prisão, volta
passa(T6['ini']+.2); folha(T6['flo'],-13); put(whoosh(.6,160,2200,.6),T6['of']-.2,-13); folha(T6['of']+.15,-13); folha(T6['alf'],-13)
passa(T6['tro']+.2); folha(T6['dir'],-13); lapis(T6['dir']+.15,.35,-9,7.); folha(T6['dir']+.5,-16); put(whoosh(1.3,110,1700,.7),T6['ex']-.15,-13); carimbo(T6['ver']+.01,-4)
rasgo(T6['tr2'],.42,-8); folha(T6['tr2']+.35,-14); put(whoosh(.5,150,2000,.7),T6['dois']+.15,-14); [passo(T6['dois']+.2+j*.2,-10,j,.5) for j in range(3)]; t=T6['pre']+.01; carimbo(t,-4); put(rev(al(rec(F(80449),1.1,1.3,fim=.6)),.2),t+.05,-9)
passa(T6['tr3']+.2); a=T6['tr3']; camada(852980,[a,a+.5,T6['nun'],DUR],[0,.8,.6,0],-15); folha(T6['volt'],-13)
for j,d in enumerate((.02,.18,.34,.48)): folha(T6['mais']-.1+d+.06,-11,(-.4,.4,-.2,.3)[j],.9+.12*j)
t=T6['nun']-.12+.24; put(sub(2.2,76,30),t,-5); madeira(t,-7,.8,1500)
# música: entra com a cena, respira no roubo e no "nada", fecha com a última palavra
x=ld(F(881073)); x/=np.sqrt((x**2).mean()); n=int(DUR*SR); g=np.arange(n)/SR; off=14.; x=x[:,int(off*SR):int(off*SR)+n]
R=T1['roubo']; e=np.sqrt(np.stack([np.convolve((x**2).mean(0)[::480],np.ones(300)/300,'same')]*1)[0]); niv=np.interp(g,np.arange(len(e))/100,np.clip(1/np.maximum(e,.25),.6,1.8))   # iguala trechos baixos e altos
vol=np.interp(g,[0,.3,R-.1,R,B0:=M['B'],T2['tira'],T3['enc'],T4['pic'],T4['par'],T5['ini'],T5['por'],T5['nada']-.15,T5['nada'],T6['ini']+.3,T6['ver'],T6['volt'],DUR-.5,DUR],[0,1.3,1.3,.5,1.3,1.4,1.1,1.3,1.1,1.3,1.3,1.2,.4,1.3,1.3,1.7,1.7,0]); put(bp(x*vol*niv,45)*.09,0,-5.5,'mus')
mistura(abaixa=(.84,.82,.87))
